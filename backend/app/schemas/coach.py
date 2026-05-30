"""教练相关 Schema"""
from pydantic import BaseModel, Field


class CreateCoachRequest(BaseModel):
    phone: str = Field(..., description="手机号")
    password: str = Field(..., min_length=6, description="密码")
    name: str = Field(..., description="姓名")
    license_no: str = Field(default="", description="教练证号")
    max_daily_sessions: int = Field(default=8, description="每日最大排课数")
    service_areas: list = Field(default=[], description="服务区域")


class UpdateCoachRequest(BaseModel):
    name: str | None = None
    license_no: str | None = None
    max_daily_sessions: int | None = None
    service_areas: list | None = None
    status: str | None = None


class CoachResponse(BaseModel):
    id: int
    user_id: int
    phone: str
    name: str
    license_no: str = ""
    max_daily_sessions: int = 8
    service_areas: list = []
    status: str = "active"
    created_at: str = ""

    class Config:
        from_attributes = True


class CoachScheduleResponse(BaseModel):
    date: str
    bookings: list = []
    total: int = 0


class CoachStatsResponse(BaseModel):
    month: str
    total_bookings: int
    completed_bookings: int
    cancelled_bookings: int
    total_hours: int
