"""
API路由聚合文件
将所有端点路由整合到一起
"""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    messages,
    chats,
    groups,
    contacts,
    settings
)

api_router = APIRouter()

# 注册所有路由
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(messages.router, prefix="/messages", tags=["messages"])
api_router.include_router(chats.router, prefix="/chats", tags=["chats"])
api_router.include_router(groups.router, prefix="/groups", tags=["groups"])
api_router.include_router(contacts.router, prefix="/contacts", tags=["contacts"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])

# 健康检查端点
@api_router.get("/health", tags=["health"])
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "message": "Telegram API is running",
        "version": "1.0.0"
    }

@api_router.get("/", tags=["info"])
async def api_info():
    """API信息"""
    return {
        "name": "Telegram FastAPI Client",
        "version": "1.0.0",
        "description": "基于FastAPI和python-telegram的Telegram客户端API",
        "endpoints": [
            {"path": "/api/v1/auth", "description": "认证相关接口"},
            {"path": "/api/v1/messages", "description": "消息相关接口"},
            {"path": "/api/v1/chats", "description": "聊天相关接口"},
            {"path": "/api/v1/groups", "description": "群组相关接口"},
            {"path": "/api/v1/contacts", "description": "联系人相关接口"},
            {"path": "/api/v1/settings", "description": "设置相关接口"}
        ]
    }