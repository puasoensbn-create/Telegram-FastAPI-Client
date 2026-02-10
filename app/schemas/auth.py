"""
认证相关数据模型
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
from datetime import datetime

from .base import BaseSchema


class PhoneNumberRequest(BaseSchema):
    """电话号码请求"""
    phone_number: str = Field(
        ..., 
        description="电话号码（国际格式，如：+8612345678900）",
        example="+8612345678900",
        min_length=7,
        max_length=20
    )
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        """验证电话号码格式"""
        if not v.startswith('+'):
            raise ValueError('Phone number must start with +')
        
        # 移除空格和特殊字符，只保留数字
        numbers = ''.join(filter(str.isdigit, v[1:]))
        if not numbers:
            raise ValueError('Phone number must contain digits')
        
        return v


class VerifyCodeRequest(BaseSchema):
    """验证码验证请求"""
    phone_number: str = Field(..., description="电话号码")
    code: str = Field(
        ...,
        description="验证码（从Telegram收到的验证码）",
        example="12345",
        min_length=4,
        max_length=10
    )


class VerifyPasswordRequest(BaseSchema):
    """2FA密码验证请求"""
    phone_number: str = Field(..., description="电话号码")
    password: str = Field(
        ...,
        description="2FA密码",
        min_length=1,
        max_length=100
    )


class LoginResponse(BaseSchema):
    """登录响应"""
    phone_number: str = Field(..., description="电话号码")
    authorization_state: str = Field(..., description="授权状态")
    is_authenticated: bool = Field(..., description="是否已认证")
    message: Optional[str] = Field(None, description="状态消息")
    user_info: Optional[Dict[str, Any]] = Field(None, description="用户信息")


class UserInfo(BaseSchema):
    """用户信息"""
    id: int = Field(..., description="用户ID")
    first_name: str = Field(..., description="名字")
    last_name: Optional[str] = Field(None, description="姓氏")
    username: Optional[str] = Field(None, description="用户名")
    phone_number: str = Field(..., description="电话号码")
    is_bot: bool = Field(False, description="是否是机器人")
    is_premium: Optional[bool] = Field(None, description="是否是高级用户")
    language_code: Optional[str] = Field("en", description="语言代码")


class UserInfoResponse(BaseSchema):
    """用户信息响应"""
    user: UserInfo = Field(..., description="用户信息")
    is_authenticated: bool = Field(..., description="是否已认证")
    session_created: datetime = Field(..., description="会话创建时间")


class AuthStatusResponse(BaseSchema):
    """认证状态响应"""
    phone_number: str = Field(..., description="电话号码")
    authorization_state: str = Field(..., description="授权状态")
    is_authenticated: bool = Field(..., description="是否已认证")
    status: str = Field(..., description="客户端状态")
    last_activity: Optional[datetime] = Field(None, description="最后活动时间")
    user_info: Optional[UserInfo] = Field(None, description="用户信息")


class ClientInfo(BaseSchema):
    """客户端信息"""
    phone_number: str = Field(..., description="电话号码")
    status: str = Field(..., description="客户端状态")
    created_at: datetime = Field(..., description="创建时间")
    last_activity: datetime = Field(..., description="最后活动时间")
    is_authenticated: bool = Field(..., description="是否已认证")
    user_info: Optional[UserInfo] = Field(None, description="用户信息")


class ClientListResponse(BaseSchema):
    """客户端列表响应"""
    total_clients: int = Field(..., description="总客户端数")
    clients: list[ClientInfo] = Field(..., description="客户端列表")
    active_clients: list[str] = Field(..., description="活跃客户端列表")


class LogoutRequest(BaseSchema):
    """登出请求"""
    phone_number: str = Field(..., description="电话号码")


class LogoutResponse(BaseSchema):
    """登出响应"""
    phone_number: str = Field(..., description="电话号码")
    message: str = Field(..., description="登出消息")
    timestamp: datetime = Field(default_factory=datetime.now, description="登出时间")