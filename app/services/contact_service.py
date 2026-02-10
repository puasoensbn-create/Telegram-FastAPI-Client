"""
联系人服务 - 兼容 TDLib 原始方法版
"""
import asyncio
import logging
from typing import Dict, List, Any

from .base_service import BaseService
from .client_manager import client_manager

logger = logging.getLogger(__name__)

class ContactService(BaseService):
    def __init__(self):
        super().__init__(client_manager)
    
    async def get_contacts(self, phone_number: str) -> List[Dict]:
        """获取联系人列表 - 原始指令版"""
        client_info = client_manager.get_client_info(phone_number)
        if not client_info: return []
        
        try:
            # 1. 获取所有联系人的 User ID
            result = client_info.client.call_method('getContacts', {})
            result.wait()
            if result.error: return []
            
            user_ids = result.update.get('user_ids', [])
            contacts = []
            
            # 2. 批量获取用户信息 (为提高性能，可以做成异步并发)
            for u_id in user_ids[:50]: # 限制前50个，防止阻塞
                user_res = client_info.client.call_method('getUser', {'user_id': u_id})
                user_res.wait()
                if not user_res.error:
                    u = user_res.update
                    contacts.append({
                        "id": u.get('id'),
                        "first_name": u.get('first_name'),
                        "last_name": u.get('last_name'),
                        "phone_number": u.get('phone_number'),
                        "username": u.get('username')
                    })
            return contacts
        except Exception as e:
            logger.error(f"Failed to get contacts: {e}")
            return []

    async def add_contact(self, phone_number: str, contact_phone: str, 
                         first_name: str, last_name: str = "") -> Dict[str, Any]:
        """通过手机号导入联系人"""
        client_info = client_manager.get_client_info(phone_number)
        if not client_info: return {"success": False}
        
        try:
            # TDLib 添加联系人通常使用 importContacts
            result = client_info.client.call_method('importContacts', {
                'contacts': [{
                    '@type': 'contact',
                    'phone_number': contact_phone,
                    'first_name': first_name,
                    'last_name': last_name
                }]
            })
            result.wait()
            if result.error: return {"success": False, "error": result.error_info}
            
            return {"success": True, "user_ids": result.update.get('user_ids')}
        except Exception as e:
            return {"success": False, "error": str(e)}

# 全局服务实例
contact_service = ContactService()
