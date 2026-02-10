"""
群组服务 - 兼容 TDLib 原始方法版
"""
import asyncio
import logging
from typing import Dict, List, Any

from .base_service import BaseService
from .client_manager import client_manager

logger = logging.getLogger(__name__)

class GroupService(BaseService):
    def __init__(self):
        super().__init__(client_manager)
    
    async def join_group_by_link(self, phone_number: str, invite_link: str) -> Dict[str, Any]:
        """通过邀请链接加入群组"""
        client_info = client_manager.get_client_info(phone_number)
        if not client_info: return {"success": False}
        
        try:
            # 1. 检查链接合法性
            result = client_info.client.call_method('joinChatByInviteLink', {
                'invite_link': invite_link
            })
            result.wait()
            
            if result.error:
                return {"success": False, "error": result.error_info}
                
            return {"success": True, "chat": result.update}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_group_members(self, phone_number: str, group_id: int, limit: int = 50) -> Dict[str, Any]:
        """获取群组成员"""
        client_info = client_manager.get_client_info(phone_number)
        if not client_info: return {"success": False}
        
        try:
            # 注意：超级群和普通群获取成员的方法不同
            # 这里统一使用 getChat {id} 
            result = client_info.client.call_method('getChat', {'chat_id': int(group_id)})
            result.wait()
            
            return {
                "success": True,
                "chat_info": result.update
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def create_group(self, phone_number: str, title: str, user_ids: List[int]) -> Dict[str, Any]:
        """创建基础群组"""
        client_info = client_manager.get_client_info(phone_number)
        if not client_info: return {"success": False}
        
        try:
            result = client_info.client.call_method('createNewBasicGroupChat', {
                'user_ids': [int(u) for u in user_ids],
                'title': title
            })
            result.wait()
            return {"success": True, "group": result.update}
        except Exception as e:
            return {"success": False, "error": str(e)}

# 全局服务实例
group_service = GroupService()
