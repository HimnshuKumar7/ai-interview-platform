"""
All real-time behaviour lives here, on top of python-socketio's AsyncServer.

Rooms used:
  - f"session:{session_id}"  -> the candidate (and any observers) for one interview
  - "leaderboard"             -> anyone viewing the live leaderboard page

Events FROM the client:
  - join_interview   {session_id}
  - code_change      {session_id, code, language}
  - request_hint     {session_id, code, hint_level}
  - chat_message      {session_id, message, code}
  - submit_code       {session_id, code, language}
  - join_leaderboard  {}

Events TO the client:
  - joined            {question, remaining_seconds, status, score?, feedback?}
  - timer_update      {remaining_seconds}
  - time_up           {}
  - code_sync         {code, language}          (broadcast to other tabs in the room)
  - chat_message      {sender, message, type}
  - review_result      {score, passed, feedback, test_results, auto_submitted}
  - leaderboard_update [{rank, candidate_name, score, ...}]
  - error_message      {message}
"""

import asyncio
import socketio

from .config import settings
from .database import SessionLocal
from . import crud, llm_service

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=settings.allowed_origins,
)

# In-memory, per-process caches. Fine for a single Render web service instance;
# for multi-instance scaling these would move to Redis (socketio supports a
# Redis manager as a drop-in for `client_manager=`).
_session_code_cache: dict[int, dict] = {}   # session_id -> {"code", "language"}
_timer_tasks: dict[int, asyncio.Task] = {}  # session_id -> running timer task


def _room(session_id: int) -> str:
    return f"session:{session_id}"


# --------------------------------------------------------------------------
# Connection lifecycle
# --------------------------------------------------------------------------

@sio.event
async def connect(sid, environ):
    pass


@sio.event
async def disconnect(sid):
    pass


# --------------------------------------------------------------------------
# Joining a session / leaderboard
# --------------------------------------------------------------------------

@sio.on("join_interview")
async def join_interview(sid, data):
    session_id = data.get("session_id")
    if session_id is None:
        await sio.emit("error_message", {"message": "session_id is required"}, to=sid)
        return

    await sio.enter_room(sid, _room(session_id))

    db = SessionLocal()
    try:
        session = crud.get_session(db, session_id)
        if not session:
            await sio.emit("error_message", {"message": "Interview session not found."}, to=sid)
            return

        remaining = crud.remaining_seconds(session) if session.status == "in_progress" else 0
        cached = _session_code_cache.get(session_id)
        starting_code = cached["code"] if cached else (session.final_code or "")
        starting_language = cached["language"] if cached else session.language
        payload = {
            "question": crud.question_to_dict(session.question),
            "remaining_seconds": max(remaining, 0),
            "status": session.status,
            "score": session.score if session.status == "completed" else None,
            "feedback": session.feedback if session.status == "completed" else None,
            "code": starting_code,
            "language": starting_language,
            "hints_used": session.hints_used or 0,
            "chat_history": crud.get_chat_history(db, session_id),
        }
        _session_code_cache.setdefault(
            session_id, {"code": starting_code, "language": starting_language}
        )
    finally:
        db.close()

    await sio.emit("joined", payload, to=sid)

    if session.status == "in_progress" and session_id not in _timer_tasks:
        # timer_loop checks the remaining time immediately on its first tick,
        # so a session that's already expired gets auto-submitted right away.
        _timer_tasks[session_id] = asyncio.create_task(_timer_loop(session_id))


@sio.on("join_leaderboard")
async def join_leaderboard(sid, data=None):
    await sio.enter_room(sid, "leaderboard")
    await sio.emit("leaderboard_update", _leaderboard_payload(), to=sid)


# --------------------------------------------------------------------------
# Live timer
# --------------------------------------------------------------------------

async def _timer_loop(session_id: int):
    room = _room(session_id)
    try:
        while True:
            db = SessionLocal()
            try:
                session = crud.get_session(db, session_id)
                if not session or session.status != "in_progress":
                    return
                remaining = crud.remaining_seconds(session)
            finally:
                db.close()

            await sio.emit("timer_update", {"remaining_seconds": max(remaining, 0)}, room=room)

            if remaining <= 0:
                await sio.emit("time_up", {}, room=room)
                cached = _session_code_cache.get(session_id, {"code": "", "language": "python"})
                await _handle_submission(session_id, cached["code"], cached["language"], auto=True)
                return

            await asyncio.sleep(1)
    finally:
        _timer_tasks.pop(session_id, None)


# --------------------------------------------------------------------------
# Code synchronization
# --------------------------------------------------------------------------

@sio.on("code_change")
async def code_change(sid, data):
    session_id = data.get("session_id")
    code = data.get("code", "")
    language = data.get("language", "python")
    if session_id is None:
        return
    _session_code_cache[session_id] = {"code": code, "language": language}
    await sio.emit(
        "code_sync", {"code": code, "language": language}, room=_room(session_id), skip_sid=sid
    )


# --------------------------------------------------------------------------
# Hints + chat
# --------------------------------------------------------------------------

@sio.on("request_hint")
async def request_hint(sid, data):
    session_id = data.get("session_id")
    code = data.get("code", "")
    hint_level = int(data.get("hint_level", 1))

    db = SessionLocal()
    try:
        session = crud.get_session(db, session_id)
        if not session:
            await sio.emit("error_message", {"message": "Session not found."}, to=sid)
            return
        question = crud.question_to_dict(session.question)
        history = crud.get_chat_history(db, session_id)
        hint = llm_service.get_hint(question, code, history, hint_level)
        crud.save_chat_message(db, session_id, "ai", hint["hint"], message_type="hint")
        crud.increment_hints_used(db, session_id)
    finally:
        db.close()

    await sio.emit(
        "chat_message",
        {"sender": "ai", "message": hint["hint"], "type": "hint"},
        room=_room(session_id),
    )


@sio.on("chat_message")
async def chat_message(sid, data):
    session_id = data.get("session_id")
    message = (data.get("message") or "").strip()
    code = data.get("code", "")
    if not message:
        return

    db = SessionLocal()
    try:
        session = crud.get_session(db, session_id)
        if not session:
            await sio.emit("error_message", {"message": "Session not found."}, to=sid)
            return
        question = crud.question_to_dict(session.question)
        crud.save_chat_message(db, session_id, "candidate", message, message_type="chat")
        history = crud.get_chat_history(db, session_id)
        reply = llm_service.chat_reply(question, code, message, history)
        crud.save_chat_message(db, session_id, "ai", reply["reply"], message_type="chat")
    finally:
        db.close()

    await sio.emit(
        "chat_message", {"sender": "candidate", "message": message, "type": "chat"}, room=_room(session_id)
    )
    await sio.emit(
        "chat_message", {"sender": "ai", "message": reply["reply"], "type": "chat"}, room=_room(session_id)
    )


# --------------------------------------------------------------------------
# Submission + leaderboard
# --------------------------------------------------------------------------

@sio.on("submit_code")
async def submit_code(sid, data):
    session_id = data.get("session_id")
    code = data.get("code", "")
    language = data.get("language", "python")
    await _handle_submission(session_id, code, language, auto=False)


async def _handle_submission(session_id: int, code: str, language: str, auto: bool):
    db = SessionLocal()
    try:
        session = crud.get_session(db, session_id)
        if not session or session.status != "in_progress":
            return
        question = crud.question_to_dict(session.question)
        review = llm_service.review_code(question, code, language)
        crud.complete_session(
            db,
            session_id,
            score=review["score"],
            final_code=code,
            language=language,
            feedback=review.get("feedback", ""),
            auto_submitted=auto,
        )
    finally:
        db.close()

    task = _timer_tasks.get(session_id)
    if task and not task.done():
        task.cancel()
    _timer_tasks.pop(session_id, None)

    await sio.emit(
        "review_result",
        {**review, "auto_submitted": auto},
        room=_room(session_id),
    )
    await sio.emit("leaderboard_update", _leaderboard_payload(), room="leaderboard")


def _leaderboard_payload(limit: int = 20) -> list[dict]:
    db = SessionLocal()
    try:
        rows = crud.get_leaderboard(db, limit)
        payload = []
        for rank, row in enumerate(rows, start=1):
            time_taken = int((row.completed_at - row.started_at).total_seconds()) if row.completed_at else 0
            payload.append({
                "rank": rank,
                "candidate_name": row.candidate.name,
                "score": row.score,
                "time_taken_seconds": time_taken,
                "difficulty": row.question.difficulty,
                "topic": row.question.topic,
                "completed_at": row.completed_at.isoformat() if row.completed_at else None,
                "auto_submitted": bool(row.auto_submitted),
            })
        return payload
    finally:
        db.close()
