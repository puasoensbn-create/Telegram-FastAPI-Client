"""
基础 Schema 模型 - 兼容原版并扩展标准规范
"""
from typing import Generic, TypeVar, Optional, Any, List
from pydantic import BaseModel, Field
from datetime import datetime

DataT = TypeVar("DataT")

# --- 新增的工业标准模型 ---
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

# --- 兼容旧代码的旧模型名称 ---
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True

class ResponseSchema(BaseModel, Generic[DataT]):
    success: bool = True
    message: str = ""
    data: Optional[DataT] = None
    error: Optional[str] = None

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
