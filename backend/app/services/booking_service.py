"""预约业务逻辑"""
from datetime import datetime, date, time
from sqlalchemy.orm import Session
from app.models.booking import Booking
from app.models.student import Student
from app.models.coach import Coach
from app.models.training_site import TrainingSite
from app.models.user import User
from app.utils.exceptions import BusinessException, NotFoundException, ConflictException


def create_booking(db: Session, student_id: int, coach_id: int, site_id: int,
                   booking_date: str, start_time: str, end_time: str) -> dict:
    """创建预约"""
    # 解析日期时间
    b_date = datetime.strptime(booking_date, "%Y-%m-%d").date()
    s_time = datetime.strptime(start_time, "%H:%M").time()
    e_time = datetime.strptime(end_time, "%H:%M").time()

    if b_date <= date.today():
        raise BusinessException(message="预约日期必须在明天之后")

    if s_time >= e_time:
        raise BusinessException(message="开始时间必须早于结束时间")

    # 获取学员
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise NotFoundException("学员不存在")

    # 校验课时
    if student.remaining_sessions <= 0:
        raise BusinessException(message="剩余课时不足，请先充值")

    # 校验教练
    coach = db.query(Coach).filter(Coach.id == coach_id).first()
    if not coach:
        raise NotFoundException("教练不存在")

    coach_user = db.query(User).filter(User.id == coach.user_id).first()

    # 校验场地
    site = db.query(TrainingSite).filter(TrainingSite.id == site_id).first()
    if not site:
        raise NotFoundException("场地不存在")

    # 检测教练时段冲突
    coach_conflict = db.query(Booking).filter(
        Booking.coach_id == coach_id,
        Booking.booking_date == b_date,
        Booking.start_time < e_time,
        Booking.end_time > s_time,
        Booking.status.in_(["pending", "confirmed"])
    ).first()
    if coach_conflict:
        raise ConflictException("该教练在此时段已有预约")

    # 检测学员时段冲突
    student_conflict = db.query(Booking).filter(
        Booking.student_id == student_id,
        Booking.booking_date == b_date,
        Booking.start_time < e_time,
        Booking.end_time > s_time,
        Booking.status.in_(["pending", "confirmed"])
    ).first()
    if student_conflict:
        raise ConflictException("您在此时段已有预约")

    # 检测场地满载
    site_bookings = db.query(Booking).filter(
        Booking.site_id == site_id,
        Booking.booking_date == b_date,
        Booking.start_time < e_time,
        Booking.end_time > s_time,
        Booking.status.in_(["pending", "confirmed"])
    ).count()
    if site_bookings >= site.capacity:
        raise ConflictException("该场地此时段已满")

    # 创建预约
    booking = Booking(
        student_id=student_id,
        coach_id=coach_id,
        site_id=site_id,
        booking_date=b_date,
        start_time=s_time,
        end_time=e_time,
        status="pending"
    )
    db.add(booking)

    # 预扣课时
    student.remaining_sessions -= 1
    student.used_sessions += 1

    db.commit()
    db.refresh(booking)

    return {
        "id": booking.id,
        "coach_name": coach_user.name,
        "site_name": site.name,
        "booking_date": str(b_date),
        "start_time": start_time,
        "end_time": end_time,
        "status": "pending",
        "remaining_sessions": student.remaining_sessions
    }


def cancel_booking(db: Session, booking_id: int, cancelled_by: str,
                   cancel_reason: str, user_id: int) -> dict:
    """取消预约"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise NotFoundException("预约不存在")

    if booking.status not in ("pending", "confirmed"):
        raise BusinessException(message="当前状态不可取消")

    # 权限校验
    if cancelled_by == "student":
        student = db.query(Student).filter(Student.user_id == user_id).first()
        if not student or booking.student_id != student.id:
            raise BusinessException(message="只能取消自己的预约")
    elif cancelled_by == "coach":
        coach = db.query(Coach).filter(Coach.user_id == user_id).first()
        if not coach or booking.coach_id != coach.id:
            raise BusinessException(message="只能取消分配给自己的预约")

    booking.status = "cancelled"
    booking.cancel_reason = cancel_reason
    booking.cancelled_by = cancelled_by

    # 退回课时
    student = db.query(Student).filter(Student.id == booking.student_id).first()
    if student:
        student.remaining_sessions += 1
        student.used_sessions -= 1

    db.commit()
    return {"id": booking.id, "status": "cancelled"}


def confirm_booking(db: Session, booking_id: int, coach_user_id: int) -> dict:
    """教练确认预约"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise NotFoundException("预约不存在")

    if booking.status != "pending":
        raise BusinessException(message="当前状态不可确认")

    coach = db.query(Coach).filter(Coach.user_id == coach_user_id).first()
    if not coach or booking.coach_id != coach.id:
        raise BusinessException(message="只能确认分配给自己的预约")

    booking.status = "confirmed"
    db.commit()
    return {"id": booking.id, "status": "confirmed"}


def reject_booking(db: Session, booking_id: int, coach_user_id: int,
                   cancel_reason: str) -> dict:
    """教练拒绝预约"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise NotFoundException("预约不存在")

    if booking.status != "pending":
        raise BusinessException(message="当前状态不可拒绝")

    coach = db.query(Coach).filter(Coach.user_id == coach_user_id).first()
    if not coach or booking.coach_id != coach.id:
        raise BusinessException(message="只能拒绝分配给自己的预约")

    booking.status = "cancelled"
    booking.cancel_reason = cancel_reason
    booking.cancelled_by = "coach"

    # 退回课时
    student = db.query(Student).filter(Student.id == booking.student_id).first()
    if student:
        student.remaining_sessions += 1
        student.used_sessions -= 1

    db.commit()
    return {"id": booking.id, "status": "cancelled"}


def get_student_bookings(db: Session, student_id: int, status: str | None,
                         page: int, page_size: int) -> dict:
    """获取学员预约列表"""
    query = db.query(Booking).filter(Booking.student_id == student_id)
    if status:
        query = query.filter(Booking.status == status)

    total = query.count()
    bookings = query.order_by(Booking.booking_date.desc(), Booking.start_time) \
        .offset((page - 1) * page_size) \
        .limit(page_size).all()

    items = [_build_booking_detail(db, b) for b in bookings]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


def get_coach_schedule(db: Session, coach_id: int, target_date: str | None) -> dict:
    """获取教练排课"""
    if target_date:
        d = datetime.strptime(target_date, "%Y-%m-%d").date()
    else:
        d = date.today()

    bookings = db.query(Booking).filter(
        Booking.coach_id == coach_id,
        Booking.booking_date == d,
        Booking.status.in_(["pending", "confirmed"])
    ).order_by(Booking.start_time).all()

    items = []
    for b in bookings:
        student = db.query(Student).filter(Student.id == b.student_id).first()
        student_user = db.query(User).filter(User.id == student.user_id).first() if student else None
        site = db.query(TrainingSite).filter(TrainingSite.id == b.site_id).first()

        items.append({
            "id": b.id,
            "student_name": student_user.name if student_user else "",
            "student_phone": student_user.phone if student_user else "",
            "site_name": site.name if site else "",
            "site_address": site.address if site else "",
            "start_time": str(b.start_time)[:5],
            "end_time": str(b.end_time)[:5],
            "status": b.status
        })

    return {"date": str(d), "bookings": items, "total": len(items)}


def get_all_bookings(db: Session, date_str: str | None, student_id: int | None,
                     coach_id: int | None, status: str | None,
                     page: int, page_size: int) -> dict:
    """管理员获取所有预约"""
    query = db.query(Booking)

    if date_str:
        d = datetime.strptime(date_str, "%Y-%m-%d").date()
        query = query.filter(Booking.booking_date == d)
    if student_id:
        query = query.filter(Booking.student_id == student_id)
    if coach_id:
        query = query.filter(Booking.coach_id == coach_id)
    if status:
        query = query.filter(Booking.status == status)

    total = query.count()
    bookings = query.order_by(Booking.booking_date.desc(), Booking.start_time) \
        .offset((page - 1) * page_size) \
        .limit(page_size).all()

    items = [_build_booking_detail(db, b) for b in bookings]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


def get_available_slots(db: Session, date_str: str, site_id: int | None) -> dict:
    """获取可用时段"""
    d = datetime.strptime(date_str, "%Y-%m-%d").date()

    # 获取场地
    site_query = db.query(TrainingSite).filter(TrainingSite.status == "active")
    if site_id:
        site_query = site_query.filter(TrainingSite.id == site_id)
    sites = site_query.all()

    # 获取所有活跃教练
    coaches = db.query(Coach).filter(Coach.status == "active").all()

    result_sites = []
    for site in sites:
        slots = site.get_available_slots()
        slot_data = []
        for slot in slots:
            s_time = datetime.strptime(slot["start"], "%H:%M").time()
            e_time = datetime.strptime(slot["end"], "%H:%M").time()

            coach_list = []
            for coach in coaches:
                coach_user = db.query(User).filter(User.id == coach.user_id).first()
                # 检查该教练此时段是否有预约
                conflict = db.query(Booking).filter(
                    Booking.coach_id == coach.id,
                    Booking.booking_date == d,
                    Booking.start_time < e_time,
                    Booking.end_time > s_time,
                    Booking.status.in_(["pending", "confirmed"])
                ).first()

                coach_list.append({
                    "id": coach.id,
                    "name": coach_user.name if coach_user else "",
                    "is_available": conflict is None
                })

            slot_data.append({
                "start": slot["start"],
                "end": slot["end"],
                "available_coaches": coach_list
            })

        result_sites.append({
            "id": site.id,
            "name": site.name,
            "address": site.address,
            "slots": slot_data
        })

    return {"date": date_str, "sites": result_sites}


def get_dashboard(db: Session) -> dict:
    """数据看板"""
    from sqlalchemy import func, extract

    today = date.today()
    year, month = today.year, today.month

    # 今日预约
    today_bookings = db.query(Booking).filter(Booking.booking_date == today).all()
    today_total = len(today_bookings)
    today_completed = sum(1 for b in today_bookings if b.status == "completed")
    today_cancelled = sum(1 for b in today_bookings if b.status == "cancelled")
    today_pending = sum(1 for b in today_bookings if b.status == "pending")

    # 本月充值
    from app.models.recharge_log import RechargeLog
    month_recharges = db.query(RechargeLog).filter(
        extract("year", RechargeLog.created_at) == year,
        extract("month", RechargeLog.created_at) == month
    ).all()
    recharge_amount = sum(r.amount for r in month_recharges)
    recharge_count = len(month_recharges)

    # 本月课时消耗
    month_bookings = db.query(Booking).filter(
        extract("year", Booking.booking_date) == year,
        extract("month", Booking.booking_date) == month,
        Booking.status == "completed"
    ).all()
    sessions_consumed = len(month_bookings)

    # 总览
    from app.models.student import Student
    active_students = db.query(Student).filter(Student.status == "active").count()
    active_coaches = db.query(Coach).filter(Coach.status == "active").count()
    active_sites = db.query(TrainingSite).filter(TrainingSite.status == "active").count()

    return {
        "today": {
            "total_bookings": today_total,
            "completed_bookings": today_completed,
            "cancelled_bookings": today_cancelled,
            "pending_bookings": today_pending
        },
        "month": {
            "recharge_amount": recharge_amount,
            "recharge_count": recharge_count,
            "sessions_consumed": sessions_consumed
        },
        "overview": {
            "active_students": active_students,
            "active_coaches": active_coaches,
            "active_sites": active_sites
        }
    }


def _build_booking_detail(db: Session, booking: Booking) -> dict:
    """构建预约详情"""
    student = db.query(Student).filter(Student.id == booking.student_id).first()
    student_user = db.query(User).filter(User.id == student.user_id).first() if student else None
    coach = db.query(Coach).filter(Coach.id == booking.coach_id).first()
    coach_user = db.query(User).filter(User.id == coach.user_id).first() if coach else None
    site = db.query(TrainingSite).filter(TrainingSite.id == booking.site_id).first()

    return {
        "id": booking.id,
        "student_id": booking.student_id,
        "student_name": student_user.name if student_user else "",
        "student_phone": student_user.phone if student_user else "",
        "coach_id": booking.coach_id,
        "coach_name": coach_user.name if coach_user else "",
        "site_id": booking.site_id,
        "site_name": site.name if site else "",
        "site_address": site.address if site else "",
        "booking_date": str(booking.booking_date),
        "start_time": str(booking.start_time)[:5],
        "end_time": str(booking.end_time)[:5],
        "status": booking.status,
        "cancel_reason": booking.cancel_reason or "",
        "created_at": str(booking.created_at)
    }
