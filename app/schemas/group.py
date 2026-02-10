"""
群组相关数据模型
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

from .base import BaseSchema


class MemberRole(str, Enum):
    """成员角色枚举"""
    CREATOR = "creator"
    ADMINISTRATOR = "administrator"
    MEMBER = "member"
    RESTRICTED = "restricted"
    LEFT = "left"
    BANNED = "banned"


class GroupMember(BaseSchema):
    """群组成员"""
    user_id: int = Field(..., description="用户ID")
    role: MemberRole = Field(..., description="成员角色")
    first_name: str = Field(..., description="名字")
    last_name: Optional[str] = Field(None, description="姓氏")
    username: Optional[str] = Field(None, description="用户名")
    phone_number: Optional[str] = Field(None, description="电话号码")
    joined_date: datetime = Field(..., description="加入时间")
    inviter_user_id: Optional[int] = Field(None, description="邀请者ID")
    is_verified: bool = Field(False, description="是否验证")


class GroupInfo(BaseSchema):
    """群组信息"""
    id: int = Field(..., description="群组ID")
    title: str = Field(..., description="群组标题")
    description: Optional[str] = Field(None, description="群组描述")
    username: Optional[str] = Field(None, description="群组用户名")
    invite_link: Optional[str] = Field(None, description="邀请链接")
    member_count: int = Field(..., description="成员数量")
    is_verified: bool = Field(False, description="是否验证")
    is_scam: bool = Field(False, description="是否是诈骗")
    is_fake: bool = Field(False, description="是否是假群组")
    date: datetime = Field(..., description="创建时间")
    creator_id: Optional[int] = Field(None, description="创建者ID")
    permissions: Dict[str, bool] = Field(default_factory=dict, description="权限设置")


class CreateGroupRequest(BaseSchema):
    """创建群组请求"""
    phone_number: str = Field(..., description="创建者电话号码")
    title: str = Field(
        ..., 
        min_length=1, 
        max_length=255,
        description="群组标题"
    )
    user_ids: List[int] = Field(
        ..., 
        min_items=1,
        description="初始成员用户ID列表"
    )
    description: Optional[str] = Field(None, description="群组描述")
    
    @validator('user_ids')
    def validate_user_ids(cls, v):
        """验证用户ID列表"""
        if len(v) > 200:  # Telegram限制
            raise ValueError('Too many initial members (max 200)')
        return v


class CreateGroupResponse(BaseSchema):
    """创建群组响应"""
    group: GroupInfo = Field(..., description="群组信息")
    initial_members: int = Field(..., description="初始成员数量")
    message: str = Field("Group created successfully", description="创建消息")


class AddMembersRequest(BaseSchema):
    """添加成员请求"""
    phone_number: str = Field(..., description="电话号码")
    group_id: int = Field(..., description="群组ID")
    user_ids: List[int] = Field(..., min_items=1, description="要添加的用户ID列表")


class UpdateGroupTitleRequest(BaseSchema):
    """更新群组标题请求"""
    phone_number: str = Field(..., description="电话号码")
    group_id: int = Field(..., description="群组ID")
    title: str = Field(..., min_length=1, max_length=255, description="新标题")


class UpdateGroupDescriptionRequest(BaseSchema):
    """更新群组描述请求"""
    phone_number: str = Field(..., description="电话号码")
    group_id: int = Field(..., description="群组ID")
    description: str = Field(..., description="新描述")


class PromoteAdminRequest(BaseSchema):
    """提升管理员请求"""
    phone_number: str = Field(..., description="电话号码")
    group_id: int = Field(..., description="群组ID")
    user_id: int = Field(..., description="用户ID")
    can_change_info: bool = Field(True, description="是否可以更改信息")
    can_delete_messages: bool = Field(True, description="是否可以删除消息")
    can_invite_users: bool = Field(True, description="是否可以邀请用户")
    can_restrict_members: bool = Field(True, description="是否可以限制成员")
    can_pin_messages: bool = Field(True, description="是否可以置顶消息")
    can_promote_members: bool = Field(False, description="是否可以提升其他成员")


class RemoveMemberRequest(BaseSchema):
    """移除成员请求"""
    phone_number: str = Field(..., description="电话号码")
    group_id: int = Field(..., description="群组ID")
    user_id: int = Field(..., description="用户ID")


class GroupMembersResponse(BaseSchema):
    """群组成员响应"""
    group_id: int = Field(..., description="群组ID")
    total_members: int = Field(..., description="总成员数")
    members: List[GroupMember] = Field(..., description="成员列表")
    admins: List[GroupMember] = Field(..., description="管理员列表")
    creators: List[GroupMember] = Field(..., description="创建者列表")


class GroupPermissions(BaseSchema):
    """群组权限"""
    can_send_messages: bool = Field(True, description="是否可以发送消息")
    can_send_media: bool = Field(True, description="是否可以发送媒体")
    can_send_polls: bool = Field(True, description="是否可以发送投票")
    can_send_stickers: bool = Field(True, description="是否可以发送贴纸")
    can_change_info: bool = Field(True, description="是否可以更改信息")
    can_invite_users: bool = Field(True, description="是否可以邀请用户")
    can_pin_messages: bool = Field(False, description="是否可以置顶消息")


class UpdateGroupPermissionsRequest(BaseSchema):
    """更新群组权限请求"""
    phone_number: str = Field(..., description="电话号码")
    group_id: int = Field(..., description="群组ID")
    permissions: GroupPermissions = Field(..., description="权限设置")


class GroupInviteLink(BaseSchema):
    """群组邀请链接"""
    link: str = Field(..., description="邀请链接")
    creator_id: int = Field(..., description="创建者ID")
    date: datetime = Field(..., description="创建时间")
    expire_date: Optional[datetime] = Field(None, description="过期时间")
    member_limit: Optional[int] = Field(None, description="成员限制")
    usage_count: Optional[int] = Field(None, description="使用次数")


class CreateInviteLinkRequest(BaseSchema):
    """创建邀请链接请求"""
    phone_number: str = Field(..., description="电话号码")
    group_id: int = Field(..., description="群组ID")
    expire_date: Optional[datetime] = Field(None, description="过期时间")
    member_limit: Optional[int] = Field(None, ge=1, description="成员限制")


class RevokeInviteLinkRequest(BaseSchema):
    """撤销邀请链接请求"""
    phone_number: str = Field(..., description="电话号码")
    group_id: int = Field(..., description="群组ID")
    invite_link: str = Field(..., description="邀请链接")