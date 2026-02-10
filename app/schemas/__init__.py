"""
数据模型模块初始化
"""
from .base import BaseSchema, ResponseSchema, ErrorResponse, PaginationParams, PaginatedResponse
from .auth import (
    PhoneNumberRequest,
    VerifyCodeRequest,
    VerifyPasswordRequest,
    LoginResponse,
    UserInfo,
    UserInfoResponse,
    AuthStatusResponse,
    ClientInfo,
    ClientListResponse,
    LogoutRequest,
    LogoutResponse
)
from .message import (
    MessageType,
    MessageSender,
    MessageContent,
    MessageInfo,
    SendMessageRequest,
    SendPhotoRequest,
    SendDocumentRequest,
    MessageResponse,
    GetChatHistoryRequest,
    ChatHistoryResponse,
    DeleteMessagesRequest,
    ForwardMessagesRequest,
    ForwardResponse,
    SearchMessagesRequest,
    MessageSearchResponse
)
from .chat import (
    ChatType,
    LastMessage,
    ChatInfo,
    ChatListResponse,
    ChatSearchRequest,
    ChatSearchResponse,
    ChatDetailResponse,
    MarkChatReadRequest,
    ToggleChatPinRequest,
    ArchiveChatRequest,
    ChatNotifications,
    UpdateChatNotificationsRequest
)
from .group import (
    MemberRole,
    GroupMember,
    GroupInfo,
    CreateGroupRequest,
    CreateGroupResponse,
    AddMembersRequest,
    UpdateGroupTitleRequest,
    UpdateGroupDescriptionRequest,
    PromoteAdminRequest,
    RemoveMemberRequest,
    GroupMembersResponse,
    GroupPermissions,
    UpdateGroupPermissionsRequest,
    GroupInviteLink,
    CreateInviteLinkRequest,
    RevokeInviteLinkRequest
)
from .contact import (
    ContactInfo,
    AddContactRequest,
    ImportContactsRequest,
    ImportContactsResponse,
    ContactListResponse,
    DeleteContactRequest,
    SearchContactsRequest,
    ContactSearchResponse,
    UpdateContactRequest,
    ContactDetailResponse,
    BlockContactRequest,
    UnblockContactRequest
)
from .settings import (
    PrivacyRule,
    PrivacySetting,
    SessionInfo,
    UpdateProfileRequest,
    UpdateProfilePhotoRequest,
    UpdatePrivacySettingRequest,
    ChangePasswordRequest,
    TerminateSessionRequest,
    ActiveSessionsResponse,
    PrivacySettingsResponse,
    AccountSecurity,
    NotificationSettings,
    UpdateNotificationSettingsRequest,
    LanguagePreference,
    UpdateLanguageRequest
)

__all__ = [
    # 基础模型
    'BaseSchema',
    'ResponseSchema', 
    'ErrorResponse',
    'PaginationParams',
    'PaginatedResponse',
    
    # 认证相关
    'PhoneNumberRequest',
    'VerifyCodeRequest',
    'VerifyPasswordRequest',
    'LoginResponse',
    'UserInfo',
    'UserInfoResponse',
    'AuthStatusResponse',
    'ClientInfo',
    'ClientListResponse',
    'LogoutRequest',
    'LogoutResponse',
    
    # 消息相关
    'MessageType',
    'MessageSender',
    'MessageContent',
    'MessageInfo',
    'SendMessageRequest',
    'SendPhotoRequest',
    'SendDocumentRequest',
    'MessageResponse',
    'GetChatHistoryRequest',
    'ChatHistoryResponse',
    'DeleteMessagesRequest',
    'ForwardMessagesRequest',
    'ForwardResponse',
    'SearchMessagesRequest',
    'MessageSearchResponse',
    
    # 聊天相关
    'ChatType',
    'LastMessage',
    'ChatInfo',
    'ChatListResponse',
    'ChatSearchRequest',
    'ChatSearchResponse',
    'ChatDetailResponse',
    'MarkChatReadRequest',
    'ToggleChatPinRequest',
    'ArchiveChatRequest',
    'ChatNotifications',
    'UpdateChatNotificationsRequest',
    
    # 群组相关
    'MemberRole',
    'GroupMember',
    'GroupInfo',
    'CreateGroupRequest',
    'CreateGroupResponse',
    'AddMembersRequest',
    'UpdateGroupTitleRequest',
    'UpdateGroupDescriptionRequest',
    'PromoteAdminRequest',
    'RemoveMemberRequest',
    'GroupMembersResponse',
    'GroupPermissions',
    'UpdateGroupPermissionsRequest',
    'GroupInviteLink',
    'CreateInviteLinkRequest',
    'RevokeInviteLinkRequest',
    
    # 联系人相关
    'ContactInfo',
    'AddContactRequest',
    'ImportContactsRequest',
    'ImportContactsResponse',
    'ContactListResponse',
    'DeleteContactRequest',
    'SearchContactsRequest',
    'ContactSearchResponse',
    'UpdateContactRequest',
    'ContactDetailResponse',
    'BlockContactRequest',
    'UnblockContactRequest',
    
    # 设置相关
    'PrivacyRule',
    'PrivacySetting',
    'SessionInfo',
    'UpdateProfileRequest',
    'UpdateProfilePhotoRequest',
    'UpdatePrivacySettingRequest',
    'ChangePasswordRequest',
    'TerminateSessionRequest',
    'ActiveSessionsResponse',
    'PrivacySettingsResponse',
    'AccountSecurity',
    'NotificationSettings',
    'UpdateNotificationSettingsRequest',
    'LanguagePreference',
    'UpdateLanguageRequest'
]