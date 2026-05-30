"""场地业务逻辑"""
from sqlalchemy.orm import Session
from app.models.training_site import TrainingSite
from app.utils.exceptions import NotFoundException


def create_site(db: Session, name: str, address: str, latitude: float | None,
                longitude: float | None, capacity: int, available_slots: list) -> dict:
    """创建场地"""
    site = TrainingSite(
        name=name,
        address=address,
        latitude=latitude,
        longitude=longitude,
        capacity=capacity
    )
    site.set_available_slots(available_slots)
    db.add(site)
    db.commit()
    db.refresh(site)
    return _build_site_response(site)


def get_sites(db: Session) -> list:
    """获取场地列表"""
    sites = db.query(TrainingSite).order_by(TrainingSite.id).all()
    return [_build_site_response(s) for s in sites]


def update_site(db: Session, site_id: int, data: dict) -> dict:
    """更新场地"""
    site = db.query(TrainingSite).filter(TrainingSite.id == site_id).first()
    if not site:
        raise NotFoundException("场地不存在")

    if data.get("name") is not None:
        site.name = data["name"]
    if data.get("address") is not None:
        site.address = data["address"]
    if data.get("latitude") is not None:
        site.latitude = data["latitude"]
    if data.get("longitude") is not None:
        site.longitude = data["longitude"]
    if data.get("capacity") is not None:
        site.capacity = data["capacity"]
    if data.get("available_slots") is not None:
        site.set_available_slots(data["available_slots"])
    if data.get("status") is not None:
        site.status = data["status"]

    db.commit()
    db.refresh(site)
    return _build_site_response(site)


def delete_site(db: Session, site_id: int):
    """删除场地（软删除）"""
    site = db.query(TrainingSite).filter(TrainingSite.id == site_id).first()
    if not site:
        raise NotFoundException("场地不存在")

    site.status = "inactive"
    db.commit()


def _build_site_response(site: TrainingSite) -> dict:
    """构建场地响应数据"""
    return {
        "id": site.id,
        "name": site.name,
        "address": site.address,
        "latitude": site.latitude,
        "longitude": site.longitude,
        "capacity": site.capacity,
        "available_slots": site.get_available_slots(),
        "status": site.status,
        "created_at": str(site.created_at)
    }
