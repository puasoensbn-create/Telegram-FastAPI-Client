"""
群组服务
处理群组相关的操作
"""
import logging
from typing import Dict, List, Any

from .base_service import BaseService
from .client_manager import client_manager

logger = logging.getLogger(__name__)


class GroupService(BaseService):
    """群组服务类"""
    
    def __init__(self):
        super().__init__(client_manager)
    
    async def create_group(self, phone_number: str, title: str, user_ids: List[int]) -> Dict[str, Any]:
        """创建群组"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found or not authenticated")
        
        try:
            result = await client.create_group_chat(
                title=title,
                user_ids=user_ids
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                group_id=result.id,
                title=title,
                initial_members=len(user_ids),
                action="group_created"
            )
            
        except Exception as e:
            logger.error(f"Failed to create group: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def add_group_members(self, phone_number: str, group_id: int, user_ids: List[int]) -> Dict[str, Any]:
        """添加群组成员"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            success_count = 0
            failed_users = []
            
            for user_id in user_ids:
                try:
                    await client.add_chat_members(
                        chat_id=group_id,
                        user_ids=[user_id]
                    )
                    success_count += 1
                except Exception as e:
                    logger.warning(f"Failed to add user {user_id} to group {group_id}: {e}")
                    failed_users.append({"user_id": user_id, "error": str(e)})
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                group_id=group_id,
                added_count=success_count,
                failed_count=len(failed_users),
                failed_users=failed_users,
                action="members_added"
            )
            
        except Exception as e:
            logger.error(f"Failed to add group members: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def get_group_members(self, phone_number: str, group_id: int, limit: int = 200) -> Dict[str, Any]:
        """获取群组成员"""
        client = self._get_client(phone_number)
        if not client:
            return {
                "success": False,
                "error": "Client not found",
                "members": []
            }
        
        try:
            result = await client.get_chat_members(
                chat_id=group_id,
                limit=limit
            )
            
            members = []
            for member in result.members:
                member_info = {
                    "user_id": member.user_id,
                    "role": self._get_member_role_string(member),
                    "joined_date": member.joined_chat_date.isoformat() if hasattr(member.joined_chat_date, 'isoformat') else str(member.joined_chat_date)
                }
                
                # 尝试获取用户详细信息
                try:
                    user = await client.get_user(member.user_id)
                    member_info.update({
                        "first_name": user.first_name,
                        "last_name": user.last_name,
                        "username": user.username
                    })
                except Exception as user_error:
                    logger.warning(f"Could not get user info for {member.user_id}: {user_error}")
                
                members.append(member_info)
            
            self._update_activity(phone_number)
            
            return {
                "success": True,
                "phone_number": phone_number,
                "group_id": group_id,
                "total_members": len(members),
                "members": members
            }
            
        except Exception as e:
            logger.error(f"Failed to get group members: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "members": []
            }
    
    async def update_group_title(self, phone_number: str, group_id: int, title: str) -> Dict[str, Any]:
        """更新群组标题"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.set_chat_title(
                chat_id=group_id,
                title=title
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                group_id=group_id,
                new_title=title,
                action="group_title_updated"
            )
            
        except Exception as e:
            logger.error(f"Failed to update group title: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def update_group_description(self, phone_number: str, group_id: int, description: str) -> Dict[str, Any]:
        """更新群组描述"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.set_chat_description(
                chat_id=group_id,
                description=description
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                group_id=group_id,
                new_description=description,
                action="group_description_updated"
            )
            
        except Exception as e:
            logger.error(f"Failed to update group description: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def promote_group_admin(self, phone_number: str, group_id: int, user_id: int) -> Dict[str, Any]:
        """提升群组成员为管理员"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.set_chat_member_status(
                chat_id=group_id,
                user_id=user_id,
                status="administrator"
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                group_id=group_id,
                user_id=user_id,
                new_role="administrator",
                action="member_promoted"
            )
            
        except Exception as e:
            logger.error(f"Failed to promote group admin: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def remove_group_member(self, phone_number: str, group_id: int, user_id: int) -> Dict[str, Any]:
        """移除群组成员"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.set_chat_member_status(
                chat_id=group_id,
                user_id=user_id,
                status="left"
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                group_id=group_id,
                user_id=user_id,
                action="member_removed"
            )
            
        except Exception as e:
            logger.error(f"Failed to remove group member: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    def _get_member_role_string(self, member) -> str:
        """获取成员角色的字符串表示"""
        status_str = str(member.status).lower()
        if "creator" in status_str:
            return "creator"
        elif "administrator" in status_str:
            return "administrator"
        elif "member" in status_str:
            return "member"
        elif "restricted" in status_str:
            return "restricted"
        elif "left" in status_str:
            return "left"
        elif "banned" in status_str:
            return "banned"
        else:
            return status_str


# 全局服务实例
group_service = GroupService()