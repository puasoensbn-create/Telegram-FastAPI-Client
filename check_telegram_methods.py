# check_telegram_methods.py
import sys
sys.path.append('.')

try:
    from telegram.client import Telegram
    
    # 创建测试实例
    tg = Telegram(
        api_id=123456,
        api_hash='test_hash',
        phone='+1234567890',
        database_encryption_key='test123',
        files_directory='./test_sessions'
    )
    
    print("✓ Telegram 类方法:")
    methods = [m for m in dir(tg) if not m.startswith('_') and callable(getattr(tg, m))]
    for method in sorted(methods):
        print(f"  - {method}")
    
    print("\n✓ Telegram 类属性:")
    attrs = [a for a in dir(tg) if not a.startswith('_') and not callable(getattr(tg, a))]
    for attr in sorted(attrs):
        print(f"  - {attr}: {getattr(tg, attr, 'N/A')}")
        
except Exception as e:
    print(f"✗ 错误: {e}")
    import traceback
    traceback.print_exc()