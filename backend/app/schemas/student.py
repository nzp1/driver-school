"""学员相关 Schema"""
from pydantic import BaseModel, Field


class CreateStudentRequest(BaseModel):
    phone: str = Field(..., description="手机号")
    password: str = Field(..., min_length=6, description="密码")
    name: str = Field(..., description="姓名")
    id_card: str = Field(default="", description="身份证号")
    license_type: str = Field(..., description="驾照类型 C1/C2")


class UpdateStudentRequest(BaseModel):
    name: str | None = None
    id_card: str | None = None
    license_type: str | None = None
    status: str | None = None


class StudentResponse(BaseModel):
    id: int
    user_id: int
    phone: str
    name: str
    id_card: str = ""
    license_type: str
    total_sessions: int = 0
    used_sessions: int = 0
    remaining_sessions: int = 0
    status: str = "active"
    created_at: str = ""

    class Config:
        from_attributes = True


class RechargeRequest(BaseModel):
    student_id: int = Field(..., description="学员ID")
    amount: float = Field(..., gt=0, description="充值金额")
    price_per_session: float = Field(..., gt=0, description="课时单价")
    remark: str = Field(default="", description="备注")


class RechargeResponse(BaseModel):
    recharge_id: int
    student_id: int
    amount: float
    sessions_added: int
    price_per_session: float
    remaining_sessions: int


class RechargeLogResponse(BaseModel):
    id: int
    student_id: int
    amount: float
    sessions_added: int
    price_per_session: float
    remark: str = ""
    created_at: str = ""

    class Config:
        from_attributes = True


class StudentSessionsResponse(BaseModel):
    total_sessions: int
    used_sessions: int
    remaining_sessions: int
    recharge_logs: list = []
