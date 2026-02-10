"""
用户设置相关数据模型
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

from .base import BaseSchema


class PrivacyRule(str, Enum):
    """隐私规则枚举"""
    EVERYONE = "everyone"
    CONTACTS = "contacts"
    NOBODY = "nobody"


class PrivacySetting(BaseSchema):
    """隐私设置"""
    setting_type: str = Field(..., description="设置类型")
    rules: List[PrivacyRule] = Field(..., description="隐私规则")
    description: Optional[str] = Field(None, description="设置描述")


class SessionInfo(BaseSchema):
    """会话信息"""
    id: int = Field(..., description="会话ID")
    device: str = Field(..., description="设备型号")
    platform: str = Field(..., description="平台")
    system: str = Field(..., description="系统版本")
    app: str = Field(..., description="应用信息")
    ip: str = Field(..., description="IP地址")
    country: str = Field(..., description="国家")
    region: Optional[str] = Field(None, description="地区")
    last_active: datetime = Field(..., description="最后活动时间")
    is_current: bool = Field(False, description="是否是当前会话")


class UpdateProfileRequest(BaseSchema):
    """更新资料请求"""
    phone_number: str = Field(..., description="电话号码")
    first_name: Optional[str] = Field(None, min_length=1, description="名字")
    last_name: Optional[str] = Field(None, description="姓氏")
    bio: Optional[str] = Field(None, max_length=255, description="个人简介")
    username: Optional[str] = Field(None, description="用户名")
    
    @validator('username')
    def validate_username(cls, v):
        """验证用户名"""
        if v is not None:
            if len(v) < 5:
                raise ValueError('Username must be at least 5 characters')
            if not v.replace('_', '').isalnum():
                raise ValueError('Username can only contain letters, numbers and underscore')
        return v


class UpdateProfilePhotoRequest(BaseSchema):
    """更新头像请求"""
    phone_number: str = Field(..., description="电话号码")
    photo_path: str = Field(..., description="头像图片路径")


class UpdatePrivacySettingRequest(BaseSchema):
    """更新隐私设置请求"""
    phone_number: str = Field(..., description="电话号码")
    setting_type: str = Field(
        ...,
        description="设置类型：last_seen, profile_photo, calls, chat_invite, phone_number"
    )
    rule: PrivacyRule = Field(..., description="隐私规则")


class ChangePasswordRequest(BaseSchema):
    """更改密码请求"""
    phone_number: str = Field(..., description="电话号码")
    old_password: str = Field(..., min_length=6, description="旧密码")
    new_password: str = Field(..., min_length=6, description="新密码")
    new_hint: Optional[str] = Field(None, description="新密码提示")
    
    @validator('new_password')
    def validate_new_password(cls, v):
        """验证新密码强度"""
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters')
        # 可以添加更复杂的密码强度检查
        return v


class TerminateSessionRequest(BaseSchema):
    """终止会话请求"""
    phone_number: str = Field(..., description="电话号码")
    session_id: int = Field(..., description="会话ID")


class ActiveSessionsResponse(BaseSchema):
    """活跃会话响应"""
    total_sessions: int = Field(..., description="总会话数")
    sessions: List[SessionInfo] = Field(..., description="会话列表")
    current_session_id: Optional[int] = Field(None, description="当前会话ID")


class PrivacySettingsResponse(BaseSchema):
    """隐私设置响应"""
    settings: Dict[str, PrivacySetting] = Field(..., description="隐私设置")
    default_rule: PrivacyRule = Field(PrivacyRule.EVERYONE, description="默认规则")


class AccountSecurity(BaseSchema):
    """账户安全信息"""
    has_password: bool = Field(..., description="是否设置了密码")
    has_secure_values: bool = Field(..., description="是否有安全值")
    recovery_email: Optional[str] = Field(None, description="恢复邮箱")
    two_step_verification: bool = Field(False, description="是否启用两步验证")
    login_email_pattern: Optional[str] = Field(None, description="登录邮箱模式")


class NotificationSettings(BaseSchema):
    """通知设置"""
    private_chats: bool = Field(True, description="私聊通知")
    groups: bool = Field(True, description="群组通知")
    channels: bool = Field(True, description="频道通知")
    sound: bool = Field(True, description="声音通知")
    preview: bool = Field(True, description="预览内容")
    in_app_notifications: bool = Field(True, description="应用内通知")


class UpdateNotificationSettingsRequest(BaseSchema):
    """更新通知设置请求"""
    phone_number: str = Field(..., description="电话号码")
    settings: NotificationSettings = Field(..., description="通知设置")


class LanguagePreference(BaseSchema):
    """语言偏好"""
    interface_language: str = Field("en", description="界面语言")
    spell_checker: bool = Field(True, description="拼写检查")
    auto_translate: bool = Field(False, description="自动翻译")


class UpdateLanguageRequest(BaseSchema):
    """更新语言设置请求"""
    phone_number: str = Field(..., description="电话号码")
    language: LanguagePreference = Field(..., description="语言设置")