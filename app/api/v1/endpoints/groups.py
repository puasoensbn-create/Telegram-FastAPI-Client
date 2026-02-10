"""
群组相关API端点
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional

from app.services import group_service
from app.schemas.base import ResponseSchema

router = APIRouter(tags=["groups"])

class CreateGroupRequest(BaseModel):
    """创建群组请求"""
    phone_number: str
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

class AddMembersRequest(BaseModel):
    """添加成员请求"""
    phone_number: str
    group_id: int
    user_ids: List[int] = Field(..., min_items=1, description="要添加的用户ID列表")

class UpdateGroupTitleRequest(BaseModel):
    """更新群组标题请求"""
    phone_number: str
    group_id: int
    title: str = Field(..., min_length=1, max_length=255, description="新标题")

class UpdateGroupDescriptionRequest(BaseModel):
    """更新群组描述请求"""
    phone_number: str
    group_id: int
    description: str = Field(..., description="新描述")

class PromoteAdminRequest(BaseModel):
    """提升管理员请求"""
    phone_number: str
    group_id: int
    user_id: int

class RemoveMemberRequest(BaseModel):
    """移除成员请求"""
    phone_number: str
    group_id: int
    user_id: int

@router.post("/create", summary="创建群组")
async def create_group(request: CreateGroupRequest):
    """
    创建新的群组
    
    需要提供标题和至少一个初始成员
    """
    try:
        result = await group_service.create_group(
            phone_number=request.phone_number,
            title=request.title,
            user_ids=request.user_ids
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to create group"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Group '{request.title}' created successfully"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/members/add", summary="添加群组成员")
async def add_group_members(request: AddMembersRequest):
    """
    添加成员到群组
    
    可以批量添加多个成员
    """
    try:
        result = await group_service.add_group_members(
            phone_number=request.phone_number,
            group_id=request.group_id,
            user_ids=request.user_ids
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to add members"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Added {result.get('added_count', 0)} members to group"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/members/{phone_number}/{group_id}", summary="获取群组成员")
async def get_group_members(
    phone_number: str, 
    group_id: int,
    limit: int = 200
):
    """
    获取群组成员列表
    
    包括成员的角色和加入时间等信息
    """
    try:
        result = await group_service.get_group_members(
            phone_number=phone_number,
            group_id=group_id,
            limit=limit
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=404, detail=result.get("error", "Group not found"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Found {result.get('total_members', 0)} members"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.put("/title", summary="更新群组标题")
async def update_group_title(request: UpdateGroupTitleRequest):
    """
    更新群组标题
    
    只有群组管理员可以修改标题
    """
    try:
        result = await group_service.update_group_title(
            phone_number=request.phone_number,
            group_id=request.group_id,
            title=request.title
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to update title"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Group title updated to '{request.title}'"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.put("/description", summary="更新群组描述")
async def update_group_description(request: UpdateGroupDescriptionRequest):
    """
    更新群组描述
    
    只有群组管理员可以修改描述
    """
    try:
        result = await group_service.update_group_description(
            phone_number=request.phone_number,
            group_id=request.group_id,
            description=request.description
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to update description"))
        
        return ResponseSchema.success(
            data=result,
            message="Group description updated"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/promote-admin", summary="提升成员为管理员")
async def promote_group_admin(request: PromoteAdminRequest):
    """
    将普通成员提升为管理员
    
    需要当前用户是群组创建者或管理员
    """
    try:
        result = await group_service.promote_group_admin(
            phone_number=request.phone_number,
            group_id=request.group_id,
            user_id=request.user_id
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to promote admin"))
        
        return ResponseSchema.success(
            data=result,
            message=f"User {request.user_id} promoted to admin"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.delete("/member", summary="移除群组成员")
async def remove_group_member(request: RemoveMemberRequest):
    """
    从群组中移除成员
    
    需要当前用户是群组管理员
    """
    try:
        result = await group_service.remove_group_member(
            phone_number=request.phone_number,
            group_id=request.group_id,
            user_id=request.user_id
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to remove member"))
        
        return ResponseSchema.success(
            data=result,
            message=f"User {request.user_id} removed from group"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/my-groups/{phone_number}", summary="获取用户的所有群组")
async def get_user_groups(phone_number: str):
    """
    获取用户创建或加入的所有群组
    """
    try:
        # 使用chat_service获取所有聊天，然后过滤出群组
        from app.services import chat_service
        all_chats = await chat_service.get_chats(phone_number, limit=200)
        
        # 过滤出群组
        groups = [
            chat for chat in all_chats 
            if chat.get("type") in ["group", "supergroup"]
        ]
        
        data = {
            "total_groups": len(groups),
            "groups": groups
        }
        
        return ResponseSchema.success(
            data=data,
            message=f"Found {len(groups)} groups"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))