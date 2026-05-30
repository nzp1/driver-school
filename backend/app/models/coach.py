"""教练模型"""
import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from app.database import Base


class Coach(Base):
    __tablename__ = "coach"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("user.id"), unique=True, nullable=False)
    license_no = Column(String(50), default="")
    max_daily_sessions = Column(Integer, default=8)
    service_areas = Column(Text, default="[]")  # JSON 数组
    status = Column(String(20), default="active")  # active / inactive
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def get_service_areas(self) -> list:
        """解析服务区域 JSON"""
        try:
            return json.loads(self.service_areas or "[]")
        except (json.JSONDecodeError, TypeError):
            return []

    def set_service_areas(self, areas: list):
        """设置服务区域 JSON"""
        self.service_areas = json.dumps(areas, ensure_ascii=False)
