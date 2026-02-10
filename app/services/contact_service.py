"""
联系人服务
处理联系人相关的操作
"""
import logging
from typing import Dict, List, Any

from .base_service import BaseService
from .client_manager import client_manager

logger = logging.getLogger(__name__)


class ContactService(BaseService):
    """联系人服务类"""
    
    def __init__(self):
        super().__init__(client_manager)
    
    async def get_contacts(self, phone_number: str) -> List[Dict]:
        """获取联系人列表"""
        client = self._get_client(phone_number)
        if not client:
            return []
        
        try:
            result = await client.get_contacts()
            
            contacts = []
            for user in result.users:
                contact_info = {
                    "id": user.id,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "username": user.username,
                    "phone_number": user.phone_number,
                    "is_contact": user.is_contact
                }
                
                contacts.append(contact_info)
            
            self._update_activity(phone_number)
            return contacts
            
        except Exception as e:
            logger.error(f"Failed to get contacts: {e}", exc_info=True)
            return []
    
    async def add_contact(self, phone_number: str, contact_phone: str, 
                         first_name: str, last_name: str = "") -> Dict[str, Any]:
        """添加联系人"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found or not authenticated")
        
        try:
            result = await client.add_contact(
                phone_number=contact_phone,
                first_name=first_name,
                last_name=last_name
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                user_id=result.user_id,
                contact_phone=contact_phone,
                first_name=first_name,
                last_name=last_name,
                action="contact_added"
            )
            
        except Exception as e:
            logger.error(f"Failed to add contact: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def delete_contact(self, phone_number: str, contact_id: int) -> Dict[str, Any]:
        """删除联系人"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.delete_contacts([contact_id])
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                contact_id=contact_id,
                action="contact_deleted"
            )
            
        except Exception as e:
            logger.error(f"Failed to delete contact: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def search_contacts(self, phone_number: str, query: str, limit: int = 20) -> List[Dict]:
        """搜索联系人"""
        client = self._get_client(phone_number)
        if not client:
            return []
        
        try:
            result = await client.search_contacts(
                query=query,
                limit=limit
            )
            
            contacts = []
            for user in result.users:
                contacts.append({
                    "id": user.id,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "username": user.username,
                    "phone_number": user.phone_number
                })
            
            self._update_activity(phone_number)
            return contacts
            
        except Exception as e:
            logger.error(f"Failed to search contacts: {e}", exc_info=True)
            return []
    
    async def import_contacts(self, phone_number: str, contacts: List[Dict]) -> Dict[str, Any]:
        """批量导入联系人"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            # 准备联系人数据
            contact_list = []
            for contact in contacts:
                contact_list.append({
                    "phone_number": contact.get("phone_number"),
                    "first_name": contact.get("first_name", ""),
                    "last_name": contact.get("last_name", "")
                })
            
            # 批量导入
            result = await client.import_contacts(contact_list)
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                imported_count=len(result.user_ids),
                user_ids=result.user_ids,
                action="contacts_imported"
            )
            
        except Exception as e:
            logger.error(f"Failed to import contacts: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def get_contact_info(self, phone_number: str, contact_id: int) -> Dict[str, Any]:
        """获取联系人详细信息"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            user = await client.get_user(contact_id)
            
            contact_info = {
                "id": user.id,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "username": user.username,
                "phone_number": user.phone_number,
                "is_contact": user.is_contact,
                "is_mutual_contact": user.is_mutual_contact,
                "is_verified": getattr(user, 'is_verified', False)
            }
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                contact_info=contact_info
            )
            
        except Exception as e:
            logger.error(f"Failed to get contact info: {e}")
            return self._create_error_response(phone_number, str(e))


# 全局服务实例
contact_service = ContactService()