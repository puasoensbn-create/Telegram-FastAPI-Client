
from fastapi import APIRouter
import psutil
import shutil
from datetime import datetime
from app.services.client_manager import client_manager
from app.core.config import settings
from app.schemas.base import BaseResponse, SystemHealthData, TelegramEngineStats

router = APIRouter(tags=["system"])

@router.get("/health", response_model=BaseResponse)
async def get_system_health():
    """获取系统与客户端实时健康状态 (Swagger 自动生成)"""
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = shutil.disk_usage(settings.TELEGRAM_SESSION_PATH)
    
    all_clients = client_manager.list_clients()
    ready_count = sum(1 for c in all_clients if c.get("auth_state") == "READY")
    waiting_count = sum(1 for c in all_clients if "WAIT" in c.get("auth_state", ""))
    
    issue_clients = [
        {"phone": c.get("phone_number"), "state": c.get("auth_state")}
        for c in all_clients if c.get("status") == "error"
    ]

    health_data = {
        "system": {
            "cpu_load_percent": cpu_usage,
            "memory_used_mb": round(memory.used / (1024 * 1024), 2),
            "memory_available_mb": round(memory.available / (1024 * 1024), 2),
            "disk_sessions_usage_percent": round((disk.used / disk.total) * 100, 2)
        },
        "telegram_engine": {
            "total_active_instances": len(all_clients),
            "ready_instances": ready_count,
            "authorizing_instances": waiting_count,
            "issue_clients": issue_clients
        }
    }

    return {
        "success": True,
        "data": health_data,
        "timestamp": datetime.now()
    }
