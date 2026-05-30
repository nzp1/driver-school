"""预约相关 Schema"""
from pydantic import BaseModel, Field


class CreateBookingRequest(BaseModel):
    coach_id: int = Field(..., description="教练ID")
    site_id: int = Field(..., description="场地ID")
    booking_date: str = Field(..., description="预约日期 YYYY-MM-DD")
    start_time: str = Field(..., description="开始时间 HH:MM")
    end_time: str = Field(..., description="结束时间 HH:MM")


class CancelBookingRequest(BaseModel):
    cancel_reason: str = Field(default="", description="取消原因")


class BookingResponse(BaseModel):
    id: int
    student_id: int = 0
    coach_id: int = 0
    coach_name: str = ""
    student_name: str = ""
    student_phone: str = ""
    site_id: int = 0
    site_name: str = ""
    site_address: str = ""
    booking_date: str = ""
    start_time: str = ""
    end_time: str = ""
    status: str = "pending"
    cancel_reason: str = ""
    created_at: str = ""

    class Config:
        from_attributes = True


class AvailableSlot(BaseModel):
    start: str
    end: str
    available_coaches: list = []


class AvailableSite(BaseModel):
    id: int
    name: str
    address: str
    slots: list = []


class AvailableResponse(BaseModel):
    date: str
    sites: list = []
