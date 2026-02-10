"""
消息服务
处理消息的发送、接收和管理
"""
import logging
from typing import Dict, List, Any, Union
from pathlib import Path

from .base_service import BaseService
from .client_manager import client_manager

logger = logging.getLogger(__name__)


class MessageService(BaseService):
    """消息服务类"""
    
    def __init__(self):
        super().__init__(client_manager)
    
    async def send_text_message(self, phone_number: str, chat_id: Union[int, str], text: str) -> Dict[str, Any]:
        """发送文本消息"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found or not authenticated")
        
        try:
            # 确保chat_id是整数
            if isinstance(chat_id, str):
                try:
                    chat_id = int(chat_id)
                except ValueError:
                    return self._create_error_response(phone_number, f"Invalid chat_id: {chat_id}")
            
            result = await client.send_message(
                chat_id=chat_id,
                text=text
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                message_id=result.id,
                chat_id=chat_id,
                text=text,
                action="message_sent"
            )
            
        except Exception as e:
            logger.error(f"Failed to send message: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def send_photo(self, phone_number: str, chat_id: int, photo_path: str, caption: str = None) -> Dict[str, Any]:
        """发送照片"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found or not authenticated")
        
        try:
            # 检查文件是否存在
            photo_file = Path(photo_path)
            if not photo_file.exists():
                return self._create_error_response(phone_number, f"Photo file not found: {photo_path}")
            
            result = await client.send_photo(
                chat_id=chat_id,
                photo=str(photo_file.absolute()),
                caption=caption
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                message_id=result.id,
                chat_id=chat_id,
                photo_path=photo_path,
                caption=caption,
                action="photo_sent"
            )
            
        except Exception as e:
            logger.error(f"Failed to send photo: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def get_chat_history(self, phone_number: str, chat_id: int, 
                              limit: int = 50, from_message_id: int = 0) -> Dict[str, Any]:
        """获取聊天历史"""
        client = self._get_client(phone_number)
        if not client:
            return {
                "success": False,
                "error": "Client not found",
                "messages": []
            }
        
        try:
            result = await client.get_chat_history(
                chat_id=chat_id,
                limit=limit,
                from_message_id=from_message_id
            )
            
            messages = []
            for msg in result.messages:
                message_data = {
                    "id": msg.id,
                    "chat_id": msg.chat_id,
                    "date": msg.date.isoformat() if hasattr(msg.date, 'isoformat') else str(msg.date),
                    "sender_id": getattr(msg.sender_id, 'user_id', None) if hasattr(msg, 'sender_id') else None,
                    "is_outgoing": msg.is_outgoing
                }
                
                # 解析消息内容
                content_type = "unknown"
                
                if hasattr(msg.content, 'text'):
                    content_type = "text"
                    message_data["text"] = msg.content.text.text
                elif hasattr(msg.content, 'photo'):
                    content_type = "photo"
                    message_data["caption"] = msg.content.caption.text if msg.content.caption else None
                elif hasattr(msg.content, 'document'):
                    content_type = "document"
                    message_data["file_name"] = msg.content.document.file_name
                elif hasattr(msg.content, 'audio'):
                    content_type = "audio"
                    message_data["duration"] = msg.content.audio.duration
                elif hasattr(msg.content, 'video'):
                    content_type = "video"
                    message_data["duration"] = msg.content.video.duration
                
                message_data["content_type"] = content_type
                messages.append(message_data)
            
            self._update_activity(phone_number)
            
            return {
                "success": True,
                "phone_number": phone_number,
                "chat_id": chat_id,
                "total_messages": len(messages),
                "messages": messages
            }
            
        except Exception as e:
            logger.error(f"Failed to get chat history: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "messages": []
            }
    
    async def delete_messages(self, phone_number: str, chat_id: int, message_ids: List[int]) -> Dict[str, Any]:
        """删除消息"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.delete_messages(
                chat_id=chat_id,
                message_ids=message_ids
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                chat_id=chat_id,
                deleted_messages=len(message_ids),
                message_ids=message_ids,
                action="messages_deleted"
            )
            
        except Exception as e:
            logger.error(f"Failed to delete messages: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def forward_messages(self, phone_number: str, from_chat_id: int, 
                              to_chat_id: int, message_ids: List[int]) -> Dict[str, Any]:
        """转发消息"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.forward_messages(
                chat_id=to_chat_id,
                from_chat_id=from_chat_id,
                message_ids=message_ids
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                from_chat_id=from_chat_id,
                to_chat_id=to_chat_id,
                forwarded_messages=len(message_ids),
                action="messages_forwarded"
            )
            
        except Exception as e:
            logger.error(f"Failed to forward messages: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))


# 全局服务实例
message_service = MessageService()