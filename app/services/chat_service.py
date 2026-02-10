"""
聊天服务 - 标准响应版
"""
import logging
from typing import Dict, List, Any, Optional
from .base_service import BaseService
from .client_manager import client_manager

logger = logging.getLogger(__name__)

class ChatService(BaseService):
    def __init__(self):
        super().__init__(client_manager)
    
    async def get_chats(self, phone_number: str, limit: int = 20) -> Dict[str, Any]:
        client_info = self._get_client_info(phone_number)
        if not client_info: return self._error("Client not authenticated")
        
        try:
            result = client_info.client.call_method('getChats', {
                'chat_list': {'@type': 'chatListMain'},
                'limit': int(limit)
            })
            result.wait()
            if result.error: return self._error(result.error_info)
            
            chats = []
            for c_id in result.update.get('chat_ids', []):
                chat_res = client_info.client.call_method('getChat', {'chat_id': c_id})
                chat_res.wait()
                if not chat_res.error:
                    c = chat_res.update
                    chats.append({
                        "id": c.get('id'),
                        "title": c.get('title'),
                        "type": c.get('type', {}).get('@type'),
                        "unread": c.get('unread_count')
                    })
            return self._success({"total": len(chats), "chats": chats})
        except Exception as e:
            return self._error(str(e))

    async def get_chat_info(self, phone_number: str, chat_id: int) -> Dict[str, Any]:
        client_info = self._get_client_info(phone_number)
        if not client_info: return self._error("Client not authenticated")
        
        try:
            result = client_info.client.call_method('getChat', {'chat_id': int(chat_id)})
            result.wait()
            if result.error: return self._error(result.error_info)
            
            c = result.update
            return self._success({
                "id": c.get('id'),
                "title": c.get('title'),
                "type": c.get('type', {}).get('@type')
            })
        except Exception as e:
            return self._error(str(e))

chat_service = ChatService()
