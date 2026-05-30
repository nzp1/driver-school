"""学员业务逻辑"""
import math
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.student import Student
from app.models.recharge_log import RechargeLog
from app.utils.security import hash_password
from app.utils.exceptions import BusinessException, NotFoundException, ConflictException


def create_student(db: Session, phone: str, password: str, name: str,
                   id_card: str, license_type: str) -> dict:
    """创建学员"""
    # 检查手机号是否已注册
    existing = db.query(User).filter(User.phone == phone).first()
    if existing:
        raise ConflictException(f"手机号 {phone} 已被注册")

    if license_type not in ("C1", "C2"):
        raise BusinessException(message="驾照类型必须为 C1 或 C2")

    # 创建用户
    user = User(
        phone=phone,
        password_hash=hash_password(password),
        name=name,
        role="student"
    )
    db.add(user)
    db.flush()

    # 创建学员档案
    student = Student(
        user_id=user.id,
        id_card=id_card,
        license_type=license_type
    )
    db.add(student)
    db.commit()
    db.refresh(student)

    return _build_student_response(student, user)


def get_students(db: Session, keyword: str | None, status: str | None,
                 page: int, page_size: int) -> dict:
    """获取学员列表"""
    query = db.query(Student).join(User, Student.user_id == User.id)

    if keyword:
        query = query.filter(
            (User.name.contains(keyword)) | (User.phone.contains(keyword))
        )
    if status:
        query = query.filter(Student.status == status)

    total = query.count()
    students = query.order_by(Student.created_at.desc()) \
        .offset((page - 1) * page_size) \
        .limit(page_size) \
        .all()

    items = []
    for s in students:
        user = db.query(User).filter(User.id == s.user_id).first()
        items.append(_build_student_response(s, user))

    return {"items": items, "total": total, "page": page, "page_size": page_size}


def get_student_detail(db: Session, student_id: int) -> dict:
    """获取学员详情"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise NotFoundException("学员不存在")

    user = db.query(User).filter(User.id == student.user_id).first()

    # 充值记录
    logs = db.query(RechargeLog) \
        .filter(RechargeLog.student_id == student_id) \
        .order_by(RechargeLog.created_at.desc()) \
        .limit(10).all()

    result = _build_student_response(student, user)
    result["recharge_logs"] = [
        {
            "id": log.id,
            "amount": log.amount,
            "sessions_added": log.sessions_added,
            "price_per_session": log.price_per_session,
            "remark": log.remark,
            "created_at": str(log.created_at)
        } for log in logs
    ]
    return result


def update_student(db: Session, student_id: int, data: dict) -> dict:
    """更新学员"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise NotFoundException("学员不存在")

    user = db.query(User).filter(User.id == student.user_id).first()

    if data.get("name") is not None:
        user.name = data["name"]
    if data.get("id_card") is not None:
        student.id_card = data["id_card"]
    if data.get("license_type") is not None:
        student.license_type = data["license_type"]
    if data.get("status") is not None:
        student.status = data["status"]

    db.commit()
    db.refresh(student)
    return _build_student_response(student, user)


def delete_student(db: Session, student_id: int):
    """删除学员（软删除）"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise NotFoundException("学员不存在")

    user = db.query(User).filter(User.id == student.user_id).first()
    user.status = "disabled"
    student.status = "disabled"
    db.commit()


def recharge(db: Session, student_id: int, amount: float,
             price_per_session: float, operator_id: int, remark: str) -> dict:
    """学员充值"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise NotFoundException("学员不存在")

    sessions_added = math.floor(amount / price_per_session)
    if sessions_added <= 0:
        raise BusinessException(message="充值金额不足以购买1个课时")

    # 记录充值日志
    log = RechargeLog(
        student_id=student_id,
        amount=amount,
        sessions_added=sessions_added,
        price_per_session=price_per_session,
        operator_id=operator_id,
        remark=remark
    )
    db.add(log)

    # 更新课时
    student.total_sessions += sessions_added
    student.remaining_sessions += sessions_added
    if student.status == "exhausted":
        student.status = "active"

    db.commit()
    db.refresh(log)

    return {
        "recharge_id": log.id,
        "student_id": student_id,
        "amount": amount,
        "sessions_added": sessions_added,
        "price_per_session": price_per_session,
        "remaining_sessions": student.remaining_sessions
    }


def get_recharge_logs(db: Session, student_id: int, start_date: str | None,
                      end_date: str | None, page: int, page_size: int) -> dict:
    """查询充值记录"""
    query = db.query(RechargeLog).filter(RechargeLog.student_id == student_id)

    if start_date:
        query = query.filter(RechargeLog.created_at >= start_date)
    if end_date:
        query = query.filter(RechargeLog.created_at <= end_date + " 23:59:59")

    total = query.count()
    logs = query.order_by(RechargeLog.created_at.desc()) \
        .offset((page - 1) * page_size) \
        .limit(page_size).all()

    items = [{
        "id": log.id,
        "student_id": log.student_id,
        "amount": log.amount,
        "sessions_added": log.sessions_added,
        "price_per_session": log.price_per_session,
        "remark": log.remark,
        "created_at": str(log.created_at)
    } for log in logs]

    return {"items": items, "total": total, "page": page, "page_size": page_size}


def _build_student_response(student: Student, user: User) -> dict:
    """构建学员响应数据"""
    return {
        "id": student.id,
        "user_id": student.user_id,
        "phone": user.phone,
        "name": user.name,
        "id_card": student.id_card,
        "license_type": student.license_type,
        "total_sessions": student.total_sessions,
        "used_sessions": student.used_sessions,
        "remaining_sessions": student.remaining_sessions,
        "status": student.status,
        "created_at": str(student.created_at)
    }
