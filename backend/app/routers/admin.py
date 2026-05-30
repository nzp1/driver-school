"""管理员路由"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.student import CreateStudentRequest, UpdateStudentRequest, RechargeRequest
from app.schemas.coach import CreateCoachRequest, UpdateCoachRequest
from app.schemas.site import CreateSiteRequest, UpdateSiteRequest
from app.schemas.booking import CancelBookingRequest
from app.schemas.common import success_response, page_response
from app.services import student_service, coach_service, site_service, booking_service
from app.utils.dependencies import require_admin
from app.models.user import User

router = APIRouter(prefix="/admin", tags=["管理员"])


# ============ 学员管理 ============

@router.post("/students")
def create_student(req: CreateStudentRequest,
                   admin: User = Depends(require_admin),
                   db: Session = Depends(get_db)):
    """创建学员"""
    result = student_service.create_student(
        db, req.phone, req.password, req.name, req.id_card, req.license_type
    )
    return success_response(result)


@router.get("/students")
def list_students(
    keyword: str | None = Query(None),
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """获取学员列表"""
    result = student_service.get_students(db, keyword, status, page, page_size)
    return page_response(result["items"], result["total"], result["page"], result["page_size"])


@router.get("/students/{student_id}")
def get_student(student_id: int,
                admin: User = Depends(require_admin),
                db: Session = Depends(get_db)):
    """获取学员详情"""
    result = student_service.get_student_detail(db, student_id)
    return success_response(result)


@router.put("/students/{student_id}")
def update_student(student_id: int, req: UpdateStudentRequest,
                   admin: User = Depends(require_admin),
                   db: Session = Depends(get_db)):
    """编辑学员"""
    result = student_service.update_student(db, student_id, req.model_dump(exclude_none=True))
    return success_response(result)


@router.delete("/students/{student_id}")
def delete_student(student_id: int,
                   admin: User = Depends(require_admin),
                   db: Session = Depends(get_db)):
    """删除学员"""
    student_service.delete_student(db, student_id)
    return success_response(message="删除成功")


# ============ 教练管理 ============

@router.post("/coaches")
def create_coach(req: CreateCoachRequest,
                 admin: User = Depends(require_admin),
                 db: Session = Depends(get_db)):
    """创建教练"""
    result = coach_service.create_coach(
        db, req.phone, req.password, req.name,
        req.license_no, req.max_daily_sessions, req.service_areas
    )
    return success_response(result)


@router.get("/coaches")
def list_coaches(
    keyword: str | None = Query(None),
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """获取教练列表"""
    result = coach_service.get_coaches(db, keyword, status, page, page_size)
    return page_response(result["items"], result["total"], result["page"], result["page_size"])


@router.get("/coaches/{coach_id}")
def get_coach(coach_id: int,
              admin: User = Depends(require_admin),
              db: Session = Depends(get_db)):
    """获取教练详情"""
    result = coach_service.get_coach_detail(db, coach_id)
    return success_response(result)


@router.put("/coaches/{coach_id}")
def update_coach(coach_id: int, req: UpdateCoachRequest,
                 admin: User = Depends(require_admin),
                 db: Session = Depends(get_db)):
    """编辑教练"""
    result = coach_service.update_coach(db, coach_id, req.model_dump(exclude_none=True))
    return success_response(result)


@router.delete("/coaches/{coach_id}")
def delete_coach(coach_id: int,
                 admin: User = Depends(require_admin),
                 db: Session = Depends(get_db)):
    """删除教练"""
    coach_service.delete_coach(db, coach_id)
    return success_response(message="删除成功")


# ============ 充值管理 ============

@router.post("/recharge")
def recharge(req: RechargeRequest,
             admin: User = Depends(require_admin),
             db: Session = Depends(get_db)):
    """学员充值"""
    result = student_service.recharge(
        db, req.student_id, req.amount, req.price_per_session, admin.id, req.remark
    )
    return success_response(result)


@router.get("/recharge/{student_id}")
def list_recharge_logs(
    student_id: int,
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """充值记录查询"""
    result = student_service.get_recharge_logs(db, student_id, start_date, end_date, page, page_size)
    return page_response(result["items"], result["total"], result["page"], result["page_size"])


# ============ 场地管理 ============

@router.post("/sites")
def create_site(req: CreateSiteRequest,
                admin: User = Depends(require_admin),
                db: Session = Depends(get_db)):
    """创建场地"""
    result = site_service.create_site(
        db, req.name, req.address, req.latitude, req.longitude,
        req.capacity, req.available_slots
    )
    return success_response(result)


@router.get("/sites")
def list_sites(admin: User = Depends(require_admin),
               db: Session = Depends(get_db)):
    """获取场地列表"""
    result = site_service.get_sites(db)
    return success_response(result)


@router.put("/sites/{site_id}")
def update_site(site_id: int, req: UpdateSiteRequest,
                admin: User = Depends(require_admin),
                db: Session = Depends(get_db)):
    """编辑场地"""
    result = site_service.update_site(db, site_id, req.model_dump(exclude_none=True))
    return success_response(result)


@router.delete("/sites/{site_id}")
def delete_site(site_id: int,
                admin: User = Depends(require_admin),
                db: Session = Depends(get_db)):
    """删除场地"""
    site_service.delete_site(db, site_id)
    return success_response(message="删除成功")


# ============ 预约管理 ============

@router.get("/bookings")
def list_bookings(
    date: str | None = Query(None),
    student_id: int | None = Query(None),
    coach_id: int | None = Query(None),
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """查看所有预约"""
    result = booking_service.get_all_bookings(db, date, student_id, coach_id, status, page, page_size)
    return page_response(result["items"], result["total"], result["page"], result["page_size"])


@router.post("/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: int, req: CancelBookingRequest,
                   admin: User = Depends(require_admin),
                   db: Session = Depends(get_db)):
    """管理员取消预约"""
    result = booking_service.cancel_booking(db, booking_id, "admin", req.cancel_reason, admin.id)
    return success_response(result)


# ============ 数据看板 ============

@router.get("/dashboard")
def dashboard(admin: User = Depends(require_admin),
              db: Session = Depends(get_db)):
    """数据看板"""
    result = booking_service.get_dashboard(db)
    return success_response(result)
