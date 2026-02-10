"""
联系人相关数据模型
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime

from .base import BaseSchema


class ContactInfo(BaseSchema):
    """联系人信息"""
    id: int = Field(..., description="联系人ID")
    first_name: str = Field(..., description="名字")
    last_name: Optional[str] = Field(None, description="姓氏")
    username: Optional[str] = Field(None, description="用户名")
    phone_number: str = Field(..., description="电话号码")
    is_contact: bool = Field(True, description="是否是联系人")
    is_mutual_contact: bool = Field(False, description="是否互相关注")
    is_verified: bool = Field(False, description="是否验证")
    is_scam: bool = Field(False, description="是否是诈骗")
    is_fake: bool = Field(False, description="是否是假的")
    photo_url: Optional[str] = Field(None, description="头像URL")
    bio: Optional[str] = Field(None, description="个人简介")
    last_seen: Optional[datetime] = Field(None, description="最后上线时间")


class AddContactRequest(BaseSchema):
    """添加联系人请求"""
    phone_number: str = Field(..., description="当前用户电话号码")
    contact_phone: str = Field(..., description="联系人电话号码")
    first_name: str = Field(..., min_length=1, description="联系人名字")
    last_name: Optional[str] = Field("", description="联系人姓氏")
    
    @validator('contact_phone')
    def validate_contact_phone(cls, v):
        """验证联系人电话号码格式"""
        if not v.startswith('+'):
            raise ValueError('Contact phone number must start with +')
        return v


class ImportContactsRequest(BaseSchema):
    """批量导入联系人请求"""
    phone_number: str = Field(..., description="当前用户电话号码")
    contacts: List[Dict[str, str]] = Field(
        ...,
        min_items=1,
        description="联系人列表，每个包含phone_number、first_name、last_name"
    )
    
    @validator('contacts')
    def validate_contacts(cls, v):
        """验证联系人列表"""
        for contact in v:
            if 'phone_number' not in contact or 'first_name' not in contact:
                raise ValueError('Each contact must have phone_number and first_name')
            
            phone = contact['phone_number']
            if not phone.startswith('+'):
                raise ValueError(f'Phone number {phone} must start with +')
        
        return v


class ImportContactsResponse(BaseSchema):
    """导入联系人响应"""
    imported_count: int = Field(..., description="导入数量")
    failed_count: int = Field(..., description="失败数量")
    user_ids: List[int] = Field(..., description="用户ID列表")
    failed_contacts: List[Dict[str, Any]] = Field(default_factory=list, description="失败的联系人")


class ContactListResponse(BaseSchema):
    """联系人列表响应"""
    total_contacts: int = Field(..., description="总联系人数")
    contacts: List[ContactInfo] = Field(..., description="联系人列表")
    mutual_contacts: List[ContactInfo] = Field(default_factory=list, description="互相关注的联系人")
    frequent_contacts: List[ContactInfo] = Field(default_factory=list, description="常用联系人")


class DeleteContactRequest(BaseSchema):
    """删除联系人请求"""
    phone_number: str = Field(..., description="当前用户电话号码")
    contact_id: int = Field(..., description="联系人ID")


class SearchContactsRequest(BaseSchema):
    """搜索联系人请求"""
    phone_number: str = Field(..., description="当前用户电话号码")
    query: str = Field(..., min_length=1, description="搜索关键词")
    limit: int = Field(20, ge=1, le=100, description="结果数量限制")


class ContactSearchResponse(BaseSchema):
    """联系人搜索响应"""
    query: str = Field(..., description="搜索关键词")
    total_results: int = Field(..., description="总结果数")
    contacts: List[ContactInfo] = Field(..., description="联系人列表")


class UpdateContactRequest(BaseSchema):
    """更新联系人请求"""
    phone_number: str = Field(..., description="当前用户电话号码")
    contact_id: int = Field(..., description="联系人ID")
    first_name: Optional[str] = Field(None, description="新名字")
    last_name: Optional[str] = Field(None, description="新姓氏")


class ContactDetailResponse(BaseSchema):
    """联系人详情响应"""
    contact: ContactInfo = Field(..., description="联系人信息")
    common_chats: List[Dict[str, Any]] = Field(default_factory=list, description="共同群聊")
    can_send_message: bool = Field(True, description="是否可以发送消息")
    is_blocked: bool = Field(False, description="是否被屏蔽")


class BlockContactRequest(BaseSchema):
    """屏蔽联系人请求"""
    phone_number: str = Field(..., description="当前用户电话号码")
    contact_id: int = Field(..., description="联系人ID")


class UnblockContactRequest(BaseSchema):
    """解除屏蔽联系人请求"""
    phone_number: str = Field(..., description="当前用户电话号码")
    contact_id: int = Field(..., description="联系人ID")