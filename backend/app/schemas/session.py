from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any
from app.models.session import InterviewType, Difficulty


class SessionCreate(BaseModel):
    type: InterviewType
    difficulty: Difficulty = Difficulty.medium
    company: Optional[str] = None
    role: Optional[str] = None
    proctored: bool = True


class MessageOut(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ViolationItem(BaseModel):
    type: str
    severity: str   # high | medium | low
    detail: str
    time: str


class IntegrityReport(BaseModel):
    score: float
    violation_count: int
    violations: List[ViolationItem] = []


class ScoreOut(BaseModel):
    overall_score: float
    dimensions: Dict[str, float]
    strengths: List[str]
    improvements: List[str]
    recommendation: str
    summary: Optional[str]
    integrity: Optional[IntegrityReport]


class SessionOut(BaseModel):
    id: int
    type: str
    status: str
    difficulty: str
    company: Optional[str]
    role: Optional[str]
    proctored: bool
    started_at: datetime
    ended_at: Optional[datetime]
    duration_sec: Optional[int]
    overall_score: Optional[float]
    hire_recommendation: Optional[str]
    score_dimensions: Optional[Dict[str, Any]]
    strengths: Optional[List[str]]
    improvements: Optional[List[str]]
    ai_summary: Optional[str]
    integrity_score: Optional[float]
    violation_count: Optional[int]

    model_config = {"from_attributes": True}


class SessionEndRequest(BaseModel):
    messages: List[Dict[str, str]]
    violations: List[Dict[str, Any]] = []
    integrity_score: float = 100.0
    code_submitted: Optional[str] = None
