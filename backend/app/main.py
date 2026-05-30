"""FastAPI 应用入口"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import init_db, seed_admin
from app.routers import auth, admin, student, coach
from app.utils.exceptions import BusinessException

# 创建应用
app = FastAPI(
    title="驾校陪练系统 API",
    description="驾校陪练管理系统后端接口",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 全局异常处理
@app.exception_handler(BusinessException)
async def business_exception_handler(request: Request, exc: BusinessException):
    return JSONResponse(
        status_code=200,
        content={
            "code": exc.code,
            "message": exc.message,
            "data": None
        }
    )


# 注册路由
app.include_router(auth.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(student.router, prefix="/api/v1")
app.include_router(coach.router, prefix="/api/v1")


# 根路径
@app.get("/")
def root():
    return {
        "name": "驾校陪练系统 API",
        "version": "1.0.0",
        "docs": "/docs"
    }


# 应用启动事件
@app.on_event("startup")
def on_startup():
    """初始化数据库和默认数据"""
    init_db()
    seed_admin()
    print("✅ 数据库初始化完成")
    print("📖 API 文档: http://localhost:8000/docs")
