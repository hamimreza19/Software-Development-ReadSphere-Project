from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from app.models.user import User
from app.models.book import Book
from app.models.category import Category
from app.models.reading_progress import ReadingProgress
from app.models.activity_log import ActivityLog
from app.models.review import Review
from app.utils.exceptions import NotFoundException, BadRequestException


def get_admin_statistics(db: Session):
    total_users = db.query(User).filter(User.role == "reader").count()
    total_books = db.query(Book).filter(Book.status == "active").count()
    total_categories = db.query(Category).count()
    active_readers = (
        db.query(func.count(func.distinct(ReadingProgress.user_id)))
        .filter(ReadingProgress.completed == False)
        .scalar() or 0
    )
    completed_books = db.query(ReadingProgress).filter(ReadingProgress.completed == True).count()
    popular_books = (
        db.query(Book.title, func.count(ReadingProgress.id).label("count"))
        .join(ReadingProgress, ReadingProgress.book_id == Book.id)
        .filter(Book.status == "active")
        .group_by(Book.id)
        .order_by(func.count(ReadingProgress.id).desc())
        .limit(5)
        .all()
    )
    top_rated = (
        db.query(Book.title, Book.rating)
        .filter(Book.status == "active", Book.rating > 0)
        .order_by(Book.rating.desc())
        .limit(5)
        .all()
    )
    return {
        "total_users": total_users,
        "total_books": total_books,
        "total_categories": total_categories,
        "active_readers": active_readers,
        "completed_books": completed_books,
        "popular_books": [{"title": p[0], "count": p[1]} for p in popular_books],
        "top_rated_books": [{"title": t[0], "rating": t[1]} for t in top_rated],
    }


def get_admin_users(db: Session, page: int = 1, per_page: int = 20, search: str = None):
    query = db.query(User)
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) | (User.email.ilike(f"%{search}%"))
        )
    total = query.count()
    users = query.order_by(User.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    result = []
    for u in users:
        result.append({
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active,
            "created_at": u.created_at,
        })
    return {
        "items": result,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page if per_page > 0 else 0,
    }


def get_admin_books(db: Session, page: int = 1, per_page: int = 20, search: str = None, status: str = None):
    query = db.query(Book)
    if search:
        query = query.filter(
            (Book.title.ilike(f"%{search}%")) | (Book.author.ilike(f"%{search}%"))
        )
    if status:
        query = query.filter(Book.status == status)
    total = query.count()
    books = query.order_by(Book.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    result = []
    for b in books:
        result.append({
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "category_id": b.category_id,
            "category_name": b.category.name if b.category else None,
            "rating": b.rating,
            "total_pages": b.total_pages,
            "status": b.status,
            "created_at": b.created_at,
        })
    return {
        "items": result,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page if per_page > 0 else 0,
    }


def update_user_role(db: Session, user_id: int, role: str):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User not found")
    if role not in ("reader", "admin", "super_admin"):
        raise BadRequestException("Invalid role")
    user.role = role
    db.commit()
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}


def update_user_status(db: Session, user_id: int, is_active: bool):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User not found")
    user.is_active = is_active
    db.commit()
    return {"id": user.id, "name": user.name, "email": user.email, "is_active": user.is_active}


def delete_user_admin(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User not found")
    if user.role == "super_admin":
        raise BadRequestException("Cannot delete super admin")
    user.is_active = False
    db.commit()


def get_activity_logs(db: Session, page: int = 1, per_page: int = 50):
    query = db.query(ActivityLog)
    total = query.count()
    logs = query.order_by(ActivityLog.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    result = []
    for log in logs:
        user = db.query(User).filter(User.id == log.user_id).first()
        result.append({
            "id": log.id,
            "user_id": log.user_id,
            "user_name": user.name if user else "",
            "action": log.action,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "metadata": log.extra_data,
            "created_at": log.created_at,
        })
    return {
        "items": result,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page if per_page > 0 else 0,
    }


def log_activity(db: Session, user_id: int, action: str, entity_type: str = None, entity_id: int = None, extra_data: dict = None):
    log = ActivityLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        extra_data=extra_data,
    )
    db.add(log)
    db.commit()
    return log
