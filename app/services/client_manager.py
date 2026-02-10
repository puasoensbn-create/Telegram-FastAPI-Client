"""
客户端管理器 - 终极伪装与监控版
"""
import asyncio
import enum
import logging
import time
import random
from typing import Dict, Optional, Any, List
from datetime import datetime
from pathlib import Path

from telegram.client import Telegram
from app.core.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)

class ClientStatus(enum.Enum):
    INITIALIZING = "initializing"
    AUTHORIZING = "authorizing"
    WAIT_CODE = "wait_code"
    WAIT_PASSWORD = "wait_password"
    READY = "ready"
    ERROR = "error"
    STOPPED = "stopped"

class ClientInfo:
    def __init__(self, phone_number: str, client: Telegram):
        self.phone_number = phone_number
        self.client = client
        self.status = ClientStatus.INITIALIZING
        self.auth_state = "INITIAL"
        self.user_info = None
        self.created_at = datetime.now()
        self.last_activity = datetime.now()
        self.start_time = time.time()
    
    def update_activity(self):
        self.last_activity = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "phone_number": self.phone_number,
            "status": self.status.value,
            "auth_state": self.auth_state,
            "is_authenticated": self.client.is_authenticated() if self.client else False,
            "up_time": round(time.time() - self.start_time, 2)
        }

class ClientManager:
    def __init__(self):
        self.clients: Dict[str, ClientInfo] = {}
        self._lock = asyncio.Lock()
        self._sessions_dir = Path(settings.TELEGRAM_SESSION_PATH)
        self._sessions_dir.mkdir(parents=True, exist_ok=True)

    async def initialize(self):
        logger.info(" [SYSTEM] Re-Initializing ClientManager...")
        await self._load_saved_sessions()

    async def _load_saved_sessions(self):
        session_files = list(self._sessions_dir.glob("*.session"))
        for f in session_files:
            try:
                phone = f.stem
                await self.create_client(phone)
            except Exception as e:
                logger.error(f" [RECOVERY_ERR] {f}: {e}")

    async def create_client(self, phone_number: str) -> ClientInfo:
        async with self._lock:
            if phone_number in self.clients:
                return self.clients[phone_number]
            
            client_dir = self._sessions_dir / phone_number
            client_dir.mkdir(parents=True, exist_ok=True)
            
            client = Telegram(
                api_id=int(settings.TELEGRAM_API_ID),
                api_hash=settings.TELEGRAM_API_HASH,
                phone=phone_number,
                database_encryption_key='changeme123!',
                files_directory=str(client_dir),
                tdlib_verbosity=0
            )
            
            client_info = ClientInfo(phone_number, client)
            self._setup_handlers(client, client_info)
            self.clients[phone_number] = client_info
            return client_info

    def _setup_handlers(self, client: Telegram, client_info: ClientInfo):
        def update_handler(update: Dict[str, Any]):
            update_type = update.get('@type')
            if update_type == 'updateAuthorizationState':
                state_data = update.get('authorization_state', {})
                state = state_data.get('@type')
                logger.info(f" [AUTH_STATE] {client_info.phone_number} >>> {state} <<<")
                
                if state == 'authorizationStateWaitTdlibParameters':
                    client.call_method('setTdlibParameters', {
                        "api_id": int(settings.TELEGRAM_API_ID),
                        "api_hash": settings.TELEGRAM_API_HASH,
                        "use_test_dc": False,
                        "database_directory": str(self._sessions_dir / client_info.phone_number / "db"),
                        "files_directory": str(self._sessions_dir / client_info.phone_number / "files"),
                        "use_file_database": True,
                        "use_chat_info_database": True,
                        "use_message_database": True,
                        "system_language_code": "zh-hans",
                        "device_model": "SM-G991B",
                        "system_version": "Android 13",
                        "application_version": "10.8.1"
                    })
                elif state == 'authorizationStateWaitEncryptionKey':
                    client.call_method('checkDatabaseEncryptionKey', {"encryption_key": "changeme123!"})
                elif state == 'authorizationStateWaitPhoneNumber':
                    client_info.auth_state = "WAIT_PHONE_NUMBER"
                    client_info.status = ClientStatus.AUTHORIZING
                elif state == 'authorizationStateWaitCode':
                    client_info.auth_state = "WAIT_CODE"
                    client_info.status = ClientStatus.WAIT_CODE
                elif state == 'authorizationStateWaitPassword':
                    client_info.auth_state = "WAIT_PASSWORD"
                    client_info.status = ClientStatus.WAIT_PASSWORD
                elif state == 'authorizationStateReady':
                    logger.info(f" [AUTH_STATE] ✅ READY: {client_info.phone_number}")
                    client_info.auth_state = "READY"
                    client_info.status = ClientStatus.READY
                    client_info.update_activity()
        
        client.add_update_handler('updateAuthorizationState', update_handler)

    async def send_code(self, phone_number: str) -> bool:
        client_info = self.get_client_info(phone_number)
        if not client_info: return False
        
        # 增加随机等待，模拟人类行为
        await asyncio.sleep(random.uniform(1.5, 3.0))
        
        for _ in range(30):
            if client_info.auth_state == "WAIT_PHONE_NUMBER": break
            if client_info.auth_state == "WAIT_CODE": return True
            await asyncio.sleep(0.5)
            
        res = client_info.client.call_method('setAuthenticationPhoneNumber', {
            'phone_number': phone_number,
            'settings': {'@type': 'authenticationCodeSettings'}
        })
        res.wait()
        return not res.error

    async def sign_in(self, phone_number: str, code: str) -> bool:
        client_info = self.get_client_info(phone_number)
        if not client_info: return False
        
        # 核心逻辑：提交验证码前增加“人类思考时间”延迟
        logger.info(f" [HUMAN_SIM] Simulating thinking before submitting code...")
        await asyncio.sleep(random.uniform(4.0, 7.0))
        
        res = client_info.client.call_method('checkAuthenticationCode', {'code': str(code)})
        res.wait()
        return not res.error

    async def sign_in_with_password(self, phone_number: str, password: str) -> bool:
        client_info = self.get_client_info(phone_number)
        if not client_info: return False
        res = client_info.client.call_method('checkAuthenticationPassword', {'password': str(password)})
        res.wait()
        return not res.error

    def get_client_info(self, phone_number: str) -> Optional[ClientInfo]:
        return self.clients.get(phone_number)

    def list_clients(self):
        return [c.to_dict() for c in self.clients.values()]

    async def check_authentication(self, phone_number: str) -> Dict[str, Any]:
        client_info = self.get_client_info(phone_number)
        if not client_info: return {"is_authenticated": False, "status": "not_found"}
        is_auth = getattr(client_info.client, 'authorized', False)
        return {
            "is_authenticated": is_auth,
            "status": client_info.status.value,
            "auth_state": client_info.auth_state
        }

    async def remove_client(self, phone_number: str) -> bool:
        if phone_number in self.clients:
            try: self.clients[phone_number].client.stop()
            except: pass
            del self.clients[phone_number]
            return True
        return False

client_manager = ClientManager()
