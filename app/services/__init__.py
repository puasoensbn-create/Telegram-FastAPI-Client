"""
服务模块初始化
导出所有服务实例
"""
from .client_manager import client_manager
from .authentication_service import auth_service
from .message_service import message_service
from .chat_service import chat_service
from .group_service import group_service
from .contact_service import contact_service
from .settings_service import settings_service

__all__ = [
    'client_manager',
    'auth_service',
    'message_service',
    'chat_service',
    'group_service',
    'contact_service',
    'settings_service'
]