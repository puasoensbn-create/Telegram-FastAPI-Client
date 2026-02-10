"""
设置服务
处理用户设置相关的操作
"""
import logging
from typing import Dict, Any, List
from pathlib import Path

from .base_service import BaseService
from .client_manager import client_manager

logger = logging.getLogger(__name__)


class SettingsService(BaseService):
    """设置服务类"""
    
    def __init__(self):
        super().__init__(client_manager)
    
    async def update_profile(self, phone_number: str, **kwargs) -> Dict[str, Any]:
        """更新用户资料"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found or not authenticated")
        
        try:
            # 过滤有效参数
            valid_params = {}
            if 'first_name' in kwargs and kwargs['first_name']:
                valid_params['first_name'] = kwargs['first_name']
            if 'last_name' in kwargs and kwargs['last_name']:
                valid_params['last_name'] = kwargs['last_name']
            if 'bio' in kwargs:
                valid_params['bio'] = kwargs['bio']
            
            if not valid_params:
                return self._create_error_response(phone_number, "No valid parameters to update")
            
            await client.update_profile(**valid_params)
            
            # 清除缓存的用户信息
            client_info = self._get_client_info(phone_number)
            if client_info:
                client_info.user_info = None
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                updated_fields=list(valid_params.keys()),
                action="profile_updated"
            )
            
        except Exception as e:
            logger.error(f"Failed to update profile: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def update_profile_photo(self, phone_number: str, photo_path: str) -> Dict[str, Any]:
        """更新个人资料照片"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            photo_file = Path(photo_path)
            if not photo_file.exists():
                return self._create_error_response(phone_number, f"Photo file not found: {photo_path}")
            
            await client.set_profile_photo(photo=str(photo_file.absolute()))
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                photo_path=photo_path,
                action="profile_photo_updated"
            )
            
        except Exception as e:
            logger.error(f"Failed to update profile photo: {e}", exc_info=True)
            return self._create_error_response(phone_number, str(e))
    
    async def get_privacy_settings(self, phone_number: str) -> Dict[str, Any]:
        """获取隐私设置"""
        client = self._get_client(phone_number)
        if not client:
            return {
                "success": False,
                "error": "Client not found",
                "settings": {}
            }
        
        try:
            settings = {}
            setting_types = [
                "last_seen",
                "profile_photo", 
                "calls",
                "chat_invite",
                "phone_number"
            ]
            
            for setting_type in setting_types:
                try:
                    result = await client.get_user_privacy_setting_rules(setting_type)
                    settings[setting_type] = {
                        "rules": self._extract_privacy_rules(result)
                    }
                except Exception as e:
                    logger.warning(f"Could not get privacy setting {setting_type}: {e}")
                    settings[setting_type] = {
                        "error": str(e),
                        "rules": []
                    }
            
            self._update_activity(phone_number)
            
            return {
                "success": True,
                "phone_number": phone_number,
                "settings": settings
            }
            
        except Exception as e:
            logger.error(f"Failed to get privacy settings: {e}")
            return {
                "success": False,
                "error": str(e),
                "settings": {}
            }
    
    async def update_privacy_setting(self, phone_number: str, setting_type: str, rule: str) -> Dict[str, Any]:
        """更新隐私设置"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            # 简化隐私设置更新
            await client.set_user_privacy_setting_rules(
                setting=setting_type,
                rules=[{"@type": self._get_rule_type(rule)}]
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                setting_type=setting_type,
                rule=rule,
                action="privacy_setting_updated"
            )
            
        except Exception as e:
            logger.error(f"Failed to update privacy setting: {e}")
            return self._create_error_response(phone_number, str(e))
    
    def _get_rule_type(self, rule: str) -> str:
        """获取规则类型字符串"""
        rule_map = {
            "everyone": "userPrivacySettingRuleAllowAll",
            "contacts": "userPrivacySettingRuleAllowContacts", 
            "nobody": "userPrivacySettingRuleAllowNone"
        }
        return rule_map.get(rule, "userPrivacySettingRuleAllowAll")
    
    def _extract_privacy_rules(self, result) -> List[str]:
        """提取隐私规则为字符串列表"""
        rules = []
        try:
            if hasattr(result, 'rules'):
                for rule in result.rules:
                    rules.append(str(rule))
            return rules
        except:
            return []
    
    async def get_active_sessions(self, phone_number: str) -> Dict[str, Any]:
        """获取活跃会话"""
        client = self._get_client(phone_number)
        if not client:
            return {
                "success": False,
                "error": "Client not found",
                "sessions": []
            }
        
        try:
            result = await client.get_active_sessions()
            
            sessions = []
            for session in result.sessions:
                session_info = {
                    "id": session.id,
                    "device": session.device_model,
                    "platform": session.platform,
                    "system": session.system_version,
                    "app": f"{session.application_name} {session.application_version}",
                    "ip": session.ip,
                    "country": session.country
                }
                
                # 安全地处理日期字段
                if hasattr(session, 'last_active_date'):
                    if hasattr(session.last_active_date, 'isoformat'):
                        session_info["last_active"] = session.last_active_date.isoformat()
                    else:
                        session_info["last_active"] = str(session.last_active_date)
                
                if hasattr(session, 'is_current'):
                    session_info["is_current"] = session.is_current
                
                sessions.append(session_info)
            
            self._update_activity(phone_number)
            
            return {
                "success": True,
                "phone_number": phone_number,
                "total_sessions": len(sessions),
                "sessions": sessions
            }
            
        except Exception as e:
            logger.error(f"Failed to get active sessions: {e}")
            return {
                "success": False,
                "error": str(e),
                "sessions": []
            }
    
    async def terminate_session(self, phone_number: str, session_id: int) -> Dict[str, Any]:
        """终止会话"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            await client.terminate_session(session_id)
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                session_id=session_id,
                action="session_terminated"
            )
            
        except Exception as e:
            logger.error(f"Failed to terminate session: {e}")
            return self._create_error_response(phone_number, str(e))
    
    async def change_password(self, phone_number: str, old_password: str, new_password: str) -> Dict[str, Any]:
        """更改2FA密码"""
        client = self._get_client(phone_number)
        if not client:
            return self._create_error_response(phone_number, "Client not found")
        
        try:
            # 检查方法是否存在
            if not hasattr(client, 'change_password'):
                return self._create_error_response(
                    phone_number, 
                    "Password change not supported by this client version"
                )
            
            await client.change_password(
                old_password=old_password,
                new_password=new_password
            )
            
            self._update_activity(phone_number)
            
            return self._create_success_response(
                phone_number,
                action="password_changed"
            )
            
        except Exception as e:
            logger.error(f"Failed to change password: {e}")
            return self._create_error_response(phone_number, str(e))


# 全局服务实例
settings_service = SettingsService()