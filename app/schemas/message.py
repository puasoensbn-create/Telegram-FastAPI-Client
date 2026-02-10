"""
消息相关数据模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Union, Dict, Any
from datetime import datetime
from enum import Enum

from .base import BaseSchema


class MessageType(str, Enum):
    """消息类型枚举"""
    TEXT = "text"
    PHOTO = "photo"
    DOCUMENT = "document"
    AUDIO = "audio"
    VIDEO = "video"
    VOICE = "voice"
    STICKER = "sticker"
    LOCATION = "location"
    CONTACT = "contact"
    UNKNOWN = "unknown"


class MessageSender(BaseSchema):
    """消息发送者"""
    user_id: Optional[int] = Field(None, description="用户ID")
    is_bot: bool = Field(False, description="是否是机器人")
    first_name: Optional[str] = Field(None, description="名字")
    last_name: Optional[str] = Field(None, description="姓氏")
    username: Optional[str] = Field(None, description="用户名")


class MessageContent(BaseSchema):
    """消息内容"""
    type: MessageType = Field(..., description="消息类型")
    text: Optional[str] = Field(None, description="文本内容")
    caption: Optional[str] = Field(None, description="图片/视频描述")
    file_name: Optional[str] = Field(None, description="文件名")
    duration: Optional[int] = Field(None, description="音频/视频时长（秒）")
    width: Optional[int] = Field(None, description="图片/视频宽度")
    height: Optional[int] = Field(None, description="图片/视频高度")
    mime_type: Optional[str] = Field(None, description="MIME类型")


class MessageInfo(BaseSchema):
    """消息信息"""
    id: int = Field(..., description="消息ID")
    chat_id: int = Field(..., description="聊天ID")
    date: datetime = Field(..., description="发送时间")
    sender: Optional[MessageSender] = Field(None, description="发送者信息")
    is_outgoing: bool = Field(..., description="是否是自己发送的")
    content: MessageContent = Field(..., description="消息内容")
    reply_to_message_id: Optional[int] = Field(None, description="回复的消息ID")
    views: Optional[int] = Field(None, description="查看次数（频道消息）")


class SendMessageRequest(BaseSchema):
    """发送消息请求"""
    phone_number: str = Field(..., description="发送者电话号码")
    chat_id: Union[int, str] = Field(..., description="聊天ID")
    text: str = Field(
        ..., 
        min_length=1, 
        max_length=4096,
        description="消息文本"
    )
    reply_to_message_id: Optional[int] = Field(None, description="回复的消息ID")


class SendPhotoRequest(BaseSchema):
    """发送照片请求"""
    phone_number: str = Field(..., description="发送者电话号码")
    chat_id: int = Field(..., description="聊天ID")
    photo_path: str = Field(..., description="照片文件路径")
    caption: Optional[str] = Field(None, description="照片描述")
    reply_to_message_id: Optional[int] = Field(None, description="回复的消息ID")


class SendDocumentRequest(BaseSchema):
    """发送文件请求"""
    phone_number: str = Field(..., description="发送者电话号码")
    chat_id: int = Field(..., description="聊天ID")
    document_path: str = Field(..., description="文件路径")
    caption: Optional[str] = Field(None, description="文件描述")
    reply_to_message_id: Optional[int] = Field(None, description="回复的消息ID")


class MessageResponse(BaseSchema):
    """消息发送响应"""
    message_id: int = Field(..., description="消息ID")
    chat_id: int = Field(..., description="聊天ID")
    text: Optional[str] = Field(None, description="消息文本")
    file_path: Optional[str] = Field(None, description="文件路径")
    type: MessageType = Field(..., description="消息类型")
    date: datetime = Field(default_factory=datetime.now, description="发送时间")


class GetChatHistoryRequest(BaseSchema):
    """获取聊天历史请求"""
    phone_number: str = Field(..., description="电话号码")
    chat_id: int = Field(..., description="聊天ID")
    limit: int = Field(50, ge=1, le=1000, description="消息数量限制")
    from_message_id: int = Field(0, ge=0, description="起始消息ID")


class ChatHistoryResponse(BaseSchema):
    """聊天历史响应"""
    chat_id: int = Field(..., description="聊天ID")
    total_messages: int = Field(..., description="总消息数")
    messages: List[MessageInfo] = Field(..., description="消息列表")
    has_more: bool = Field(..., description="是否有更多消息")


class DeleteMessagesRequest(BaseSchema):
    """删除消息请求"""
    phone_number: str = Field(..., description="电话号码")
    chat_id: int = Field(..., description="聊天ID")
    message_ids: List[int] = Field(..., min_items=1, description="要删除的消息ID列表")


class ForwardMessagesRequest(BaseSchema):
    """转发消息请求"""
    phone_number: str = Field(..., description="电话号码")
    from_chat_id: int = Field(..., description="源聊天ID")
    to_chat_id: int = Field(..., description="目标聊天ID")
    message_ids: List[int] = Field(..., min_items=1, description="要转发的消息ID列表")


class ForwardResponse(BaseSchema):
    """转发响应"""
    from_chat_id: int = Field(..., description="源聊天ID")
    to_chat_id: int = Field(..., description="目标聊天ID")
    forwarded_messages: int = Field(..., description="转发的消息数量")
    message_ids: Optional[List[int]] = Field(None, description="新消息ID列表")


class SearchMessagesRequest(BaseSchema):
    """搜索消息请求"""
    phone_number: str = Field(..., description="电话号码")
    chat_id: int = Field(..., description="聊天ID")
    query: str = Field(..., min_length=1, description="搜索关键词")
    limit: int = Field(50, ge=1, le=100, description="结果数量限制")


class MessageSearchResponse(BaseSchema):
    """消息搜索响应"""
    chat_id: int = Field(..., description="聊天ID")
    query: str = Field(..., description="搜索关键词")
    total_results: int = Field(..., description="总结果数")
    messages: List[MessageInfo] = Field(..., description="消息列表")