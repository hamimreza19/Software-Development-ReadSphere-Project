from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserUpdate, PasswordChange
from app.utils.token import hash_password, verify_password
from app.utils.exceptions import NotFoundException, BadRequestException, ConflictException


def get_user_profile(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User not found")
    return user


def update_user_profile(db: Session, user_id: int, data: UserUpdate) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User not found")
    if data.email and data.email != user.email:
        existing = db.query(User).filter(User.email == data.email, User.id != user_id).first()
        if existing:
            raise ConflictException("Email already in use")
    if data.name is not None:
        user.name = data.name
    if data.email is not None:
        user.email = data.email
    if data.profile_image is not None:
        user.profile_image = data.profile_image
    db.commit()
    db.refresh(user)
    return user


def change_password(db: Session, user_id: int, data: PasswordChange) -> None:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User not found")
    if not verify_password(data.current_password, user.password_hash):
        raise BadRequestException("Current password is incorrect")
    user.password_hash = hash_password(data.new_password)
    db.commit()


def delete_user_account(db: Session, user_id: int) -> None:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User not found")
    user.is_active = False
    db.commit()
