from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, llm_service, schemas
from ..database import get_db

router = APIRouter()


@router.post("/candidates", response_model=schemas.CandidateOut)
def create_candidate(payload: schemas.CandidateCreate, db: Session = Depends(get_db)):
    candidate = crud.create_candidate(db, payload.name, payload.email)
    return candidate


@router.post("/sessions", response_model=schemas.SessionCreateOut)
def create_session(payload: schemas.SessionCreate, db: Session = Depends(get_db)):
    candidate = crud.get_candidate(db, payload.candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    question_data = llm_service.generate_question(payload.topic, payload.difficulty)
    question = crud.create_question(db, question_data)

    duration_seconds = payload.duration_minutes * 60
    session = crud.create_session(
        db,
        candidate_id=candidate.id,
        question_id=question.id,
        duration_seconds=duration_seconds,
        language=payload.language,
    )

    return schemas.SessionCreateOut(
        session_id=session.id,
        duration_seconds=duration_seconds,
        question=schemas.QuestionOut(**crud.question_to_dict(question)),
    )


@router.get("/sessions/{session_id}", response_model=schemas.SessionStateOut)
def get_session_state(session_id: int, db: Session = Depends(get_db)):
    session = crud.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    remaining = crud.remaining_seconds(session) if session.status == "in_progress" else 0
    return schemas.SessionStateOut(
        session_id=session.id,
        status=session.status,
        duration_seconds=session.duration_seconds,
        remaining_seconds=max(remaining, 0),
        language=session.language,
        question=schemas.QuestionOut(**crud.question_to_dict(session.question)),
        score=session.score if session.status == "completed" else None,
        feedback=session.feedback if session.status == "completed" else None,
    )


@router.get("/leaderboard", response_model=list[schemas.LeaderboardRow])
def get_leaderboard(limit: int = 20, db: Session = Depends(get_db)):
    rows = crud.get_leaderboard(db, limit)
    result = []
    for rank, row in enumerate(rows, start=1):
        time_taken = int((row.completed_at - row.started_at).total_seconds()) if row.completed_at else 0
        result.append(
            schemas.LeaderboardRow(
                rank=rank,
                candidate_name=row.candidate.name,
                score=row.score,
                time_taken_seconds=time_taken,
                difficulty=row.question.difficulty,
                topic=row.question.topic,
                completed_at=row.completed_at,
                auto_submitted=bool(row.auto_submitted),
            )
        )
    return result
