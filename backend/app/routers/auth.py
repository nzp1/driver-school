"""认证路由"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import LoginRequest, RefreshTokenRequest, UpdateProfileRequest
from app.schemas.common import success_response
from app.services import auth_service
from app.utils.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """登录"""
    result = auth_service.authenticate(db, req.phone, req.password)
    return success_response(result)


@router.post("/refresh")
def refresh_token(req: RefreshTokenRequest, db: Session = Depends(get_db)):
    """刷新 Token"""
    result = auth_service.refresh_access_token(db, req.refresh_token)
    return success_response(result)


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return success_response({
        "id": current_user.id,
        "phone": current_user.phone,
        "name": current_user.name,
        "role": current_user.role,
        "avatar": current_user.avatar,
        "created_at": str(current_user.created_at)
    })


@router.put("/me")
def update_me(req: UpdateProfileRequest,
              current_user: User = Depends(get_current_user),
              db: Session = Depends(get_db)):
    """修改个人信息"""
    user = auth_service.update_profile(db, current_user, req.name, req.avatar)
    return success_response({
        "id": user.id,
        "phone": user.phone,
        "name": user.name,
        "role": user.role,
        "avatar": user.avatar
    })
