"""
聊天服务
处理聊天相关的操作
"""
import logging
from typing import Dict, List, Any, Optional

from .base_service import BaseService
from .client_manager import client_manager

logger = logging.getLogger(__name__)


class ChatService(BaseService):
    """聊天服务类"""
    
    def __init__(self):
        super().__init__(client_manager)
    
    async def get_chats(self, phone_number: str, limit: int = 100) -> List[Dict]:
        """获取聊天列表"""
        client = self._get_client(phone_number)
        if not client:
            return []
        
        try:
            result = await client.get_chats(limit=limit)
            
            chats = []
            for chat in result.chats:
                chat_data = {
                    "id": chat.id,
                    "title": chat.title,
                    "type": self._get_chat_type_string(chat),
                    "last_message_id": chat.last_message.id if chat.last_message else None,
                    "unread_count": chat.unread_count,
                    "is_pinned": chat.is_pinned
                }
                
                # 根据聊天类型添加特定字段
                chat_type = self._get_chat_type_string(chat)
                if chat_type == "private":
                    if hasattr(chat, 'user_id'):
                        chat_data["user_id"] = chat.user_id
                elif chat_type == "group":
                    chat_data["member_count"] = chat.member_count if hasattr(chat, 'member_count') else 0
                elif chat_type in ["supergroup", "channel"]:
                    chat_data["username"] = chat.username if hasattr(chat, 'username') else None
                    chat_data["member_count"] = chat.member_count if hasattr(chat, 'member_count') else 0
                
                chats.append(chat_data)
            
            self._update_activity(phone_number)
            return chats
            
        except Exception as e:
            logger.error(f"Failed to get chats: {e}", exc_info=True)
            return []
    
    async def get_chat_info(self, phone_number: str, chat_id: int) -> Optional[Dict]:
        """获取聊天详细信息"""
        client = self._get_client(phone_number)
        if not client:
            return None
        
        try:
            chat = await client.get_chat(chat_id)
            
            chat_info = {
                "id": chat.id,
                "title": chat.title,
                "type": self._get_chat_type_string(chat),
                "description": getattr(chat, 'description', None),
                "username": getattr(chat, 'username', None),
                "date": chat.date.isoformat() if hasattr(chat.date, 'isoformat') else str(chat.date)
            }
            
            # 添加类型特定字段
            chat_type = self._get_chat_type_string(chat)
            if chat_type == "private":
                if hasattr(chat, 'user_id'):
                    chat_info["user_id"] = chat.user_id
            elif chat_type in ["group", "supergroup"]:
                chat_info["member_count"] = getattr(chat, 'member_count', 0)
            
            self._update_activity(phone_number)
            return chat_info
            
        except Exception as e:
            logger.error(f"Failed to get chat info for {chat_id}: {e}")
            return None
    
    async def search_chats(self, phone_number: str, query: str, limit: int = 20) -> List[Dict]:
        """搜索聊天"""
        client = self._get_client(phone_number)
        if not client:
            return []
        
        try:
            result = await client.search_chats(
                query=query,
                limit=limit
            )
            
            chats = []
            for chat_id in result.chat_ids:
                try:
                    chat_info = await client.get_chat(chat_id)
                    chats.append({
                        "id": chat_info.id,
                        "title": chat_info.title,
                        "type": self._get_chat_type_string(chat_info)
                    })
                except Exception as e:
                    logger.warning(f"Failed to get chat info for {chat_id}: {e}")
            
            self._update_activity(phone_number)
            return chats
            
        except Exception as e:
            logger.error(f"Failed to search chats: {e}", exc_info=True)
            return []
    
    async def mark_chat_as_read(self, phone_number: str, chat_id: int) -> Dict[str, Any]:
        """标记聊天为已读"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.view_messages(
                chat_id=chat_id,
                message_ids=[],  # 空数组表示标记所有消息为已读
                force_read=True
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                chat_id=chat_id,
                action="chat_marked_as_read"
            )
            
        except Exception as e:
            logger.error(f"Failed to mark chat as read: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def toggle_chat_pin(self, phone_number: str, chat_id: int, pin: bool = True) -> Dict[str, Any]:
        """切换聊天置顶状态"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.toggle_chat_is_pinned(
                chat_id=chat_id,
                is_pinned=pin
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                chat_id=chat_id,
                is_pinned=pin,
                action="chat_pin_toggled"
            )
            
        except Exception as e:
            logger.error(f"Failed to toggle chat pin: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    def _get_chat_type_string(self, chat) -> str:
        """获取聊天类型的字符串表示"""
        try:
            chat_type = str(chat.type).lower()
            if "private" in chat_type:
                return "private"
            elif "group" in chat_type:
                if "super" in chat_type:
                    return "supergroup"
                return "group"
            elif "channel" in chat_type:
                return "channel"
            else:
                return chat_type
        except:
            return "unknown"
    
    async def get_chat_messages(self, phone_number: str, chat_id: int, limit: int = 50) -> Dict[str, Any]:
        """获取聊天消息"""
        return await self.get_chat_history(phone_number, chat_id, limit, 0)
    
    async def get_chat_history(self, phone_number: str, chat_id: int, limit: int = 50, from_message_id: int = 0) -> Dict[str, Any]:
        """获取聊天历史（兼容性方法）"""
        from .message_service import message_service
        return await message_service.get_chat_history(
            phone_number=phone_number,
            chat_id=chat_id,
            limit=limit,
            from_message_id=from_message_id
        )


# 全局服务实例
chat_service = ChatService()