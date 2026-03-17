from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Evaluation(Base):
    __tablename__ = "evaluations"

    id              = Column(Integer, primary_key=True, index=True)
    session_id      = Column(Integer, ForeignKey("interview_sessions.id", ondelete="CASCADE"))
    evaluated_at    = Column(DateTime(timezone=True), server_default=func.now())
    exchange_number = Column(Integer)

    # Raw GPT scores
    raw_overall    = Column(Float)
    raw_dimensions = Column(JSON)

    # ML-calibrated scores
    calibrated_overall    = Column(Float)
    calibrated_dimensions = Column(JSON)
    calibration_log       = Column(JSON)

    # Metadata
    model_used    = Column(String(50))
    prompt_tokens = Column(Integer)
    completion_tokens = Column(Integer)
