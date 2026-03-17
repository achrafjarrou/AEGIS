from sqlalchemy import Column, Integer, String, Text, JSON, Enum as SAEnum
from app.core.database import Base
from app.models.session import InterviewType, Difficulty


class Question(Base):
    __tablename__ = "questions"

    id         = Column(Integer, primary_key=True, index=True)
    type       = Column(SAEnum(InterviewType), nullable=False)
    difficulty = Column(SAEnum(Difficulty), default=Difficulty.medium)
    category   = Column(String(100))
    text       = Column(Text, nullable=False)
    companies  = Column(JSON)   # ["Google", "Amazon"]
    tags       = Column(JSON)   # ["leadership", "conflict"]
    is_active  = Column(Integer, default=1)
