"""认证业务逻辑"""
from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.security import verify_password, create_access_token, create_refresh_token, decode_token
from app.utils.exceptions import UnauthorizedException


def authenticate(db: Session, phone: str, password: str) -> dict:
    """登录认证"""
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise UnauthorizedException("手机号或密码错误")

    if not verify_password(password, user.password_hash):
        raise UnauthorizedException("手机号或密码错误")

    if user.status != "active":
        raise UnauthorizedException("账号已被禁用")

    access_token = create_access_token(data={"sub": str(user.id), "role": user.role})
    refresh_token = create_refresh_token(data={"sub": str(user.id), "role": user.role})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "phone": user.phone,
            "name": user.name,
            "role": user.role
        }
    }


def refresh_access_token(db: Session, refresh_token: str) -> dict:
    """刷新 Token"""
    payload = decode_token(refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise UnauthorizedException("Refresh Token无效或已过期")

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user or user.status != "active":
        raise UnauthorizedException("用户不存在或已被禁用")

    new_access_token = create_access_token(data={"sub": str(user.id), "role": user.role})
    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }


def update_profile(db: Session, user: User, name: str | None, avatar: str | None) -> User:
    """更新个人信息"""
    if name is not None:
        user.name = name
    if avatar is not None:
        user.avatar = avatar
    db.commit()
    db.refresh(user)
    return user
