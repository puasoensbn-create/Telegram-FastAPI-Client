"""
基础 Schema 模型 - 完整兼容版 (修复 staticmethod 访问问题)
"""
from typing import Generic, TypeVar, Optional, Any, List
from pydantic import BaseModel, Field
from datetime import datetime

DataT = TypeVar("DataT")

class BaseSchema(BaseModel):
    class Config:
        from_attributes = True

class ResponseSchema(BaseModel, Generic[DataT]):
    success: bool = True
    message: str = ""
    data: Optional[DataT] = None
    error: Optional[str] = None

    @classmethod
    def success(cls, data: Any = None, message: str = "Success"):
        return cls(success=True, data=data, message=message)

    @classmethod
    def error(cls, error: str, message: str = "Error"):
        return cls(success=False, error=error, message=message)

class BaseResponse(BaseModel, Generic[DataT]):
    success: bool
    data: Optional[DataT] = None
    message: str = "Success"
    error: Optional[str] = None
    code: int = 200
    timestamp: datetime = Field(default_factory=datetime.now)

class SystemHealthData(BaseModel):
    cpu_load_percent: float
    memory_used_mb: float
    memory_available_mb: float
    disk_sessions_usage_percent: float

class TelegramEngineStats(BaseModel):
    total_active_instances: int
    ready_instances: int
    authorizing_instances: int
    issue_clients: list

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    code: int = 400

class PaginationParams(BaseModel):
    page: int = 1
    page_size: int = 50

class PaginatedResponse(ResponseSchema, Generic[DataT]):
    total: int
    page: int
    page_size: int
