from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.achievement import Achievement
from app.models.user_achievement import UserAchievement
from app.services.achievement_service import check_and_award_achievements

router = APIRouter()


@router.get("")
def get_achievements(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    achievements = db.query(Achievement).all()
    earned_ids = {ua.achievement_id for ua in db.query(UserAchievement).filter(UserAchievement.user_id == current_user.id).all()}
    return [
        {"id": a.id, "name": a.name, "description": a.description, "icon": a.icon, "earned": a.id in earned_ids}
        for a in achievements
    ]


@router.post("/check")
def check_achievements(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new = check_and_award_achievements(db, current_user.id)
    return {"new_achievements": new}
