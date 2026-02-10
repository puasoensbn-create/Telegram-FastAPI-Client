"""
聊天相关API端点
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional

from app.services import chat_service
from app.schemas.base import ResponseSchema

router = APIRouter(tags=["chats"])

class ChatSearchRequest(BaseModel):
    """聊天搜索请求"""
    phone_number: str
    query: str = Field(..., min_length=1, description="搜索关键词")
    limit: int = Field(20, ge=1, le=100, description="结果数量限制")

class MarkChatReadRequest(BaseModel):
    """标记聊天已读请求"""
    phone_number: str
    chat_id: int

class ToggleChatPinRequest(BaseModel):
    """切换聊天置顶请求"""
    phone_number: str
    chat_id: int
    pin: bool = Field(True, description="是否置顶")

@router.get("/list/{phone_number}", summary="获取聊天列表")
async def get_chat_list(
    phone_number: str, 
    limit: int = 100,
    include_pinned: bool = True
):
    """
    获取用户的聊天列表
    
    包括私聊、群组、频道等所有聊天
    """
    try:
        chats = await chat_service.get_chats(phone_number, limit)
        
        # 根据参数过滤置顶聊天
        if not include_pinned:
            chats = [chat for chat in chats if not chat.get("is_pinned", False)]
        
        data = {
            "total_chats": len(chats),
            "chats": chats
        }
        
        return ResponseSchema.success(
            data=data,
            message=f"Found {len(chats)} chats"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/search", summary="搜索聊天")
async def search_chats(request: ChatSearchRequest):
    """
    搜索聊天
    
    可以根据标题、用户名等搜索
    """
    try:
        chats = await chat_service.search_chats(
            phone_number=request.phone_number,
            query=request.query,
            limit=request.limit
        )
        
        data = {
            "query": request.query,
            "total_results": len(chats),
            "chats": chats
        }
        
        return ResponseSchema.success(
            data=data,
            message=f"Found {len(chats)} chats for '{request.query}'"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/info/{phone_number}/{chat_id}", summary="获取聊天信息")
async def get_chat_info(phone_number: str, chat_id: int):
    """
    获取聊天的详细信息
    
    包括：
    - 基本信息
    - 类型
    - 成员数量（如果是群组）
    - 描述等
    """
    try:
        chat_info = await chat_service.get_chat_info(phone_number, chat_id)
        
        if not chat_info:
            raise HTTPException(status_code=404, detail=f"Chat {chat_id} not found")
        
        return ResponseSchema.success(
            data=chat_info,
            message="Chat info retrieved"
        )
    except HTTPException:
        raise
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/mark-read", summary="标记聊天为已读")
async def mark_chat_as_read(request: MarkChatReadRequest):
    """
    标记指定聊天的所有消息为已读
    """
    try:
        result = await chat_service.mark_chat_as_read(
            phone_number=request.phone_number,
            chat_id=request.chat_id
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to mark chat as read"))
        
        return ResponseSchema.success(
            data=result,
            message="Chat marked as read"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/toggle-pin", summary="切换聊天置顶状态")
async def toggle_chat_pin(request: ToggleChatPinRequest):
    """
    切换聊天的置顶状态
    """
    try:
        result = await chat_service.toggle_chat_pin(
            phone_number=request.phone_number,
            chat_id=request.chat_id,
            pin=request.pin
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to toggle chat pin"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Chat {'pinned' if request.pin else 'unpinned'}"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/pinned/{phone_number}", summary="获取置顶聊天")
async def get_pinned_chats(phone_number: str):
    """
    获取所有置顶的聊天
    """
    try:
        all_chats = await chat_service.get_chats(phone_number, limit=200)
        pinned_chats = [chat for chat in all_chats if chat.get("is_pinned", False)]
        
        data = {
            "total_pinned": len(pinned_chats),
            "chats": pinned_chats
        }
        
        return ResponseSchema.success(
            data=data,
            message=f"Found {len(pinned_chats)} pinned chats"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/unread/{phone_number}", summary="获取未读聊天")
async def get_unread_chats(phone_number: str):
    """
    获取有未读消息的聊天
    """
    try:
        all_chats = await chat_service.get_chats(phone_number, limit=200)
        unread_chats = [chat for chat in all_chats if chat.get("unread_count", 0) > 0]
        
        data = {
            "total_unread": len(unread_chats),
            "chats": unread_chats
        }
        
        return ResponseSchema.success(
            data=data,
            message=f"Found {len(unread_chats)} chats with unread messages"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))