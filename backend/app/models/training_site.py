"""训练场地模型"""
import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from app.database import Base


class TrainingSite(Base):
    __tablename__ = "training_site"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    address = Column(String(500), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    capacity = Column(Integer, default=5)
    available_slots = Column(Text, default="[]")  # JSON
    status = Column(String(20), default="active")  # active / inactive
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def get_available_slots(self) -> list:
        """解析可用时段 JSON"""
        try:
            return json.loads(self.available_slots or "[]")
        except (json.JSONDecodeError, TypeError):
            return []

    def set_available_slots(self, slots: list):
        """设置可用时段 JSON"""
        self.available_slots = json.dumps(slots, ensure_ascii=False)
