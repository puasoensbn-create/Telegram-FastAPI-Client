"""
数据库模型
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.sql import func
from .session import Base

class User(Base):
    """用户模型"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(20), unique=True, index=True, nullable=False)
    telegram_id = Column(Integer, unique=True, index=True)
    first_name = Column(String(100))
    last_name = Column(String(100))
    username = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


class Session(Base):
    """会话模型"""
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(20), index=True, nullable=False)
    session_id = Column(String(100), nullable=False)
    device_info = Column(JSON)
    ip_address = Column(String(50))
    last_active = Column(DateTime, server_default=func.now())
    created_at = Column(DateTime, server_default=func.now())


class MessageLog(Base):
    """消息日志模型"""
    __tablename__ = "message_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(20), index=True, nullable=False)
    chat_id = Column(Integer, index=True, nullable=False)
    message_id = Column(Integer, nullable=False)
    message_type = Column(String(50))
    content = Column(Text)
    direction = Column(String(10))  # 'incoming' or 'outgoing'
    timestamp = Column(DateTime, server_default=func.now())