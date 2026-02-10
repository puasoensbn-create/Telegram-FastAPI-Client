"""
聊天相关数据模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

from .base import BaseSchema


class ChatType(str, Enum):
    """聊天类型枚举"""
    PRIVATE = "private"
    GROUP = "group"
    SUPERGROUP = "supergroup"
    CHANNEL = "channel"
    UNKNOWN = "unknown"


class LastMessage(BaseSchema):
    """最后一条消息"""
    id: int = Field(..., description="消息ID")
    text: Optional[str] = Field(None, description="消息文本")
    date: datetime = Field(..., description="发送时间")
    sender_id: Optional[int] = Field(None, description="发送者ID")
    content_type: str = Field("text", description="内容类型")


class ChatInfo(BaseSchema):
    """聊天信息"""
    id: int = Field(..., description="聊天ID")
    title: Optional[str] = Field(None, description="聊天标题")
    type: ChatType = Field(..., description="聊天类型")
    username: Optional[str] = Field(None, description="用户名（私聊/频道）")
    description: Optional[str] = Field(None, description="描述")
    photo_url: Optional[str] = Field(None, description="头像URL")
    member_count: Optional[int] = Field(None, description="成员数量")
    unread_count: int = Field(0, description="未读消息数量")
    is_pinned: bool = Field(False, description="是否置顶")
    is_verified: bool = Field(False, description="是否验证")
    is_scam: bool = Field(False, description="是否是诈骗")
    last_message: Optional[LastMessage] = Field(None, description="最后一条消息")
    date: Optional[datetime] = Field(None, description="创建/加入时间")


class ChatListResponse(BaseSchema):
    """聊天列表响应"""
    total_chats: int = Field(..., description="总聊天数")
    chats: List[ChatInfo] = Field(..., description="聊天列表")
    pinned_chats: List[ChatInfo] = Field(default_factory=list, description="置顶聊天列表")


class ChatSearchRequest(BaseSchema):
    """聊天搜索请求"""
    phone_number: str = Field(..., description="电话号码")
    query: str = Field(..., min_length=1, description="搜索关键词")
    limit: int = Field(20, ge=1, le=100, description="结果数量限制")


class ChatSearchResponse(BaseSchema):
    """聊天搜索响应"""
    query: str = Field(..., description="搜索关键词")
    total_results: int = Field(..., description="总结果数")
    chats: List[ChatInfo] = Field(..., description="聊天列表")


class ChatDetailResponse(BaseSchema):
    """聊天详情响应"""
    chat: ChatInfo = Field(..., description="聊天信息")
    permissions: Optional[Dict[str, bool]] = Field(None, description="权限信息")
    invite_link: Optional[str] = Field(None, description="邀请链接")
    is_member: bool = Field(True, description="是否是成员")


class MarkChatReadRequest(BaseSchema):
    """标记聊天已读请求"""
    phone_number: str = Field(..., description="电话号码")
    chat_id: int = Field(..., description="聊天ID")


class ToggleChatPinRequest(BaseSchema):
    """切换聊天置顶请求"""
    phone_number: str = Field(..., description="电话号码")
    chat_id: int = Field(..., description="聊天ID")
    pin: bool = Field(True, description="是否置顶")


class ArchiveChatRequest(BaseSchema):
    """归档聊天请求"""
    phone_number: str = Field(..., description="电话号码")
    chat_id: int = Field(..., description="聊天ID")
    archive: bool = Field(True, description="是否归档")


class ChatNotifications(BaseSchema):
    """聊天通知设置"""
    mute_for: Optional[int] = Field(None, description="静音时长（秒）")
    sound: Optional[str] = Field(None, description="通知声音")
    show_preview: bool = Field(True, description="是否显示预览")


class UpdateChatNotificationsRequest(BaseSchema):
    """更新聊天通知设置请求"""
    phone_number: str = Field(..., description="电话号码")
    chat_id: int = Field(..., description="聊天ID")
    notifications: ChatNotifications = Field(..., description="通知设置")