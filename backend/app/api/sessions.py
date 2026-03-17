from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.session import InterviewSession, Message, SessionStatus, MessageRole
from app.models.user import User
from app.models.evaluation import Evaluation
from app.schemas.session import SessionCreate, SessionOut, SessionEndRequest, ScoreOut
from app.services.ai_service import ai_service
from app.ml.scoring_pipeline import scoring_pipeline

router = APIRouter(prefix="/sessions", tags=["Interview Sessions"])


@router.post("/", response_model=SessionOut, status_code=201)
async def create_session(
    payload: SessionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = InterviewSession(
        user_id=current_user.id,
        type=payload.type,
        difficulty=payload.difficulty,
        company=payload.company,
        role=payload.role,
        proctored=payload.proctored,
    )
    db.add(session)
    await db.flush()
    await db.refresh(session)
    return SessionOut.model_validate(session)


@router.get("/", response_model=list[SessionOut])
async def list_sessions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    limit: int = 30,
    offset: int = 0,
):
    result = await db.execute(
        select(InterviewSession)
        .where(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.started_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return [SessionOut.model_validate(s) for s in result.scalars().all()]


@router.get("/{session_id}", response_model=SessionOut)
async def get_session(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(InterviewSession).where(
            InterviewSession.id == session_id,
            InterviewSession.user_id == current_user.id,
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session introuvable")
    return SessionOut.model_validate(session)


@router.post("/{session_id}/end", response_model=ScoreOut)
async def end_session(
    session_id: int,
    payload: SessionEndRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    End a session:
    1. Score with GPT-4o function calling
    2. Calibrate with ML pipeline
    3. Persist results + violations
    4. Return full score report
    """
    result = await db.execute(
        select(InterviewSession).where(
            InterviewSession.id == session_id,
            InterviewSession.user_id == current_user.id,
        )
    )
    sess = result.scalar_one_or_none()
    if not sess:
        raise HTTPException(status_code=404, detail="Session introuvable")

    if sess.status == SessionStatus.completed:
        raise HTTPException(status_code=409, detail="Session déjà terminée")

    # 1. Get raw score from GPT-4o
    raw_score_data = await ai_service.score_interview(
        messages=payload.messages,
        interview_type=sess.type.value,
        company=sess.company,
        role=sess.role,
    )

    # 2. ML calibration
    calibration = scoring_pipeline.calibrate(
        raw_score=raw_score_data["overall_score"],
        messages=payload.messages,
        integrity_score=payload.integrity_score,
    )

    final_score = calibration["calibrated_score"]

    # 3. Save messages
    for msg in payload.messages:
        role = MessageRole.user if msg["role"] == "user" else MessageRole.assistant
        db.add(Message(session_id=session_id, role=role, content=msg["content"]))

    # 4. Save evaluation record
    db.add(Evaluation(
        session_id=session_id,
        exchange_number=len([m for m in payload.messages if m["role"] == "user"]),
        raw_overall=raw_score_data["overall_score"],
        raw_dimensions=raw_score_data.get("dimensions"),
        calibrated_overall=final_score,
        calibrated_dimensions=raw_score_data.get("dimensions"),
        calibration_log=calibration,
        model_used=ai_service.client.base_url.host if ai_service.client else "demo",
    ))

    # 5. Update session
    now = datetime.now(timezone.utc)
    duration = int((now - sess.started_at.replace(tzinfo=timezone.utc)).total_seconds())
    sess.status = SessionStatus.completed
    sess.ended_at = now
    sess.duration_sec = duration
    sess.overall_score = final_score
    sess.hire_recommendation = raw_score_data.get("recommendation")
    sess.score_dimensions = raw_score_data.get("dimensions")
    sess.strengths = raw_score_data.get("strengths")
    sess.improvements = raw_score_data.get("improvements")
    sess.ai_summary = raw_score_data.get("summary")
    sess.integrity_score = payload.integrity_score
    sess.violation_count = len(payload.violations)
    sess.violations_log = payload.violations

    await db.flush()

    return ScoreOut(
        overall_score=final_score,
        dimensions=raw_score_data.get("dimensions", {}),
        strengths=raw_score_data.get("strengths", []),
        improvements=raw_score_data.get("improvements", []),
        recommendation=raw_score_data.get("recommendation", "borderline"),
        summary=raw_score_data.get("summary"),
        integrity=None,
    )
