"""
API端点模块初始化
"""
from . import auth, messages, chats, groups, contacts, settings

__all__ = [
    'auth',
    'messages', 
    'chats',
    'groups',
    'contacts',
    'settings'
]