"""
应用配置模块
使用 pydantic v2 语法
"""
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator, ConfigDict


class Settings(BaseSettings):
    """应用设置类"""
    
    # 应用信息
    PROJECT_NAME: str = "Telegram FastAPI Client"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # API 设置
    API_V1_STR: str = "/api/v1"
    # BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Telegram API 凭据
    TELEGRAM_API_ID: int
    TELEGRAM_API_HASH: str
    
    # 会话存储设置
    TELEGRAM_SESSION_PATH: str = "./telegram_sessions"
    
    # 安全设置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # 日志设置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = "logs/telegram_api.log"
    
    # 使用新的 SettingsConfigDict
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )
    
    # @field_validator('BACKEND_CORS_ORIGINS', mode='before')
    # @classmethod
    # def assemble_cors_origins(cls, v):
    #     """处理CORS来源"""
    #     if isinstance(v, str) and not v.startswith("["):
    #         return [i.strip() for i in v.split(",")]
    #     elif isinstance(v, list):
    #         return v
    #     raise ValueError(v)


# 创建全局设置实例
settings = Settings()


class DevelopmentSettings(Settings):
    """开发环境设置"""
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    
    model_config = SettingsConfigDict(
        env_file=".env.development",
        env_file_encoding="utf-8",
        extra="ignore"
    )


class ProductionSettings(Settings):
    """生产环境设置"""
    DEBUG: bool = False
    LOG_LEVEL: str = "WARNING"
    
    model_config = SettingsConfigDict(
        env_file=".env.production",
        env_file_encoding="utf-8",
        extra="ignore"
    )