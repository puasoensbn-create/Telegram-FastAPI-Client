import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from app.core.config import settings

# 确保日志目录存在
def ensure_log_directory():
    """确保日志目录存在"""
    log_path = Path(settings.LOG_FILE)
    log_dir = log_path.parent
    if not log_dir.exists():
        log_dir.mkdir(parents=True, exist_ok=True)
    return log_path

# 确保会话目录存在
def ensure_session_directory():
    """确保会话目录存在"""
    session_dir = Path(settings.TELEGRAM_SESSION_PATH)
    if not session_dir.exists():
        session_dir.mkdir(parents=True, exist_ok=True)

def setup_logging():
    """设置日志配置"""
    # 确保目录存在
    log_path = ensure_log_directory()
    ensure_session_directory()
    
    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 创建文件处理器（带轮转）
    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    
    # 配置根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    
    # 移除现有的处理器
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # 添加新的处理器
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    # 设置第三方库的日志级别
    logging.getLogger("telegram").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    
    logger = logging.getLogger(__name__)
    logger.info(f"Logging configured successfully. Log file: {log_path}")
    return logger

def get_logger(name: str):
    """获取指定名称的日志记录器"""
    return logging.getLogger(name)

# 初始化日志
_logger = setup_logging()