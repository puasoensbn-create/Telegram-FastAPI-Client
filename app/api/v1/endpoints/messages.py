"""
消息相关API端点
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Union

from app.services import message_service
from app.schemas.base import ResponseSchema

router = APIRouter(tags=["messages"])

class SendMessageRequest(BaseModel):
    """发送消息请求"""
    phone_number: str = Field(..., description="发送者电话号码")
    chat_id: Union[int, str] = Field(..., description="聊天ID（可以是整数或字符串）")
    text: str = Field(
        ..., 
        min_length=1, 
        max_length=4096,
        description="消息文本"
    )

class SendPhotoRequest(BaseModel):
    """发送照片请求"""
    phone_number: str
    chat_id: int = Field(..., description="聊天ID")
    photo_path: str = Field(..., description="照片文件路径")
    caption: Optional[str] = Field(None, description="照片描述")

class GetChatHistoryRequest(BaseModel):
    """获取聊天历史请求"""
    phone_number: str
    chat_id: int = Field(..., description="聊天ID")
    limit: int = Field(50, ge=1, le=1000, description="消息数量限制")
    from_message_id: int = Field(0, ge=0, description="起始消息ID")

class DeleteMessagesRequest(BaseModel):
    """删除消息请求"""
    phone_number: str
    chat_id: int
    message_ids: List[int] = Field(..., min_items=1, description="要删除的消息ID列表")

class ForwardMessagesRequest(BaseModel):
    """转发消息请求"""
    phone_number: str
    from_chat_id: int = Field(..., description="源聊天ID")
    to_chat_id: int = Field(..., description="目标聊天ID")
    message_ids: List[int] = Field(..., min_items=1, description="要转发的消息ID列表")

@router.post("/send", summary="发送文本消息")
async def send_message(request: SendMessageRequest):
    """
    发送文本消息到指定聊天
    
    支持私聊、群组、频道等所有聊天类型
    """
    try:
        result = await message_service.send_text_message(
            phone_number=request.phone_number,
            chat_id=request.chat_id,
            text=request.text
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to send message"))
        
        return ResponseSchema.success(
            data=result,
            message="Message sent successfully"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/send-photo", summary="发送照片")
async def send_photo(request: SendPhotoRequest):
    """
    发送照片到指定聊天
    
    支持JPG、PNG等常见图片格式
    """
    try:
        result = await message_service.send_photo(
            phone_number=request.phone_number,
            chat_id=request.chat_id,
            photo_path=request.photo_path,
            caption=request.caption
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to send photo"))
        
        return ResponseSchema.success(
            data=result,
            message="Photo sent successfully"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/history", summary="获取聊天历史")
async def get_chat_history(request: GetChatHistoryRequest):
    """
    获取指定聊天的消息历史
    
    可以指定消息数量和起始消息ID
    """
    try:
        result = await message_service.get_chat_history(
            phone_number=request.phone_number,
            chat_id=request.chat_id,
            limit=request.limit,
            from_message_id=request.from_message_id
        )
        
        if not result.get("success"):
            # 如果只是没有消息，不认为是错误
            if "not found" in result.get("error", "").lower():
                return ResponseSchema.success(
                    data={
                        "chat_id": request.chat_id,
                        "total_messages": 0,
                        "messages": []
                    },
                    message="No messages found"
                )
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to get chat history"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Found {result.get('total_messages', 0)} messages"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/delete", summary="删除消息")
async def delete_messages(request: DeleteMessagesRequest):
    """
    删除指定消息
    
    注意：只能删除自己发送的消息，且有时间限制
    """
    try:
        result = await message_service.delete_messages(
            phone_number=request.phone_number,
            chat_id=request.chat_id,
            message_ids=request.message_ids
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to delete messages"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Deleted {result.get('deleted_messages', 0)} messages"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/forward", summary="转发消息")
async def forward_messages(request: ForwardMessagesRequest):
    """
    将消息从一个聊天转发到另一个聊天
    """
    try:
        result = await message_service.forward_messages(
            phone_number=request.phone_number,
            from_chat_id=request.from_chat_id,
            to_chat_id=request.to_chat_id,
            message_ids=request.message_ids
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to forward messages"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Forwarded {result.get('forwarded_messages', 0)} messages"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/last-messages/{phone_number}/{chat_id}", summary="获取最近消息")
async def get_last_messages(phone_number: str, chat_id: int, limit: int = 20):
    """
    获取指定聊天的最近消息
    
    简化接口，默认获取最近20条消息
    """
    try:
        result = await message_service.get_chat_history(
            phone_number=phone_number,
            chat_id=chat_id,
            limit=limit,
            from_message_id=0
        )
        
        if not result.get("success"):
            return ResponseSchema.success(
                data={
                    "chat_id": chat_id,
                    "total_messages": 0,
                    "messages": []
                },
                message="No messages found"
            )
        
        return ResponseSchema.success(
            data=result,
            message=f"Found {result.get('total_messages', 0)} messages"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))