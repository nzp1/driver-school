"""学员模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from app.database import Base


class Student(Base):
    __tablename__ = "student"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("user.id"), unique=True, nullable=False)
    id_card = Column(String(18), default="")
    license_type = Column(String(10), nullable=False)  # C1 / C2
    total_sessions = Column(Integer, default=0)
    used_sessions = Column(Integer, default=0)
    remaining_sessions = Column(Integer, default=0)
    status = Column(String(20), default="active")  # active / exhausted / expired
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
