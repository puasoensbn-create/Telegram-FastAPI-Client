#!/usr/bin/env python3
"""
启动脚本
"""
import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

def check_environment():
    """检查环境配置"""
    env_file = Path(".env")

    if not env_file.exists():
        print("错误: .env 文件不存在")
        print("请复制 .env.example 为 .env 并配置你的 Telegram API 凭据")
        return False
    
    # 检查必要的环境变量
    required_vars = ["TELEGRAM_API_ID", "TELEGRAM_API_HASH"]
    missing_vars = []

    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"错误: 缺少环境变量: {', '.join(missing_vars)}")
        print("请在 .env 文件中配置这些变量")
        return False
    
    return True

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="Telegram FastAPI Client")
    parser.add_argument("--host", default="0.0.0.0", help="绑定主机")
    parser.add_argument("--port", type=int, default=8000, help="绑定端口")
    parser.add_argument("--reload", action="store_true", help="启用热重载")
    parser.add_argument("--workers", type=int, default=1, help="工作进程数")
    parser.add_argument("--log-level", default="info", help="日志级别")
    
    args = parser.parse_args()
    
    # 检查环境配置
    if not check_environment():
        sys.exit(1)
    
    # 导入环境变量
    from dotenv import load_dotenv
    load_dotenv()
    
    # 启动服务器
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        workers=args.workers,
        log_level=args.log_level
    )

if __name__ == "__main__":
    main()