from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from app.models.reading_progress import ReadingProgress
from app.models.reading_history import ReadingHistory
from app.models.reading_session import ReadingSession
from app.models.review import Review
from app.models.book import Book
from app.models.bookmark import Bookmark
from app.models.favorite import Favorite


def get_statistics(db: Session, user_id: int):
    completed = db.query(ReadingProgress).filter(
        ReadingProgress.user_id == user_id, ReadingProgress.completed == True
    ).count()
    books_started = db.query(ReadingProgress).filter(
        ReadingProgress.user_id == user_id
    ).count()
    total_pages = db.query(func.sum(ReadingProgress.last_page_read)).filter(
        ReadingProgress.user_id == user_id
    ).scalar() or 0
    total_time = db.query(func.sum(ReadingSession.duration_seconds)).filter(
        ReadingSession.user_id == user_id
    ).scalar() or 0
    total_reviews = db.query(Review).filter(Review.user_id == user_id).count()
    total_bookmarks = db.query(Bookmark).filter(Bookmark.user_id == user_id).count()
    total_favorites = db.query(Favorite).filter(Favorite.user_id == user_id).count()
    avg_rating = db.query(func.avg(Review.rating)).filter(Review.user_id == user_id).scalar() or 0.0
    streak = calculate_streak(db, user_id)
    now = datetime.utcnow()
    current_month_books = (
        db.query(ReadingProgress)
        .filter(
            ReadingProgress.user_id == user_id,
            ReadingProgress.completed == True,
            extract("month", ReadingProgress.updated_at) == now.month,
            extract("year", ReadingProgress.updated_at) == now.year,
        )
        .count()
    )
    current_month_pages = (
        db.query(func.sum(ReadingProgress.last_page_read))
        .filter(
            ReadingProgress.user_id == user_id,
            extract("month", ReadingProgress.updated_at) == now.month,
            extract("year", ReadingProgress.updated_at) == now.year,
        )
        .scalar() or 0
    )
    return {
        "books_started": books_started,
        "total_books_read": completed,
        "total_pages_read": total_pages,
        "reading_streak": streak,
        "total_reading_time": total_time,
        "total_bookmarks": total_bookmarks,
        "total_favorites": total_favorites,
        "total_reviews": total_reviews,
        "average_rating": round(float(avg_rating), 2),
        "current_month_books": current_month_books,
        "current_month_pages": current_month_pages,
    }


def calculate_streak(db: Session, user_id: int):
    sessions = (
        db.query(ReadingSession.started_at)
        .filter(ReadingSession.user_id == user_id)
        .order_by(ReadingSession.started_at.desc())
        .all()
    )
    if not sessions:
        return 0
    dates = sorted(set(s[0].date() for s in sessions), reverse=True)
    streak = 0
    today = datetime.utcnow().date()
    if dates[0] != today and dates[0] != today - timedelta(days=1):
        return 0
    for i, date in enumerate(dates):
        if i == 0:
            streak = 1
        elif dates[i - 1] - date == timedelta(days=1):
            streak += 1
        else:
            break
    return streak


def get_reading_statistics(db: Session, user_id: int):
    now = datetime.utcnow()
    daily_stats = []
    for i in range(6, -1, -1):
        day = now.date() - timedelta(days=i)
        pages = (
            db.query(func.sum(ReadingProgress.last_page_read))
            .filter(
                ReadingProgress.user_id == user_id,
                extract("year", ReadingProgress.updated_at) == day.year,
                extract("month", ReadingProgress.updated_at) == day.month,
                extract("day", ReadingProgress.updated_at) == day.day,
            )
            .scalar() or 0
        )
        daily_stats.append({"date": day.isoformat(), "pages": pages})
    monthly_stats = []
    for i in range(5, -1, -1):
        month_date = now - timedelta(days=i * 30)
        pages = (
            db.query(func.sum(ReadingProgress.last_page_read))
            .filter(
                ReadingProgress.user_id == user_id,
                extract("month", ReadingProgress.updated_at) == month_date.month,
                extract("year", ReadingProgress.updated_at) == month_date.year,
            )
            .scalar() or 0
        )
        monthly_stats.append({"month": month_date.strftime("%b %Y"), "pages": pages})
    return {
        "daily_stats": daily_stats,
        "weekly_stats": [],
        "monthly_stats": monthly_stats,
        "genre_distribution": [],
    }


def get_reading_streak(db: Session, user_id: int):
    streak = calculate_streak(db, user_id)
    return {"streak": streak}
