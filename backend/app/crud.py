from datetime import datetime
from typing import Optional

from sqlalchemy import desc, asc
from sqlalchemy.orm import Session

from . import models


# ---------- Candidates ----------

def create_candidate(db: Session, name: str, email: str) -> models.Candidate:
    candidate = models.Candidate(name=name.strip(), email=email.strip().lower())
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


def get_candidate(db: Session, candidate_id: int) -> Optional[models.Candidate]:
    return db.get(models.Candidate, candidate_id)


# ---------- Questions ----------

def create_question(db: Session, data: dict) -> models.Question:
    question = models.Question(
        title=data.get("title", "Untitled Question"),
        topic=data.get("topic"),
        difficulty=data.get("difficulty"),
        description=data.get("description", ""),
        examples=data.get("examples", []),
        constraints=data.get("constraints", []),
        starter_code=data.get("starter_code", {}),
        test_cases=data.get("test_cases", []),
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    return question


def question_to_dict(question: models.Question) -> dict:
    return {
        "id": question.id,
        "title": question.title,
        "topic": question.topic,
        "difficulty": question.difficulty,
        "description": question.description,
        "examples": question.examples or [],
        "constraints": question.constraints or [],
        "starter_code": question.starter_code or {},
        "test_cases": question.test_cases or [],
    }


# ---------- Sessions ----------

def create_session(
    db: Session,
    candidate_id: int,
    question_id: int,
    duration_seconds: int,
    language: str,
) -> models.InterviewSession:
    session = models.InterviewSession(
        candidate_id=candidate_id,
        question_id=question_id,
        duration_seconds=duration_seconds,
        language=language,
        status="in_progress",
        started_at=datetime.utcnow(),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_session(db: Session, session_id: int) -> Optional[models.InterviewSession]:
    return db.get(models.InterviewSession, session_id)


def remaining_seconds(session: models.InterviewSession) -> int:
    elapsed = (datetime.utcnow() - session.started_at).total_seconds()
    return int(session.duration_seconds - elapsed)


def increment_hints_used(db: Session, session_id: int) -> None:
    session = get_session(db, session_id)
    if session:
        session.hints_used = (session.hints_used or 0) + 1
        db.commit()


def complete_session(
    db: Session,
    session_id: int,
    score: int,
    final_code: str,
    language: str,
    feedback: str,
    auto_submitted: bool = False,
) -> Optional[models.InterviewSession]:
    session = get_session(db, session_id)
    if not session or session.status != "in_progress":
        return session
    session.status = "completed"
    session.completed_at = datetime.utcnow()
    session.final_code = final_code
    session.language = language
    session.score = score
    session.feedback = feedback
    session.auto_submitted = 1 if auto_submitted else 0
    db.commit()
    db.refresh(session)
    return session


def expire_session(db: Session, session_id: int) -> Optional[models.InterviewSession]:
    session = get_session(db, session_id)
    if not session or session.status != "in_progress":
        return session
    session.status = "expired"
    session.completed_at = datetime.utcnow()
    db.commit()
    return session


# ---------- Chat ----------

def save_chat_message(
    db: Session, session_id: int, sender: str, message: str, message_type: str = "chat"
) -> models.ChatMessage:
    chat = models.ChatMessage(
        session_id=session_id, sender=sender, message=message, message_type=message_type
    )
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return chat


def get_chat_history(db: Session, session_id: int, limit: int = 50) -> list[dict]:
    rows = (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.session_id == session_id)
        .order_by(asc(models.ChatMessage.created_at))
        .limit(limit)
        .all()
    )
    return [{"sender": r.sender, "message": r.message, "type": r.message_type} for r in rows]


# ---------- Leaderboard ----------

def get_leaderboard(db: Session, limit: int = 20) -> list[models.InterviewSession]:
    return (
        db.query(models.InterviewSession)
        .filter(models.InterviewSession.status == "completed")
        .order_by(desc(models.InterviewSession.score), asc(models.InterviewSession.completed_at))
        .limit(limit)
        .all()
    )
