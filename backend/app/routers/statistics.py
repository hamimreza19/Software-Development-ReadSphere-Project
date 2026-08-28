from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.services import statistics_service
from app.dependencies import get_current_user
from app.models.user import User
from app.models.reading_session import ReadingSession

router = APIRouter()


@router.get("")
def get_statistics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return statistics_service.get_statistics(db, current_user.id)


@router.get("/reading")
def get_reading_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return statistics_service.get_reading_statistics(db, current_user.id)


@router.get("/streak")
def get_streak(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return statistics_service.get_reading_streak(db, current_user.id)


@router.get("/leaderboard")
def get_leaderboard(db: Session = Depends(get_db)):
    results = (
        db.query(
            User.id, User.name, User.profile_image,
            func.count(ReadingSession.id).label("total_sessions"),
            func.coalesce(func.sum(ReadingSession.duration_seconds), 0).label("total_time")
        )
        .outerjoin(ReadingSession, User.id == ReadingSession.user_id)
        .group_by(User.id)
        .order_by(func.count(ReadingSession.id).desc())
        .limit(20)
        .all()
    )
    return [
        {"rank": i + 1, "user_id": r.id, "name": r.name, "profile_image": r.profile_image, "total_sessions": r.total_sessions, "total_time": int(r.total_time)}
        for i, r in enumerate(results)
    ]
