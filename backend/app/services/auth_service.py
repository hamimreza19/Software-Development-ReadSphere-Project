import os
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, TokenResponse
from app.utils.token import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.utils.exceptions import BadRequestException, UnauthorizedException, NotFoundException


def register_user(db: Session, data: UserCreate) -> User:
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise BadRequestException("Email already registered")
    email_lower = data.email.lower()
    role = "admin" if email_lower.endswith("@readsphere.com") or email_lower.startswith("admin@") else "reader"
    user = User(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(db: Session, data: UserLogin) -> TokenResponse:
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise UnauthorizedException("Invalid email or password")
    if not user.is_active:
        raise UnauthorizedException("Account is deactivated")
    token_data = {"user_id": user.id, "role": user.role}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


def refresh_access_token(db: Session, refresh_token: str) -> TokenResponse:
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise UnauthorizedException("Invalid refresh token")
    user_id = payload.get("user_id")
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise UnauthorizedException("User not found or deactivated")
    token_data = {"user_id": user.id, "role": user.role}
    new_access = create_access_token(token_data)
    new_refresh = create_refresh_token(token_data)
    return TokenResponse(access_token=new_access, refresh_token=new_refresh)


def social_login_user(db: Session, data) -> TokenResponse:
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        user = User(
            name=data.name,
            email=data.email,
            password_hash=hash_password(os.urandom(16).hex()),
            role="reader",
            profile_image=data.avatar_url or "",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    elif data.avatar_url and not user.profile_image:
        user.profile_image = data.avatar_url
        db.commit()
    if not user.is_active:
        raise UnauthorizedException("Account is deactivated")
    token_data = {"user_id": user.id, "role": user.role}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


def get_current_user_info(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("User not found")
    return user
