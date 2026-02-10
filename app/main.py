"""
FastAPI应用主入口
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.api.v1.api import api_router
from app.services.client_manager import client_manager
from app.utils.logging import setup_logging, get_logger
from dotenv import load_dotenv

load_dotenv()

# 首先初始化日志系统
setup_logging()
logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}...")
    
    try:
        # 初始化Telegram客户端管理器
        await client_manager.initialize()
        logger.info("Telegram client manager initialized")
    except Exception as e:
        logger.error(f"Failed to initialize client manager: {e}")
        raise
    
    yield
    
    # 关闭时
    logger.info(f"Shutting down {settings.PROJECT_NAME}...")
    try:
        await client_manager.shutdown_all()
        logger.info("All Telegram clients shut down")
    except Exception as e:
        logger.error(f"Error shutting down clients: {e}")

# 创建FastAPI应用
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="基于FastAPI和python-telegram的Telegram客户端API",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan
)

# 配置CORS
# if hasattr(settings, 'BACKEND_CORS_ORIGINS') and settings.BACKEND_CORS_ORIGINS:
#     app.add_middleware(
#         CORSMiddleware,
#         allow_origins=[str(origin).strip() for origin in settings.BACKEND_CORS_ORIGINS],
#         allow_credentials=True,
#         allow_methods=["*"],
#         allow_headers=["*"],
#     )

# 包含API路由
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/", tags=["Root"])
async def root():
    """根端点"""
    return {
        "message": f"Welcome to {settings.PROJECT_NAME} v{settings.VERSION}",
        "docs": "/docs" if settings.DEBUG else None,
        "api_version": "v1",
        "status": "running"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )