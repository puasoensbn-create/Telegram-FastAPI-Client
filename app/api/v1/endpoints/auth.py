from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from app.services.authentication_service import auth_service
from app.utils.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["authentication"])


class StartAuthRequest(BaseModel):
    phone_number: str


class VerifyCodeRequest(BaseModel):
    phone_number: str
    code: str


class VerifyPasswordRequest(BaseModel):
    phone_number: str
    password: str


class ResendCodeRequest(BaseModel):
    phone_number: str


@router.post("/start")
async def start_authentication(request: StartAuthRequest):
    """开始认证流程（发送验证码）"""
    try:
        logger.info(f"Starting authentication for {request.phone_number}")
        result = await auth_service.start_authentication(request.phone_number)
        
        if not result.get("success", False):
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Authentication failed")
            )
        
        return result
    except Exception as e:
        logger.error(f"Error in start_authentication: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/verify-code")
async def verify_code(request: VerifyCodeRequest):
    """验证验证码"""
    try:
        logger.info(f"Verifying code for {request.phone_number}")
        result = await auth_service.verify_code(request.phone_number, request.code)
        
        if not result.get("success", False):
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Verification failed")
            )
        
        return result
    except Exception as e:
        logger.error(f"Error in verify_code: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/verify-password")
async def verify_password(request: VerifyPasswordRequest):
    """验证2FA密码"""
    try:
        logger.info(f"Verifying password for {request.phone_number}")
        result = await auth_service.verify_password(request.phone_number, request.password)
        
        if not result.get("success", False):
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Password verification failed")
            )
        
        return result
    except Exception as e:
        logger.error(f"Error in verify_password: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{phone_number}")
async def get_auth_status(phone_number: str):
    """获取认证状态"""
    try:
        result = await auth_service.check_auth_status(phone_number)
        return result
    except Exception as e:
        logger.error(f"Error getting auth status for {phone_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/resend-code")
async def resend_code(request: ResendCodeRequest):
    """重新发送验证码"""
    try:
        logger.info(f"Resending code for {request.phone_number}")
        result = await auth_service.resend_code(request.phone_number)
        
        if not result.get("success", False):
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to resend code")
            )
        
        return result
    except Exception as e:
        logger.error(f"Error resending code: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/user-info/{phone_number}")
async def get_user_info(phone_number: str):
    """获取用户信息"""
    try:
        result = await auth_service.get_user_info(phone_number)
        
        if not result.get("success", False):
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to get user info")
            )
        
        return result
    except Exception as e:
        logger.error(f"Error getting user info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/logout")
async def logout(request: StartAuthRequest):
    """登出客户端"""
    try:
        logger.info(f"Logging out {request.phone_number}")
        result = await auth_service.logout(request.phone_number)
        
        if not result.get("success", False):
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to logout")
            )
        
        return result
    except Exception as e:
        logger.error(f"Error logging out: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list-clients")
async def list_clients():
    """列出所有客户端"""
    try:
        from app.services.client_manager import client_manager
        clients = client_manager.list_clients()
        return {
            "success": True,
            "data": {
                "clients": clients,
                "count": len(clients)
            },
            "message": "Successfully retrieved client list",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error listing clients: {e}")
        raise HTTPException(status_code=500, detail=str(e))