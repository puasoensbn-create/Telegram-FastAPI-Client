"""
辅助函数
"""
import re
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta


def validate_phone_number(phone: str) -> bool:
    """验证电话号码格式"""
    if not phone:
        return False
    
    # 检查是否以+开头
    if not phone.startswith('+'):
        return False
    
    # 移除+号，检查剩余部分是否为数字
    numbers = phone[1:].replace(' ', '').replace('-', '')
    return numbers.isdigit() and len(numbers) >= 7


def format_phone_number(phone: str) -> str:
    """格式化电话号码"""
    if not phone:
        return phone
    
    # 确保以+开头
    if not phone.startswith('+'):
        phone = '+' + phone
    
    # 移除所有非数字字符（除了+）
    numbers = ''.join(filter(str.isdigit, phone[1:]))
    return '+' + numbers


def sanitize_text(text: str, max_length: int = 4096) -> str:
    """清理文本"""
    if not text:
        return text
    
    # 移除多余空格
    text = ' '.join(text.split())
    
    # 截断到最大长度
    if len(text) > max_length:
        text = text[:max_length]
    
    return text


def parse_datetime(date_str: str) -> Optional[datetime]:
    """解析日期时间字符串"""
    if not date_str:
        return None
    
    try:
        # 尝试ISO格式
        return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    except ValueError:
        try:
            # 尝试其他常见格式
            formats = [
                '%Y-%m-%d %H:%M:%S',
                '%Y/%m/%d %H:%M:%S',
                '%d/%m/%Y %H:%M:%S',
                '%Y-%m-%dT%H:%M:%S',
            ]
            
            for fmt in formats:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
        except:
            pass
    
    return None


def format_timedelta(delta: timedelta) -> str:
    """格式化时间差"""
    total_seconds = int(delta.total_seconds())
    
    if total_seconds < 60:
        return f"{total_seconds}秒"
    elif total_seconds < 3600:
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes}分{seconds}秒"
    elif total_seconds < 86400:
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        return f"{hours}小时{minutes}分"
    else:
        days = total_seconds // 86400
        hours = (total_seconds % 86400) // 3600
        return f"{days}天{hours}小时"


def deep_merge(dict1: Dict, dict2: Dict) -> Dict:
    """深度合并两个字典"""
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    
    return result


def chunk_list(lst: List, chunk_size: int) -> List[List]:
    """将列表分块"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def get_file_extension(filename: str) -> str:
    """获取文件扩展名"""
    if '.' in filename:
        return filename.split('.')[-1].lower()
    return ''


def is_valid_image_extension(extension: str) -> bool:
    """检查是否是有效的图片扩展名"""
    valid_extensions = {'jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'}
    return extension.lower() in valid_extensions


def generate_session_name(phone_number: str) -> str:
    """生成会话文件名"""
    # 移除+号和空格
    clean_number = phone_number.replace('+', '').replace(' ', '').replace('-', '')
    return f"session_{clean_number}"