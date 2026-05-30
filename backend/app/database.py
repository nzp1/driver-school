"""数据库连接与 Session 管理"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite 需要
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """获取数据库 Session（依赖注入用）"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库（创建所有表）"""
    from app.models import user, student, coach, training_site, booking, recharge_log  # noqa
    Base.metadata.create_all(bind=engine)


def seed_admin():
    """创建默认管理员"""
    from app.models.user import User
    from app.utils.security import hash_password

    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.role == "admin").first()
        if not admin:
            admin = User(
                phone="13800000000",
                password_hash=hash_password("admin123"),
                name="系统管理员",
                role="admin"
            )
            db.add(admin)
            db.commit()
            print("默认管理员已创建: 13800000000 / admin123")
    finally:
        db.close()
