from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, EmailStr, Field


# ---------- Candidates ----------

class CandidateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr


class CandidateOut(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


# ---------- Questions ----------

class QuestionOut(BaseModel):
    id: int
    title: str
    topic: Optional[str] = None
    difficulty: Optional[str] = None
    description: str
    examples: list[Any] = []
    constraints: list[Any] = []
    starter_code: dict[str, Any] = {}

    class Config:
        from_attributes = True


# ---------- Sessions ----------

class SessionCreate(BaseModel):
    candidate_id: int
    topic: str = "random"
    difficulty: str = "medium"
    duration_minutes: int = Field(default=30, ge=5, le=120)
    language: str = "python"


class SessionCreateOut(BaseModel):
    session_id: int
    duration_seconds: int
    question: QuestionOut


class SessionStateOut(BaseModel):
    session_id: int
    status: str
    duration_seconds: int
    remaining_seconds: int
    language: str
    question: QuestionOut
    score: Optional[int] = None
    feedback: Optional[str] = None


# ---------- Leaderboard ----------

class LeaderboardRow(BaseModel):
    rank: int
    candidate_name: str
    score: int
    time_taken_seconds: int
    difficulty: Optional[str] = None
    topic: Optional[str] = None
    completed_at: Optional[datetime] = None
    auto_submitted: bool = False
