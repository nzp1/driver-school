"""认证相关 Schema"""
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    phone: str = Field(..., description="手机号")
    password: str = Field(..., description="密码")


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., description="刷新Token")


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    phone: str
    name: str
    role: str
    avatar: str = ""
    created_at: str = ""

    class Config:
        from_attributes = True


class UpdateProfileRequest(BaseModel):
    name: str | None = None
    avatar: str | None = None
