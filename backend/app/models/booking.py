"""课程预约模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Date, Time, ForeignKey
from app.database import Base


class Booking(Base):
    __tablename__ = "booking"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student.id"), nullable=False, index=True)
    coach_id = Column(Integer, ForeignKey("coach.id"), nullable=False, index=True)
    site_id = Column(Integer, ForeignKey("training_site.id"), nullable=False, index=True)
    booking_date = Column(Date, nullable=False, index=True)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    status = Column(String(20), default="pending")  # pending / confirmed / completed / cancelled
    cancel_reason = Column(String(500), default="")
    cancelled_by = Column(String(20), default="")  # student / coach / admin
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
