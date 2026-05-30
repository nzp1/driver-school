"""学员路由"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.student import Student
from app.schemas.booking import CreateBookingRequest, CancelBookingRequest
from app.schemas.common import success_response, page_response
from app.services import booking_service
from app.utils.dependencies import require_student
from app.utils.exceptions import NotFoundException

router = APIRouter(prefix="/student", tags=["学员"])


@router.get("/available")
def get_available(
    date: str = Query(..., description="预约日期 YYYY-MM-DD"),
    site_id: int | None = Query(None, description="场地ID"),
    student: User = Depends(require_student),
    db: Session = Depends(get_db)
):
    """查看可用时段"""
    result = booking_service.get_available_slots(db, date, site_id)
    return success_response(result)


@router.post("/bookings")
def create_booking(req: CreateBookingRequest,
                   student: User = Depends(require_student),
                   db: Session = Depends(get_db)):
    """创建预约"""
    # 获取学员档案
    stu = db.query(Student).filter(Student.user_id == student.id).first()
    if not stu:
        raise NotFoundException("学员档案不存在")

    result = booking_service.create_booking(
        db, stu.id, req.coach_id, req.site_id,
        req.booking_date, req.start_time, req.end_time
    )
    return success_response(result)


@router.get("/bookings")
def list_bookings(
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    student: User = Depends(require_student),
    db: Session = Depends(get_db)
):
    """我的预约列表"""
    stu = db.query(Student).filter(Student.user_id == student.id).first()
    if not stu:
        raise NotFoundException("学员档案不存在")

    result = booking_service.get_student_bookings(db, stu.id, status, page, page_size)
    return page_response(result["items"], result["total"], result["page"], result["page_size"])


@router.post("/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: int, req: CancelBookingRequest,
                   student: User = Depends(require_student),
                   db: Session = Depends(get_db)):
    """取消预约"""
    result = booking_service.cancel_booking(db, booking_id, "student", req.cancel_reason, student.id)
    return success_response(result)


@router.get("/sessions")
def get_sessions(student: User = Depends(require_student),
                 db: Session = Depends(get_db)):
    """我的课时信息"""
    stu = db.query(Student).filter(Student.user_id == student.id).first()
    if not stu:
        raise NotFoundException("学员档案不存在")

    # 充值记录
    from app.models.recharge_log import RechargeLog
    logs = db.query(RechargeLog) \
        .filter(RechargeLog.student_id == stu.id) \
        .order_by(RechargeLog.created_at.desc()) \
        .limit(20).all()

    return success_response({
        "total_sessions": stu.total_sessions,
        "used_sessions": stu.used_sessions,
        "remaining_sessions": stu.remaining_sessions,
        "recharge_logs": [{
            "id": log.id,
            "amount": log.amount,
            "sessions_added": log.sessions_added,
            "created_at": str(log.created_at)
        } for log in logs]
    })


@router.get("/recharge-logs")
def get_recharge_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    student: User = Depends(require_student),
    db: Session = Depends(get_db)
):
    """我的充值记录"""
    from app.services import student_service

    stu = db.query(Student).filter(Student.user_id == student.id).first()
    if not stu:
        raise NotFoundException("学员档案不存在")

    result = student_service.get_recharge_logs(db, stu.id, None, None, page, page_size)
    return page_response(result["items"], result["total"], result["page"], result["page_size"])
