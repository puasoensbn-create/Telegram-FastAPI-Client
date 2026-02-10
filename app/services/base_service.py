"""
基础服务类
"""
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class BaseService:
    """所有服务的基类"""
    
    def __init__(self, client_manager):
        self.client_manager = client_manager
    
    def _get_client_info(self, identifier: str):
        """获取客户端信息"""
        try:
            return self.client_manager.get_client_info(identifier)
        except AttributeError:
            # 如果client_manager没有这个方法，尝试其他方式
            if hasattr(self.client_manager, 'clients'):
                return self.client_manager.clients.get(identifier)
            return None
    
    def _get_client(self, identifier: str):
        """获取客户端实例"""
        try:
            client_info = self._get_client_info(identifier)
            if client_info:
                if hasattr(client_info, 'client'):
                    return client_info.client
                else:
                    # 如果client_info本身就是客户端实例
                    return client_info
            return None
        except Exception as e:
            logger.error(f"Error getting client for {identifier}: {e}")
            return None
    
    def _update_activity(self, identifier: str):
        """更新客户端活动时间"""
        try:
            client_info = self._get_client_info(identifier)
            if client_info and hasattr(client_info, 'update_activity'):
                client_info.update_activity()
        except Exception as e:
            logger.warning(f"Error updating activity for {identifier}: {e}")
    
    def _create_success_response(self, identifier: str, **kwargs) -> Dict[str, Any]:
        """创建成功响应"""
        response = {
            "success": True,
            "identifier": identifier,
            "timestamp": datetime.now().isoformat()
        }
        response.update(kwargs)
        return response
    
    def _create_error_response(self, identifier: str, error_message: str, **kwargs) -> Dict[str, Any]:
        """创建错误响应"""
        response = {
            "success": False,
            "identifier": identifier,
            "error": error_message,
            "timestamp": datetime.now().isoformat()
        }
        response.update(kwargs)
        return response