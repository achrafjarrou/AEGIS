from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.session import InterviewSession, SessionStatus
from app.models.user import User

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard")
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Complete analytics dashboard for a user."""
    result = await db.execute(
        select(InterviewSession).where(
            InterviewSession.user_id == current_user.id,
            InterviewSession.status == SessionStatus.completed,
        ).order_by(InterviewSession.started_at.desc())
    )
    sessions = result.scalars().all()

    if not sessions:
        return {
            "total_sessions": 0,
            "avg_score": None,
            "best_score": None,
            "avg_integrity": 100,
            "by_type": {},
            "score_history": [],
            "skill_breakdown": {},
            "improvement_velocity": None,
        }

    scores = [s.overall_score for s in sessions if s.overall_score is not None]
    integrities = [s.integrity_score for s in sessions if s.integrity_score is not None]

    # By-type stats
    by_type = {}
    for s in sessions:
        t = s.type.value
        if t not in by_type:
            by_type[t] = {"count": 0, "scores": [], "avg": None}
        by_type[t]["count"] += 1
        if s.overall_score:
            by_type[t]["scores"].append(s.overall_score)
    for t in by_type:
        sc = by_type[t]["scores"]
        by_type[t]["avg"] = round(sum(sc) / len(sc), 1) if sc else None
        del by_type[t]["scores"]

    # Score history (last 30)
    score_history = [
        {
            "date": s.started_at.isoformat(),
            "score": s.overall_score,
            "type": s.type.value,
            "integrity": s.integrity_score,
        }
        for s in sessions[:30]
        if s.overall_score
    ]

    # Skill breakdown (aggregate all dimensions)
    all_dims: dict[str, list[float]] = {}
    for s in sessions:
        if s.score_dimensions:
            for k, v in s.score_dimensions.items():
                if k not in all_dims:
                    all_dims[k] = []
                all_dims[k].append(float(v))
    skill_breakdown = {k: round(sum(v) / len(v), 1) for k, v in all_dims.items()}

    # Improvement velocity (recent 5 vs previous 5)
    velocity = None
    if len(scores) >= 10:
        recent = sum(scores[:5]) / 5
        prev = sum(scores[5:10]) / 5
        velocity = round(recent - prev, 1)

    return {
        "total_sessions": len(sessions),
        "avg_score": round(sum(scores) / len(scores), 1) if scores else None,
        "best_score": round(max(scores), 1) if scores else None,
        "avg_integrity": round(sum(integrities) / len(integrities), 1) if integrities else 100,
        "by_type": by_type,
        "score_history": score_history,
        "skill_breakdown": skill_breakdown,
        "improvement_velocity": velocity,
    }
