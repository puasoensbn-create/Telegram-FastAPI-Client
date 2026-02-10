# test_telegram_import.py
import sys
print(f"Python版本: {sys.version}")
print(f"Python路径: {sys.path}\n")

try:
    import telegram
    print("✓ 成功导入 telegram 模块")
    print(f"  模块路径: {telegram.__file__}")
    
    # 检查模块内容
    print("\n✓ telegram 模块内容:")
    for item in dir(telegram):
        if not item.startswith('_'):
            print(f"  - {item}")
    
    # 检查 client 子模块
    print("\n✓ 尝试导入 telegram.client:")
    try:
        import telegram.client as tg_client
        print(f"  ✓ telegram.client 模块路径: {tg_client.__file__}")
        print("  ✓ telegram.client 内容:")
        for item in dir(tg_client):
            if not item.startswith('_'):
                print(f"    - {item}")
    except ImportError as e:
        print(f"  ✗ 无法导入 telegram.client: {e}")
    
    # 尝试直接导入 Client
    print("\n✓ 尝试直接导入 Client 类:")
    try:
        from telegram.client import Client
        print(f"  ✓ 成功导入 Client: {Client}")
    except ImportError as e:
        print(f"  ✗ 无法导入 Client: {e}")
        print("  尝试其他导入方式...")
        
        try:
            from telegram import Client
            print(f"  ✓ 从 telegram 直接导入 Client: {Client}")
        except ImportError:
            try:
                import telegram.client
                Client = telegram.client.Client
                print(f"  ✓ 通过 telegram.client.Client 导入: {Client}")
            except:
                print("  ✗ 所有导入方式都失败了")
    
except ImportError as e:
    print(f"✗ 无法导入 telegram 模块: {e}")
    print("\n请尝试:")
    print("1. pip install python-telegram")
    print("2. pip install --upgrade python-telegram")
    print("3. 检查是否有其他名为 'telegram' 的包冲突")