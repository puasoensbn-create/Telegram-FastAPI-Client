"""
用户设置相关API端点
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from app.services import settings_service
from app.schemas.base import ResponseSchema

router = APIRouter(tags=["settings"])

class UpdateProfileRequest(BaseModel):
    """更新资料请求"""
    phone_number: str
    first_name: Optional[str] = Field(None, min_length=1, description="名字")
    last_name: Optional[str] = Field(None, description="姓氏")
    bio: Optional[str] = Field(None, max_length=255, description="个人简介")

class UpdateProfilePhotoRequest(BaseModel):
    """更新头像请求"""
    phone_number: str
    photo_path: str = Field(..., description="头像图片路径")

class UpdatePrivacySettingRequest(BaseModel):
    """更新隐私设置请求"""
    phone_number: str
    setting_type: str = Field(
        ...,
        description="设置类型：last_seen, profile_photo, calls, chat_invite, phone_number"
    )
    rule: str = Field(
        ...,
        description="规则：everyone, contacts, nobody"
    )

class ChangePasswordRequest(BaseModel):
    """更改密码请求"""
    phone_number: str
    old_password: str = Field(..., description="旧密码")
    new_password: str = Field(..., min_length=6, description="新密码")

class TerminateSessionRequest(BaseModel):
    """终止会话请求"""
    phone_number: str
    session_id: int

@router.put("/profile", summary="更新用户资料")
async def update_profile(request: UpdateProfileRequest):
    """
    更新用户的基本资料
    
    包括姓名、简介等
    """
    try:
        result = await settings_service.update_profile(
            phone_number=request.phone_number,
            first_name=request.first_name,
            last_name=request.last_name,
            bio=request.bio
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to update profile"))
        
        return ResponseSchema.success(
            data=result,
            message="Profile updated successfully"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.put("/profile-photo", summary="更新头像")
async def update_profile_photo(request: UpdateProfilePhotoRequest):
    """
    更新用户头像
    
    支持常见的图片格式
    """
    try:
        result = await settings_service.update_profile_photo(
            phone_number=request.phone_number,
            photo_path=request.photo_path
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to update profile photo"))
        
        return ResponseSchema.success(
            data=result,
            message="Profile photo updated"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/privacy/{phone_number}", summary="获取隐私设置")
async def get_privacy_settings(phone_number: str):
    """
    获取用户的隐私设置
    
    包括最后上线时间、头像、通话等隐私设置
    """
    try:
        result = await settings_service.get_privacy_settings(phone_number)
        
        if not result.get("success"):
            return ResponseSchema.success(
                data={
                    "settings": {},
                    "message": "Could not retrieve privacy settings"
                },
                message="Privacy settings not available"
            )
        
        return ResponseSchema.success(
            data=result,
            message="Privacy settings retrieved"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.put("/privacy", summary="更新隐私设置")
async def update_privacy_setting(request: UpdatePrivacySettingRequest):
    """
    更新隐私设置
    
    可以设置谁可以看到你的最后上线时间、头像等
    """
    try:
        result = await settings_service.update_privacy_setting(
            phone_number=request.phone_number,
            setting_type=request.setting_type,
            rule=request.rule
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to update privacy setting"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Privacy setting '{request.setting_type}' updated to '{request.rule}'"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/sessions/{phone_number}", summary="获取活跃会话")
async def get_active_sessions(phone_number: str):
    """
    获取用户的所有活跃会话
    
    包括当前设备和历史登录的设备
    """
    try:
        result = await settings_service.get_active_sessions(phone_number)
        
        if not result.get("success"):
            return ResponseSchema.success(
                data={
                    "total_sessions": 0,
                    "sessions": []
                },
                message="Could not retrieve sessions"
            )
        
        return ResponseSchema.success(
            data=result,
            message=f"Found {result.get('total_sessions', 0)} active sessions"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.delete("/session", summary="终止会话")
async def terminate_session(request: TerminateSessionRequest):
    """
    终止指定的会话
    
    可以从其他设备上登出
    """
    try:
        result = await settings_service.terminate_session(
            phone_number=request.phone_number,
            session_id=request.session_id
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to terminate session"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Session {request.session_id} terminated"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/change-password", summary="更改2FA密码")
async def change_password(request: ChangePasswordRequest):
    """
    更改两步验证密码
    
    需要提供旧密码和新密码
    """
    try:
        result = await settings_service.change_password(
            phone_number=request.phone_number,
            old_password=request.old_password,
            new_password=request.new_password
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to change password"))
        
        return ResponseSchema.success(
            data=result,
            message="Password changed successfully"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/account-settings/{phone_number}", summary="获取账户设置")
async def get_account_settings(phone_number: str):
    """
    获取账户的各种设置状态
    
    包括密码启用状态、安全值等
    """
    try:
        result = await settings_service.get_account_settings(phone_number)
        
        if not result.get("success"):
            return ResponseSchema.success(
                data={
                    "account_settings": {}
                },
                message="Could not retrieve account settings"
            )
        
        return ResponseSchema.success(
            data=result,
            message="Account settings retrieved"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))