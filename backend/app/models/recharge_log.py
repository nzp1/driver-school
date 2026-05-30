"""充值记录模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from app.database import Base


class RechargeLog(Base):
    __tablename__ = "recharge_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    sessions_added = Column(Integer, nullable=False)
    price_per_session = Column(Float, nullable=False)
    operator_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    remark = Column(String(500), default="")
    created_at = Column(DateTime, default=datetime.utcnow)
