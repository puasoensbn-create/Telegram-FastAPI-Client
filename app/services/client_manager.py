"""
客户端管理器
管理多个Telegram客户端实例
"""
import asyncio
import enum
import json
import logging
from typing import Dict, Optional, Any, List
from datetime import datetime
from pathlib import Path

from telegram.client import Telegram
from app.core.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


class ClientStatus(enum.Enum):
    """客户端状态枚举"""
    INITIALIZING = "initializing"
    AUTHORIZING = "authorizing"
    WAIT_CODE = "wait_code"
    WAIT_PASSWORD = "wait_password"
    READY = "ready"
    ERROR = "error"
    STOPPED = "stopped"


class ClientInfo:
    """客户端信息容器"""
    
    def __init__(self, phone_number: str, client: Telegram):
        self.phone_number = phone_number
        self.client = client
        self.status = ClientStatus.INITIALIZING
        self.auth_state = "INITIAL"
        self.user_info = None
        self.created_at = datetime.now()
        self.last_activity = datetime.now()
        self.extra_data = {}
        self.message_handlers = []
        self.update_handlers = []
    
    def update_activity(self):
        """更新活动时间"""
        self.last_activity = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "phone_number": self.phone_number,
            "status": self.status.value,
            "auth_state": self.auth_state,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "user_info": self.user_info,
            "extra_data": self.extra_data,
            "is_authenticated": self.client.is_authenticated() if self.client else False,
            "is_running": getattr(self.client, '_is_running', False) if self.client else False
        }


class ClientManager:
    """管理多个Telegram客户端实例"""
    
    def __init__(self):
        self.clients: Dict[str, ClientInfo] = {}
        self._lock = asyncio.Lock()
        self._callbacks: Dict[str, List[callable]] = {
            'new_message': [],
            'auth_state_changed': [],
            'client_created': [],
            'client_removed': []
        }
        self._sessions_dir = Path(settings.TELEGRAM_SESSION_PATH)
        self._sessions_dir.mkdir(parents=True, exist_ok=True)
    
    async def initialize(self):
        """初始化客户端管理器"""
        logger.info("Initializing client manager...")
        # 加载已保存的会话
        await self._load_saved_sessions()
        logger.info(f"Client manager initialized with {len(self.clients)} clients")
    
    async def shutdown_all(self):
        """关闭所有客户端"""
        logger.info(f"Shutting down all clients...")
        shutdown_tasks = []
        
        for phone_number, client_info in list(self.clients.items()):
            shutdown_tasks.append(self.remove_client(phone_number))
        
        if shutdown_tasks:
            results = await asyncio.gather(*shutdown_tasks, return_exceptions=True)
            for phone_number, result in zip(list(self.clients.keys()), results):
                if isinstance(result, Exception):
                    logger.error(f"Error shutting down client {phone_number}: {result}")
        
        logger.info("All clients shut down")
    
    async def _load_saved_sessions(self):
        """加载已保存的会话"""
        try:
            # 检查会话目录
            session_files = list(self._sessions_dir.glob("*.session"))
            if not session_files:
                logger.info("No saved sessions found")
                return
            
            logger.info(f"Found {len(session_files)} session files")
            
            for session_file in session_files:
                try:
                    # 从文件名提取手机号（例如：+123456789.session）
                    phone_number = session_file.stem
                    
                    # 检查是否已加载
                    if phone_number in self.clients:
                        continue
                    
                    logger.info(f"Loading session for {phone_number}")
                    
                    # 创建客户端
                    client = Telegram(
                        api_id=settings.TELEGRAM_API_ID,
                        api_hash=settings.TELEGRAM_API_HASH,
                        phone=phone_number,
                        database_encryption_key='changeme123!',
                        files_directory=str(self._sessions_dir),
                        tdlib_verbosity=0,
                        library_path=None,
                    )
                    
                    # 在python-telegram中，不需要显式调用start()，调用start()会自动开始
                    # 我们只需要创建Telegram实例即可
                    
                    # 创建客户端信息
                    client_info = ClientInfo(phone_number, client)
                    
                    # 检查认证状态
                    if client.is_authenticated():
                        client_info.status = ClientStatus.READY
                        client_info.auth_state = "READY"
                        
                        # 尝试获取用户信息
                        try:
                            user_info = await self._get_user_info(client)
                            client_info.user_info = user_info
                        except Exception as e:
                            logger.warning(f"Failed to get user info for {phone_number}: {e}")
                    else:
                        client_info.status = ClientStatus.INITIALIZING
                        client_info.auth_state = "NOT_AUTHENTICATED"
                    
                    self.clients[phone_number] = client_info
                    
                    # 设置消息处理器
                    self._setup_client_handlers(client, client_info)
                    
                    logger.info(f"Loaded session for {phone_number} (authenticated: {client.is_authenticated()})")
                    
                except Exception as e:
                    logger.error(f"Failed to load session {session_file}: {e}")
                    
        except Exception as e:
            logger.error(f"Error loading saved sessions: {e}")
    
    async def create_client(self, phone_number: str) -> ClientInfo:
        """创建新的Telegram客户端"""
        async with self._lock:
            # 检查是否已存在
            if phone_number in self.clients:
                logger.info(f"Returning existing client for {phone_number}")
                client_info = self.clients[phone_number]
                
                # 确保客户端在运行
                if not hasattr(client_info.client, '_is_running') or not client_info.client._is_running:
                    # 重新启动客户端
                    client_info.client = await self._create_telegram_client(phone_number)
                    self._setup_client_handlers(client_info.client, client_info)
                
                return client_info
            
            logger.info(f"Creating new client for {phone_number}")
            
            try:
                # 创建Telegram客户端实例
                client = await self._create_telegram_client(phone_number)
                
                # 创建客户端信息
                client_info = ClientInfo(phone_number, client)
                client_info.status = ClientStatus.INITIALIZING
                client_info.auth_state = "INITIAL"
                
                # 设置消息处理器
                self._setup_client_handlers(client, client_info)
                
                self.clients[phone_number] = client_info
                
                # 触发回调
                for callback in self._callbacks['client_created']:
                    try:
                        await callback(client_info)
                    except Exception as e:
                        logger.error(f"Client created callback failed: {e}")
                
                logger.info(f"Successfully created client for {phone_number}")
                return client_info
                
            except Exception as e:
                logger.error(f"Failed to create client for {phone_number}: {e}", exc_info=True)
                raise
    
    async def _create_telegram_client(self, phone_number: str) -> Telegram:
        """创建Telegram客户端实例"""
        try:
            client = Telegram(
                api_id=settings.TELEGRAM_API_ID,
                api_hash=settings.TELEGRAM_API_HASH,
                phone=phone_number,
                database_encryption_key='changeme123!',
                files_directory=str(self._sessions_dir),
                tdlib_verbosity=0,
                library_path=None,
            )
            
            # 在python-telegram中，start()方法会启动客户端
            # 但是在当前上下文中，我们不应该在这里调用它
            # 客户端会在需要时自动启动
            
            return client
            
        except Exception as e:
            logger.error(f"Error creating Telegram client for {phone_number}: {e}")
            raise
    
    def _setup_client_handlers(self, client: Telegram, client_info: ClientInfo):
        """设置客户端处理器"""
        # 添加消息处理器
        def message_handler(message: Dict[str, Any]):
            try:
                message_type = message.get('@type', '')
                
                # 记录消息
                if message_type == 'updateNewMessage':
                    logger.debug(f"New message for {client_info.phone_number}")
                    
                    # 触发新消息回调
                    for callback in self._callbacks['new_message']:
                        try:
                            callback(client_info.phone_number, message)
                        except Exception as e:
                            logger.error(f"New message callback failed: {e}")
                
                # 触发通用回调
                client_info.update_activity()
                
            except Exception as e:
                logger.error(f"Message handler error: {e}")
        
        # 添加更新处理器
        def update_handler(update: Dict[str, Any]):
            try:
                update_type = update.get('@type', '')
                
                # 处理认证状态更新
                if update_type == 'updateAuthorizationState':
                    auth_state = update.get('authorization_state', {}).get('@type', '')
                    logger.info(f"Auth state changed for {client_info.phone_number}: {auth_state}")
                    
                    # 更新客户端信息
                    if auth_state == 'authorizationStateWaitPhoneNumber':
                        client_info.auth_state = "WAIT_PHONE_NUMBER"
                        client_info.status = ClientStatus.AUTHORIZING
                    elif auth_state == 'authorizationStateWaitCode':
                        client_info.auth_state = "WAIT_CODE"
                        client_info.status = ClientStatus.WAIT_CODE
                    elif auth_state == 'authorizationStateWaitPassword':
                        client_info.auth_state = "WAIT_PASSWORD"
                        client_info.status = ClientStatus.WAIT_PASSWORD
                    elif auth_state == 'authorizationStateReady':
                        client_info.auth_state = "READY"
                        client_info.status = ClientStatus.READY
                        client_info.update_activity()
                        
                        # 获取用户信息
                        asyncio.create_task(self._update_user_info(client_info))
                    
                    # 触发认证状态回调
                    for callback in self._callbacks['auth_state_changed']:
                        try:
                            callback(client_info.phone_number, auth_state)
                        except Exception as e:
                            logger.error(f"Auth state callback failed: {e}")
                
            except Exception as e:
                logger.error(f"Update handler error: {e}")
        
        # 注册处理器
        client.add_message_handler(message_handler)
        client.add_update_handler('updateAuthorizationState', update_handler)
        
        # 保存处理器引用
        client_info.message_handlers.append(message_handler)
        client_info.update_handlers.append(update_handler)
    
    async def _update_user_info(self, client_info: ClientInfo):
        """更新用户信息"""
        try:
            user_info = await self._get_user_info(client_info.client)
            client_info.user_info = user_info
            logger.info(f"Updated user info for {client_info.phone_number}")
        except Exception as e:
            logger.error(f"Failed to update user info for {client_info.phone_number}: {e}")
    
    async def _get_user_info(self, client: Telegram) -> Optional[Dict[str, Any]]:
        """获取用户信息"""
        try:
            if not client.is_authenticated():
                return None
            
            # 等待客户端准备好
            if not client._is_running:
                logger.warning("Client is not running, cannot get user info")
                return None
            
            # 在python-telegram中，可以通过get_me()方法获取用户信息
            # 但需要确保客户端已经登录
            user_info = {}
            
            # 尝试从客户端属性获取基本信息
            if hasattr(client, 'phone'):
                user_info['phone_number'] = client.phone
            
            # 如果可能，获取更多详细信息
            try:
                # 尝试调用get_me方法
                if hasattr(client, 'get_me'):
                    me = await asyncio.to_thread(client.get_me)
                    if me:
                        # get_me返回的格式可能不同，根据实际情况调整
                        user_info.update({
                            'id': me.get('id', 0),
                            'first_name': me.get('first_name', ''),
                            'last_name': me.get('last_name', ''),
                            'username': me.get('username', ''),
                            'is_bot': me.get('is_bot', False)
                        })
            except Exception as e:
                logger.warning(f"get_me failed: {e}")
            
            # 确保有基本字段
            user_info.setdefault('is_authenticated', client.is_authenticated())
            user_info.setdefault('phone_number', getattr(client, 'phone', ''))
            
            return user_info
            
        except Exception as e:
            logger.error(f"Error getting user info: {e}")
            return None
    
    def get_client_info(self, phone_number: str) -> Optional[ClientInfo]:
        """获取客户端信息"""
        return self.clients.get(phone_number)
    
    def get_client(self, phone_number: str) -> Optional[Telegram]:
        """获取客户端实例"""
        client_info = self.get_client_info(phone_number)
        return client_info.client if client_info else None
    
    async def remove_client(self, phone_number: str) -> bool:
        """移除客户端"""
        if phone_number not in self.clients:
            logger.warning(f"Client {phone_number} not found for removal")
            return False
        
        try:
            client_info = self.clients[phone_number]
            logger.info(f"Removing client for {phone_number}")
            
            # 停止客户端
            if client_info.client and hasattr(client_info.client, 'stop'):
                try:
                    await asyncio.to_thread(client_info.client.stop)
                except Exception as e:
                    logger.error(f"Error stopping client {phone_number}: {e}")
            
            # 从字典中移除
            del self.clients[phone_number]
            
            # 触发回调
            for callback in self._callbacks['client_removed']:
                try:
                    await callback(phone_number)
                except Exception as e:
                    logger.error(f"Client removed callback failed: {e}")
            
            logger.info(f"Successfully removed client for {phone_number}")
            return True
            
        except Exception as e:
            logger.error(f"Error removing client {phone_number}: {e}", exc_info=True)
            return False
    
    def list_clients(self) -> List[Dict[str, Any]]:
        """列出所有客户端"""
        return [
            client_info.to_dict()
            for client_info in self.clients.values()
        ]
    
    def get_client_count(self) -> int:
        """获取客户端数量"""
        return len(self.clients)
    
    async def send_code(self, phone_number: str) -> bool:
        """发送验证码"""
        try:
            client_info = self.get_client_info(phone_number)
            if not client_info:
                logger.error(f"Client {phone_number} not found for sending code")
                return False
            
            client = client_info.client
            
            # 等待客户端准备好发送验证码
            # 我们需要等待状态变为 authorizationStateWaitPhoneNumber
            logger.info(f"Waiting for client {phone_number} to be ready to send code...")
            max_retries = 20
            print(client_info.auth_state)
            for i in range(max_retries):
                if client_info.auth_state == "WAIT_PHONE_NUMBER":
                    break
                
                # 如果已经是其他状态，可能不需要发送验证码
                if client_info.auth_state in ["WAIT_CODE", "READY", "WAIT_PASSWORD"]:
                    logger.info(f"Client {phone_number} is already in state {client_info.auth_state}, skipping send_code")
                    return True
                
                await asyncio.sleep(0.5)
            else:
                logger.warning(f"Timeout waiting for client {phone_number} to be ready. Current state: {client_info.auth_state}")
                # 尝试继续，但可能会失败
            
            # 在python-telegram中，send_code方法接受phone参数
            logger.info(f"Calling send_code for {phone_number}")
            result = await asyncio.to_thread(client.send_code, phone_number)
            
            # 检查结果是否为错误
            if isinstance(result, dict) and result.get('@type') == 'error':
                logger.error(f"Failed to send code to {phone_number}: {result}")
                return False
            
            if result:
                # 某些版本的库可能返回对象而不是简单的True
                # 如果是AsyncResult或类似对象，通常意味着发送了请求
                
                # 我们还需要确认状态是否改变
                # 但这里先假设请求成功发送
                
                # 不要在收到回调前强制设置状态，让回调处理状态更新
                # client_info.status = ClientStatus.WAIT_CODE
                # client_info.auth_state = "WAIT_CODE" 
                client_info.update_activity()
                logger.info(f"Code sent to {phone_number}, result: {result}")
                return True
            else:
                logger.error(f"Failed to send code to {phone_number} (result is false/empty)")
                return False
                
        except Exception as e:
            logger.error(f"Error sending code to {phone_number}: {e}", exc_info=True)
            return False
    
    async def sign_in(self, phone_number: str, code: str) -> bool:
        """使用验证码登录"""
        try:
            client_info = self.get_client_info(phone_number)
            if not client_info:
                logger.error(f"Client {phone_number} not found for sign in")
                return False
            
            client = client_info.client
            
            # 使用验证码登录
            result = await asyncio.to_thread(client.sign_in, code)
            
            # 检查结果是否为错误
            if isinstance(result, dict) and result.get('@type') == 'error':
                logger.error(f"Failed to sign in {phone_number}: {result}")
                return False
            
            if result:
                logger.info(f"Sign in request sent for {phone_number}, result: {result}")
                # 让回调处理状态更新
                client_info.update_activity()
                return True
            else:
                logger.warning(f"Sign in with code failed for {phone_number}")
                return False
                
        except Exception as e:
            logger.error(f"Error signing in {phone_number} with code: {e}", exc_info=True)
            return False
    
    async def sign_in_with_password(self, phone_number: str, password: str) -> bool:
        """使用2FA密码登录"""
        try:
            client_info = self.get_client_info(phone_number)
            if not client_info:
                logger.error(f"Client {phone_number} not found for password sign in")
                return False
            
            client = client_info.client
            
            # 使用密码登录
            result = await asyncio.to_thread(client.sign_in_with_password, password)
            
            # 检查结果是否为错误
            if isinstance(result, dict) and result.get('@type') == 'error':
                logger.error(f"Failed to sign in {phone_number} with password: {result}")
                return False
            
            if result:
                logger.info(f"Sign in with password request sent for {phone_number}, result: {result}")
                # 让回调处理状态更新
                client_info.update_activity()
                return True
            else:
                logger.warning(f"Sign in with password failed for {phone_number}")
                return False
                
        except Exception as e:
            logger.error(f"Error signing in {phone_number} with password: {e}", exc_info=True)
            return False
    
    def register_callback(self, event_type: str, callback: callable):
        """注册事件回调"""
        if event_type not in self._callbacks:
            self._callbacks[event_type] = []
        
        if callback not in self._callbacks[event_type]:
            self._callbacks[event_type].append(callback)
            logger.info(f"Registered callback for event: {event_type}")
    
    def unregister_callback(self, event_type: str, callback: callable):
        """取消注册事件回调"""
        if event_type in self._callbacks and callback in self._callbacks[event_type]:
            self._callbacks[event_type].remove(callback)
            logger.info(f"Unregistered callback for event: {event_type}")
    
    def get_client_stats(self) -> Dict[str, Any]:
        """获取客户端统计信息"""
        stats = {
            "total_clients": len(self.clients),
            "authenticated": 0,
            "authorizing": 0,
            "ready": 0,
            "error": 0,
            "by_status": {}
        }
        
        for client_info in self.clients.values():
            status = client_info.status.value
            if status not in stats["by_status"]:
                stats["by_status"][status] = 0
            stats["by_status"][status] += 1
            
            if client_info.client and client_info.client.is_authenticated():
                stats["authenticated"] += 1
            
            if client_info.status == ClientStatus.READY:
                stats["ready"] += 1
            elif client_info.status in [ClientStatus.AUTHORIZING, ClientStatus.WAIT_CODE, ClientStatus.WAIT_PASSWORD]:
                stats["authorizing"] += 1
            elif client_info.status == ClientStatus.ERROR:
                stats["error"] += 1
        
        return stats
    
    async def check_authentication(self, phone_number: str) -> Dict[str, Any]:
        """检查认证状态"""
        try:
            client_info = self.get_client_info(phone_number)
            if not client_info:
                return {
                    "phone_number": phone_number,
                    "is_authenticated": False,
                    "status": "not_found",
                    "message": "Client not found"
                }
            
            client = client_info.client
            
            return {
                "phone_number": phone_number,
                "is_authenticated": client.is_authenticated(),
                "is_running": getattr(client, '_is_running', False),
                "status": client_info.status.value,
                "auth_state": client_info.auth_state,
                "user_info": client_info.user_info,
                "last_activity": client_info.last_activity.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error checking authentication for {phone_number}: {e}")
            return {
                "phone_number": phone_number,
                "is_authenticated": False,
                "status": "error",
                "error": str(e)
            }


# 全局客户端管理器实例
client_manager = ClientManager()