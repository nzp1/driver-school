"""FastAPI 依赖注入"""
from fastapi import Depends, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.utils.security import decode_token
from app.utils.exceptions import UnauthorizedException, ForbiddenException


def get_current_user(
    authorization: str = Header(..., description="Bearer Token"),
    db: Session = Depends(get_db)
) -> User:
    """从 Token 获取当前用户"""
    if not authorization.startswith("Bearer "):
        raise UnauthorizedException("无效的认证头")

    token = authorization[7:]  # 去掉 "Bearer "
    payload = decode_token(token)

    if payload is None:
        raise UnauthorizedException("Token无效或已过期")

    if payload.get("type") != "access":
        raise UnauthorizedException("Token类型错误")

    user_id = payload.get("sub")
    if user_id is None:
        raise UnauthorizedException("Token数据异常")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise UnauthorizedException("用户不存在")

    if user.status != "active":
        raise ForbiddenException("账号已被禁用")

    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """要求管理员权限"""
    if current_user.role != "admin":
        raise ForbiddenException("需要管理员权限")
    return current_user


def require_student(current_user: User = Depends(get_current_user)) -> User:
    """要求学员权限"""
    if current_user.role != "student":
        raise ForbiddenException("需要学员权限")
    return current_user


def require_coach(current_user: User = Depends(get_current_user)) -> User:
    """要求教练权限"""
    if current_user.role != "coach":
        raise ForbiddenException("需要教练权限")
    return current_user
