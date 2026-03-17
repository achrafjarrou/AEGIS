from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    DateTime, ForeignKey, Text, JSON, Enum as SAEnum, func
)
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class InterviewType(str, enum.Enum):
    behavioral   = "behavioral"
    system_design = "system_design"
    coding       = "coding"
    ml_design    = "ml_design"


class SessionStatus(str, enum.Enum):
    active    = "active"
    completed = "completed"
    abandoned = "abandoned"


class Difficulty(str, enum.Enum):
    easy   = "easy"
    medium = "medium"
    hard   = "hard"
    expert = "expert"


class MessageRole(str, enum.Enum):
    user      = "user"
    assistant = "assistant"
    system    = "system"


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id           = Column(Integer, primary_key=True, index=True)
    user_id      = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type         = Column(SAEnum(InterviewType), nullable=False)
    status       = Column(SAEnum(SessionStatus), default=SessionStatus.active)
    difficulty   = Column(SAEnum(Difficulty), default=Difficulty.medium)
    company      = Column(String(100))
    role         = Column(String(200))
    proctored    = Column(Boolean, default=True)
    started_at   = Column(DateTime(timezone=True), server_default=func.now())
    ended_at     = Column(DateTime(timezone=True))
    duration_sec = Column(Integer)

    # Scoring
    overall_score       = Column(Float)
    hire_recommendation = Column(String(30))
    score_dimensions    = Column(JSON)
    strengths           = Column(JSON)
    improvements        = Column(JSON)
    ai_summary          = Column(Text)

    # Integrity / Proctoring
    integrity_score     = Column(Float, default=100.0)
    violation_count     = Column(Integer, default=0)
    violations_log      = Column(JSON)

    # Relationships
    user     = relationship("User", back_populates="sessions")
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Session id={self.id} type={self.type} score={self.overall_score}>"


class Message(Base):
    __tablename__ = "messages"

    id         = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id", ondelete="CASCADE"))
    role       = Column(SAEnum(MessageRole), nullable=False)
    content    = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Back-ref
    session = relationship("InterviewSession", back_populates="messages")
