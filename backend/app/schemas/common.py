"""通用响应与分页模型"""
from typing import Any, Generic, TypeVar, Optional, List
from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel):
    """统一响应格式"""
    code: int = 200
    message: str = "success"
    data: Any = None


class PageData(BaseModel):
    """分页数据"""
    items: list = []
    total: int = 0
    page: int = 1
    page_size: int = 20


def success_response(data: Any = None, message: str = "success") -> dict:
    """成功响应"""
    return {"code": 200, "message": message, "data": data}


def error_response(code: int = 400, message: str = "error", data: Any = None) -> dict:
    """失败响应"""
    return {"code": code, "message": message, "data": data}


def page_response(items: list, total: int, page: int = 1, page_size: int = 20) -> dict:
    """分页响应"""
    return success_response(data={
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    })
