"""
基础服务类 - 工业标准响应版
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class BaseService:
    def __init__(self, client_manager):
        self.client_manager = client_manager
    
    def _get_client_info(self, phone_number: str):
        return self.client_manager.get_client_info(phone_number)
    
    def _success(self, data: Any = None, message: str = "Success") -> Dict[str, Any]:
        """统一成功返回格式"""
        return {
            "success": True,
            "data": data,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
    
    def _error(self, error: str, code: int = 400) -> Dict[str, Any]:
        """统一错误返回格式"""
        return {
            "success": False,
            "error": str(error),
            "code": code,
            "timestamp": datetime.now().isoformat()
        }

    def _update_activity(self, phone_number: str):
        info = self._get_client_info(phone_number)
        if info:
            info.update_activity()
