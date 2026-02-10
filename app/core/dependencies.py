"""
FastAPI依赖项
"""
from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.security import verify_api_key
from app.core.config import settings

# HTTP Bearer认证
security = HTTPBearer()


def get_api_key(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """获取并验证API密钥"""
    api_key = credentials.credentials
    # 这里可以添加API密钥验证逻辑
    # 例如：verify_api_key(api_key, stored_key)
    return api_key


def verify_client_permission(phone_number: str, api_key: str) -> bool:
    """验证客户端权限"""
    # 这里可以实现具体的权限验证逻辑
    # 例如：检查用户是否有权访问该电话号码
    return True


class RateLimiter:
    """简单的速率限制器"""
    
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.requests = {}
    
    async def __call__(self, phone_number: str):
        """速率限制检查"""
        import time
        current_time = time.time()
        minute_ago = current_time - 60
        
        # 清理过期的请求记录
        self.requests = {
            k: [t for t in v if t > minute_ago]
            for k, v in self.requests.items()
        }
        
        # 检查速率限制
        if phone_number in self.requests:
            requests = self.requests[phone_number]
            if len(requests) >= self.requests_per_minute:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests"
                )
            requests.append(current_time)
        else:
            self.requests[phone_number] = [current_time]
        
        return True


# 创建速率限制器实例
rate_limiter = RateLimiter(requests_per_minute=60)


def get_rate_limiter() -> RateLimiter:
    """获取速率限制器"""
    return rate_limiter


def get_settings():
    """获取设置"""
    return settings