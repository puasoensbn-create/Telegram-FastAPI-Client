"""
认证服务
处理Telegram客户端的认证和授权
"""
import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from .client_manager import client_manager

logger = logging.getLogger(__name__)


class AuthenticationService:
    """认证服务类"""
    
    def __init__(self):
        pass
    
    async def start_authentication(self, phone_number: str) -> Dict[str, Any]:
        """开始认证流程"""
        try:
            logger.info(f"Starting authentication for {phone_number}")
            
            # 创建客户端
            client_info = await client_manager.create_client(phone_number)
            
            # 发送验证码
            result = await client_manager.send_code(phone_number)
            
            if result:
                return {
                    "success": True,
                    "phone_number": phone_number,
                    "status": "verification_code_sent",
                    "message": "Verification code sent to your phone",
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "success": False,
                    "phone_number": phone_number,
                    "error": "Failed to send verification code",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Failed to start authentication for {phone_number}: {e}", exc_info=True)
            return {
                "success": False,
                "phone_number": phone_number,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def verify_code(self, phone_number: str, code: str) -> Dict[str, Any]:
        """验证验证码"""
        try:
            logger.info(f"Verifying code for {phone_number}")
            
            # 使用验证码登录
            result = await client_manager.sign_in(phone_number, code)
            
            if result:
                # 检查认证状态
                auth_status = await client_manager.check_authentication(phone_number)
                
                return {
                    "success": True,
                    "phone_number": phone_number,
                    "message": "Successfully authenticated with code",
                    "is_authenticated": True,
                    "status": auth_status.get("status", ""),
                    "timestamp": datetime.now().isoformat(),
                    "user_info": auth_status.get("user_info")
                }
            else:
                return {
                    "success": False,
                    "phone_number": phone_number,
                    "error": "Invalid verification code or code expired",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Failed to verify code for {phone_number}: {e}", exc_info=True)
            return {
                "success": False,
                "phone_number": phone_number,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def verify_password(self, phone_number: str, password: str) -> Dict[str, Any]:
        """验证2FA密码"""
        try:
            logger.info(f"Verifying 2FA password for {phone_number}")
            
            # 使用2FA密码登录
            result = await client_manager.sign_in_with_password(phone_number, password)
            
            if result:
                # 检查认证状态
                auth_status = await client_manager.check_authentication(phone_number)
                
                return {
                    "success": True,
                    "phone_number": phone_number,
                    "message": "Successfully authenticated with 2FA password",
                    "is_authenticated": True,
                    "status": auth_status.get("status", ""),
                    "timestamp": datetime.now().isoformat(),
                    "user_info": auth_status.get("user_info")
                }
            else:
                return {
                    "success": False,
                    "phone_number": phone_number,
                    "error": "Invalid 2FA password",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Failed to verify password for {phone_number}: {e}", exc_info=True)
            return {
                "success": False,
                "phone_number": phone_number,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def check_auth_status(self, phone_number: str) -> Dict[str, Any]:
        """检查认证状态"""
        try:
            auth_status = await client_manager.check_authentication(phone_number)
            
            return {
                "success": True,
                **auth_status,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to check auth status for {phone_number}: {e}")
            return {
                "success": False,
                "phone_number": phone_number,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def logout(self, phone_number: str) -> Dict[str, Any]:
        """登出客户端"""
        try:
            logger.info(f"Logging out {phone_number}")
            
            result = await client_manager.remove_client(phone_number)
            
            if result:
                return {
                    "success": True,
                    "phone_number": phone_number,
                    "message": "Successfully logged out",
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "success": False,
                    "phone_number": phone_number,
                    "error": "Failed to logout",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Failed to logout client for {phone_number}: {e}")
            return {
                "success": False,
                "phone_number": phone_number,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


# 全局服务实例
auth_service = AuthenticationService()