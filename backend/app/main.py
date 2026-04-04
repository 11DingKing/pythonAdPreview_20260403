import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import init_db, AsyncSessionLocal
from app.core.logger import logger
from app.api import auth, department, advertisement, config, display, sort_history
from app.services.user_service import UserService
from app.services.department_service import DepartmentService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    logger.info("正在初始化数据库...")
    await init_db()
    
    # 初始化默认数据
    async with AsyncSessionLocal() as db:
        user_service = UserService(db)
        await user_service.init_admin()
        
        dept_service = DepartmentService(db)
        await dept_service.init_default_departments()
    
    logger.info("应用启动完成")
    yield
    
    # 关闭时清理
    logger.info("应用关闭")


app = FastAPI(
    title=settings.APP_NAME,
    description="局域网广告图片预览系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"全局异常: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": "服务器内部错误", "data": None}
    )


# 注册路由
app.include_router(auth.router)
app.include_router(department.router)
app.include_router(advertisement.router)
app.include_router(config.router)
app.include_router(display.router)
app.include_router(sort_history.router)

# 静态文件服务
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


@app.get("/")
async def root():
    return {"message": "广告图片预览系统 API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
