"""
API路由聚合文件 - 含系统监控模块
"""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    system,
    auth,
    messages,
    chats,
    groups,
    contacts,
    settings
)

api_router = APIRouter()

# 注册所有路由
api_router.include_router(system.router, prefix="/system", tags=["system"])
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(messages.router, prefix="/messages", tags=["messages"])
api_router.include_router(chats.router, prefix="/chats", tags=["chats"])
api_router.include_router(groups.router, prefix="/groups", tags=["groups"])
api_router.include_router(contacts.router, prefix="/contacts", tags=["contacts"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])

# 健康检查端点
@api_router.get("/health", tags=["health"])
async def health_check():
    """基础健康检查"""
    return {
        "status": "healthy",
        "message": "Telegram API Engine is running",
        "version": "1.0.0"
    }

@api_router.get("/", tags=["info"])
async def api_info():
    """API信息概览"""
    return {
        "name": "Telegram FastAPI Client",
        "version": "1.0.0",
        "endpoints": [
            {"path": "/api/v1/system/health", "description": "系统状态与资源监控"},
            {"path": "/api/v1/auth", "description": "认证相关接口"},
            {"path": "/api/v1/messages", "description": "消息相关接口"}
        ]
    }
