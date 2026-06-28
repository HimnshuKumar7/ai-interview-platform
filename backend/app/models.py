from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import relationship

from .database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(200), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship("InterviewSession", back_populates="candidate")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    topic = Column(String(80))
    difficulty = Column(String(20))
    description = Column(Text, nullable=False)
    examples = Column(JSON, default=list)       # [{input, output, explanation}]
    constraints = Column(JSON, default=list)    # [str, ...]
    starter_code = Column(JSON, default=dict)   # {"python": "...", "javascript": "..."}
    test_cases = Column(JSON, default=list)     # [{input, expected_output, hidden}]
    created_at = Column(DateTime, default=datetime.utcnow)


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)

    status = Column(String(20), default="in_progress")  # in_progress | completed | expired
    duration_seconds = Column(Integer, default=1800)

    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    language = Column(String(20), default="python")
    final_code = Column(Text, nullable=True)
    score = Column(Integer, default=0)
    feedback = Column(Text, nullable=True)
    hints_used = Column(Integer, default=0)
    auto_submitted = Column(Integer, default=0)  # 0/1 boolean flag

    candidate = relationship("Candidate", back_populates="sessions")
    question = relationship("Question")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    sender = Column(String(20))  # "candidate" | "ai"
    message_type = Column(String(20), default="chat")  # "chat" | "hint" | "system"
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
