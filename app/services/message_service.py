"""
消息服务 - 标准响应版
"""
import logging
from typing import Dict, List, Any, Union
from .base_service import BaseService
from .client_manager import client_manager

logger = logging.getLogger(__name__)

class MessageService(BaseService):
    def __init__(self):
        super().__init__(client_manager)
    
    async def send_text_message(self, phone_number: str, chat_id: Union[int, str], text: str) -> Dict[str, Any]:
        client_info = self._get_client_info(phone_number)
        if not client_info: return self._error("Client not authenticated")
        
        try:
            result = client_info.client.call_method('sendMessage', {
                'chat_id': int(chat_id),
                'input_message_content': {
                    '@type': 'inputMessageText',
                    'text': {'@type': 'formattedText', 'text': text}
                }
            })
            result.wait()
            if result.error: return self._error(result.error_info)
            
            self._update_activity(phone_number)
            return self._success({
                "message_id": result.update.get('id'),
                "chat_id": int(chat_id),
                "text": text
            })
        except Exception as e:
            return self._error(str(e))

    async def get_chat_history(self, phone_number: str, chat_id: int, limit: int = 50) -> Dict[str, Any]:
        client_info = self._get_client_info(phone_number)
        if not client_info: return self._error("Client not authenticated")
            
        try:
            result = client_info.client.call_method('getChatHistory', {
                'chat_id': int(chat_id),
                'limit': int(limit),
                'from_message_id': 0,
                'offset': 0,
                'only_local': False
            })
            result.wait()
            if result.error: return self._error(result.error_info)
            
            messages = []
            for msg in result.update.get('messages', []):
                messages.append({
                    "id": msg.get('id'),
                    "is_outgoing": msg.get('is_outgoing'),
                    "date": msg.get('date'),
                    "text": msg.get('content', {}).get('text', {}).get('text', '')
                })
            return self._success({"total": len(messages), "messages": messages})
        except Exception as e:
            return self._error(str(e))

message_service = MessageService()
