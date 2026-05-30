"""教练业务逻辑"""
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.coach import Coach
from app.models.booking import Booking
from app.utils.security import hash_password
from app.utils.exceptions import NotFoundException, ConflictException


def create_coach(db: Session, phone: str, password: str, name: str,
                 license_no: str, max_daily_sessions: int, service_areas: list) -> dict:
    """创建教练"""
    existing = db.query(User).filter(User.phone == phone).first()
    if existing:
        raise ConflictException(f"手机号 {phone} 已被注册")

    user = User(
        phone=phone,
        password_hash=hash_password(password),
        name=name,
        role="coach"
    )
    db.add(user)
    db.flush()

    coach = Coach(
        user_id=user.id,
        license_no=license_no,
        max_daily_sessions=max_daily_sessions,
    )
    coach.set_service_areas(service_areas)
    db.add(coach)
    db.commit()
    db.refresh(coach)

    return _build_coach_response(coach, user)


def get_coaches(db: Session, keyword: str | None, status: str | None,
                page: int, page_size: int) -> dict:
    """获取教练列表"""
    query = db.query(Coach).join(User, Coach.user_id == User.id)

    if keyword:
        query = query.filter(
            (User.name.contains(keyword)) | (User.phone.contains(keyword))
        )
    if status:
        query = query.filter(Coach.status == status)

    total = query.count()
    coaches = query.order_by(Coach.created_at.desc()) \
        .offset((page - 1) * page_size) \
        .limit(page_size).all()

    items = []
    for c in coaches:
        user = db.query(User).filter(User.id == c.user_id).first()
        items.append(_build_coach_response(c, user))

    return {"items": items, "total": total, "page": page, "page_size": page_size}


def get_coach_detail(db: Session, coach_id: int) -> dict:
    """获取教练详情"""
    coach = db.query(Coach).filter(Coach.id == coach_id).first()
    if not coach:
        raise NotFoundException("教练不存在")

    user = db.query(User).filter(User.id == coach.user_id).first()
    return _build_coach_response(coach, user)


def update_coach(db: Session, coach_id: int, data: dict) -> dict:
    """更新教练"""
    coach = db.query(Coach).filter(Coach.id == coach_id).first()
    if not coach:
        raise NotFoundException("教练不存在")

    user = db.query(User).filter(User.id == coach.user_id).first()

    if data.get("name") is not None:
        user.name = data["name"]
    if data.get("license_no") is not None:
        coach.license_no = data["license_no"]
    if data.get("max_daily_sessions") is not None:
        coach.max_daily_sessions = data["max_daily_sessions"]
    if data.get("service_areas") is not None:
        coach.set_service_areas(data["service_areas"])
    if data.get("status") is not None:
        coach.status = data["status"]

    db.commit()
    db.refresh(coach)
    return _build_coach_response(coach, user)


def delete_coach(db: Session, coach_id: int):
    """删除教练（软删除）"""
    coach = db.query(Coach).filter(Coach.id == coach_id).first()
    if not coach:
        raise NotFoundException("教练不存在")

    user = db.query(User).filter(User.id == coach.user_id).first()
    user.status = "disabled"
    coach.status = "inactive"
    db.commit()


def get_coach_stats(db: Session, coach_id: int, month: str) -> dict:
    """教练统计"""
    from sqlalchemy import func, extract

    coach = db.query(Coach).filter(Coach.id == coach_id).first()
    if not coach:
        raise NotFoundException("教练不存在")

    # 解析月份
    year, mon = map(int, month.split("-"))

    bookings = db.query(Booking).filter(
        Booking.coach_id == coach_id,
        extract("year", Booking.booking_date) == year,
        extract("month", Booking.booking_date) == mon
    ).all()

    total = len(bookings)
    completed = sum(1 for b in bookings if b.status == "completed")
    cancelled = sum(1 for b in bookings if b.status == "cancelled")
    total_hours = sum(
        (b.end_time.hour - b.start_time.hour) for b in bookings
        if b.status in ("confirmed", "completed")
    )

    return {
        "month": month,
        "total_bookings": total,
        "completed_bookings": completed,
        "cancelled_bookings": cancelled,
        "total_hours": total_hours
    }


def _build_coach_response(coach: Coach, user: User) -> dict:
    """构建教练响应数据"""
    return {
        "id": coach.id,
        "user_id": coach.user_id,
        "phone": user.phone,
        "name": user.name,
        "license_no": coach.license_no,
        "max_daily_sessions": coach.max_daily_sessions,
        "service_areas": coach.get_service_areas(),
        "status": coach.status,
        "created_at": str(coach.created_at)
    }
