"""场地相关 Schema"""
from pydantic import BaseModel, Field


class CreateSiteRequest(BaseModel):
    name: str = Field(..., description="场地名称")
    address: str = Field(..., description="地址")
    latitude: float | None = Field(default=None, description="纬度")
    longitude: float | None = Field(default=None, description="经度")
    capacity: int = Field(default=5, description="同时段最大容量")
    available_slots: list = Field(default=[], description="可用时段")


class UpdateSiteRequest(BaseModel):
    name: str | None = None
    address: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    capacity: int | None = None
    available_slots: list | None = None
    status: str | None = None


class SiteResponse(BaseModel):
    id: int
    name: str
    address: str
    latitude: float | None = None
    longitude: float | None = None
    capacity: int = 5
    available_slots: list = []
    status: str = "active"
    created_at: str = ""

    class Config:
        from_attributes = True
