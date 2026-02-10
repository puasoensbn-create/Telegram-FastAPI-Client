"""
联系人相关API端点
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional

from app.services import contact_service
from app.schemas.base import ResponseSchema

router = APIRouter(tags=["contacts"])

class AddContactRequest(BaseModel):
    """添加联系人请求"""
    phone_number: str = Field(..., description="当前用户电话号码")
    contact_phone: str = Field(..., description="联系人电话号码")
    first_name: str = Field(..., min_length=1, description="联系人名字")
    last_name: Optional[str] = Field("", description="联系人姓氏")

class ImportContactsRequest(BaseModel):
    """批量导入联系人请求"""
    phone_number: str
    contacts: List[dict] = Field(
        ...,
        min_items=1,
        description="联系人列表，每个包含phone_number、first_name、last_name"
    )

class DeleteContactRequest(BaseModel):
    """删除联系人请求"""
    phone_number: str
    contact_id: int

class SearchContactsRequest(BaseModel):
    """搜索联系人请求"""
    phone_number: str
    query: str = Field(..., min_length=1, description="搜索关键词")
    limit: int = Field(20, ge=1, le=100, description="结果数量限制")

@router.get("/list/{phone_number}", summary="获取联系人列表")
async def get_contact_list(phone_number: str):
    """
    获取用户的所有联系人
    
    包括联系人的基本信息
    """
    try:
        contacts = await contact_service.get_contacts(phone_number)
        
        data = {
            "total_contacts": len(contacts),
            "contacts": contacts
        }
        
        return ResponseSchema.success(
            data=data,
            message=f"Found {len(contacts)} contacts"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/add", summary="添加联系人")
async def add_contact(request: AddContactRequest):
    """
    添加新的联系人
    
    需要联系人的电话号码和姓名
    """
    try:
        result = await contact_service.add_contact(
            phone_number=request.phone_number,
            contact_phone=request.contact_phone,
            first_name=request.first_name,
            last_name=request.last_name
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to add contact"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Contact {request.first_name} {request.last_name} added"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.delete("/delete", summary="删除联系人")
async def delete_contact(request: DeleteContactRequest):
    """
    删除联系人
    
    根据联系人ID删除
    """
    try:
        result = await contact_service.delete_contact(
            phone_number=request.phone_number,
            contact_id=request.contact_id
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to delete contact"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Contact {request.contact_id} deleted"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/search", summary="搜索联系人")
async def search_contacts(request: SearchContactsRequest):
    """
    搜索联系人
    
    可以根据姓名、用户名、电话号码搜索
    """
    try:
        contacts = await contact_service.search_contacts(
            phone_number=request.phone_number,
            query=request.query,
            limit=request.limit
        )
        
        data = {
            "query": request.query,
            "total_results": len(contacts),
            "contacts": contacts
        }
        
        return ResponseSchema.success(
            data=data,
            message=f"Found {len(contacts)} contacts for '{request.query}'"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.post("/import", summary="批量导入联系人")
async def import_contacts(request: ImportContactsRequest):
    """
    批量导入联系人
    
    可以一次导入多个联系人
    """
    try:
        result = await contact_service.import_contacts(
            phone_number=request.phone_number,
            contacts=request.contacts
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to import contacts"))
        
        return ResponseSchema.success(
            data=result,
            message=f"Imported {result.get('imported_count', 0)} contacts"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/info/{phone_number}/{contact_id}", summary="获取联系人详细信息")
async def get_contact_info(phone_number: str, contact_id: int):
    """
    获取联系人的详细信息
    """
    try:
        result = await contact_service.get_contact_info(
            phone_number=phone_number,
            contact_id=contact_id
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=404, detail=result.get("error", "Contact not found"))
        
        return ResponseSchema.success(
            data=result.get("contact_info"),
            message="Contact info retrieved"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))

@router.get("/frequent/{phone_number}", summary="获取常用联系人")
async def get_frequent_contacts(phone_number: str, limit: int = 20):
    """
    获取常用联系人
    
    注意：这个接口可能需要额外的数据统计
    这里简化实现，返回所有联系人
    """
    try:
        contacts = await contact_service.get_contacts(phone_number)
        
        # 这里简化，实际应该根据交互频率排序
        frequent_contacts = contacts[:limit] if contacts else []
        
        data = {
            "total_frequent": len(frequent_contacts),
            "contacts": frequent_contacts
        }
        
        return ResponseSchema.success(
            data=data,
            message=f"Found {len(frequent_contacts)} frequent contacts"
        )
    except Exception as e:
        return ResponseSchema.error(str(e))