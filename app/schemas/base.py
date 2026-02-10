"""
基础数据模型
"""
from pydantic import BaseModel, Field
from typing import Optional, Any, Dict, List, Generic, TypeVar
from datetime import datetime

T = TypeVar('T')

class BaseSchema(BaseModel):
    """基础模型类"""
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class TimestampMixin(BaseSchema):
    """时间戳混合类"""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ResponseSchema(BaseSchema, Generic[T]):
    """标准API响应模型"""
    status: str = Field("success", description="响应状态: success/error")
    data: Optional[T] = Field(None, description="响应数据")
    message: Optional[str] = Field(None, description="响应消息")
    timestamp: datetime = Field(default_factory=datetime.now, description="响应时间戳")
    
    @classmethod
    def success(cls, data: Any = None, message: str = "操作成功") -> "ResponseSchema":
        """创建成功响应"""
        return cls(
            status="success",
            data=data,
            message=message
        )
    
    @classmethod
    def error(cls, message: str, error_code: Optional[str] = None) -> "ResponseSchema":
        """创建错误响应"""
        error_data = {"message": message}
        if error_code:
            error_data["error_code"] = error_code
        
        return cls(
            status="error",
            data=error_data,
            message=message
        )


class ErrorResponse(BaseSchema):
    """错误响应模型"""
    detail: str = Field(..., description="错误详情")
    error_code: Optional[str] = Field(None, description="错误代码")
    timestamp: datetime = Field(default_factory=datetime.now, description="错误发生时间")


class PaginationParams(BaseSchema):
    """分页参数"""
    page: int = Field(1, ge=1, description="页码")
    limit: int = Field(20, ge=1, le=100, description="每页数量")


class PaginatedResponse(BaseSchema, Generic[T]):
    """分页响应"""
    items: List[T] = Field(..., description="数据列表")
    total: int = Field(..., description="总数量")
    page: int = Field(..., description="当前页码")
    limit: int = Field(..., description="每页数量")
    total_pages: int = Field(..., description="总页数")
    
    @classmethod
    def create(cls, items: List[T], total: int, page: int, limit: int) -> "PaginatedResponse":
        """创建分页响应"""
        total_pages = (total + limit - 1) // limit if limit > 0 else 0
        return cls(
            items=items,
            total=total,
            page=page,
            limit=limit,
            total_pages=total_pages
        )