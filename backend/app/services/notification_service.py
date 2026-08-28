from sqlalchemy.orm import Session
from app.models.notification import Notification
from app.utils.exceptions import NotFoundException


def get_notifications(db: Session, user_id: int):
    notifications = (
        db.query(Notification)
        .filter(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": n.id,
            "user_id": n.user_id,
            "title": n.title,
            "message": n.message,
            "type": n.type,
            "is_read": n.is_read,
            "created_at": n.created_at,
        }
        for n in notifications
    ]


def mark_notification_read(db: Session, user_id: int, notification_id: int):
    notification = db.query(Notification).filter(
        Notification.id == notification_id, Notification.user_id == user_id
    ).first()
    if not notification:
        raise NotFoundException("Notification not found")
    notification.is_read = True
    db.commit()
    return {
        "id": notification.id,
        "user_id": notification.user_id,
        "title": notification.title,
        "message": notification.message,
        "type": notification.type,
        "is_read": notification.is_read,
        "created_at": notification.created_at,
    }


def create_notification(db: Session, user_id: int, title: str, message: str, notification_type: str = "info"):
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=notification_type,
    )
    db.add(notification)
    db.commit()
    return notification


def get_unread_count(db: Session, user_id: int):
    count = db.query(Notification).filter(
        Notification.user_id == user_id, Notification.is_read == False
    ).count()
    return {"count": count}
