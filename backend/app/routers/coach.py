"""教练路由"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.coach import Coach
from app.schemas.booking import CancelBookingRequest
from app.schemas.common import success_response
from app.services import booking_service, coach_service
from app.utils.dependencies import require_coach
from app.utils.exceptions import NotFoundException

router = APIRouter(prefix="/coach", tags=["教练"])


@router.get("/schedule")
def get_schedule(
    date: str | None = Query(None, description="日期 YYYY-MM-DD，默认今天"),
    coach: User = Depends(require_coach),
    db: Session = Depends(get_db)
):
    """我的排课"""
    c = db.query(Coach).filter(Coach.user_id == coach.id).first()
    if not c:
        raise NotFoundException("教练档案不存在")

    result = booking_service.get_coach_schedule(db, c.id, date)
    return success_response(result)


@router.post("/bookings/{booking_id}/confirm")
def confirm_booking(booking_id: int,
                    coach: User = Depends(require_coach),
                    db: Session = Depends(get_db)):
    """确认预约"""
    result = booking_service.confirm_booking(db, booking_id, coach.id)
    return success_response(result)


@router.post("/bookings/{booking_id}/reject")
def reject_booking(booking_id: int, req: CancelBookingRequest,
                   coach: User = Depends(require_coach),
                   db: Session = Depends(get_db)):
    """拒绝预约"""
    result = booking_service.reject_booking(db, booking_id, coach.id, req.cancel_reason)
    return success_response(result)


@router.get("/stats")
def get_stats(
    month: str | None = Query(None, description="月份 YYYY-MM，默认当月"),
    coach: User = Depends(require_coach),
    db: Session = Depends(get_db)
):
    """教练统计"""
    from datetime import date
    c = db.query(Coach).filter(Coach.user_id == coach.id).first()
    if not c:
        raise NotFoundException("教练档案不存在")

    if not month:
        today = date.today()
        month = f"{today.year}-{today.month:02d}"

    result = coach_service.get_coach_stats(db, c.id, month)
    return success_response(result)
