from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from app.models.achievement import Achievement
from app.models.user_achievement import UserAchievement
from app.models.reading_progress import ReadingProgress
from app.models.review import Review
from app.models.bookmark import Bookmark
from app.models.favorite import Favorite
from app.models.note import Note
from app.models.reading_session import ReadingSession


def check_and_award_achievements(db: Session, user_id: int):
    achievements = db.query(Achievement).all()
    new_achievements = []

    for ach in achievements:
        already = db.query(UserAchievement).filter(
            UserAchievement.user_id == user_id,
            UserAchievement.achievement_id == ach.id
        ).first()
        if already:
            continue
        if _check_requirement(db, user_id, ach):
            ua = UserAchievement(user_id=user_id, achievement_id=ach.id)
            db.add(ua)
            new_achievements.append(ach.name)

    if new_achievements:
        db.commit()
    return new_achievements


def _check_requirement(db, user_id, achievement):
    req = achievement.requirement
    if "books_read" in req:
        count = db.query(ReadingProgress).filter(
            ReadingProgress.user_id == user_id, ReadingProgress.completed == True
        ).count()
        return count >= req["books_read"]
    if "pages_read" in req:
        total = db.query(func.sum(ReadingProgress.last_page_read)).filter(
            ReadingProgress.user_id == user_id
        ).scalar() or 0
        return total >= req["pages_read"]
    if "reviews_written" in req:
        count = db.query(Review).filter(Review.user_id == user_id).count()
        return count >= req["reviews_written"]
    if "favorites" in req:
        count = db.query(Favorite).filter(Favorite.user_id == user_id).count()
        return count >= req["favorites"]
    if "streak_days" in req:
        sessions = db.query(ReadingSession.started_at).filter(
            ReadingSession.user_id == user_id
        ).order_by(ReadingSession.started_at.desc()).all()
        if not sessions:
            return False
        dates = sorted(set(s[0].date() for s in sessions), reverse=True)
        streak = 0
        today = datetime.utcnow().date()
        if dates[0] != today and dates[0] != today - timedelta(days=1):
            return False
        for i, d in enumerate(dates):
            if i == 0:
                streak = 1
            elif dates[i - 1] - d == timedelta(days=1):
                streak += 1
            else:
                break
        return streak >= req["streak_days"]
    return False
