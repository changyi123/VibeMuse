#!/usr/bin/env python3
"""
升级脚本：集成新的热键管理系统到现有程序
"""

import os
import shutil
from datetime import datetime


def backup_file(filepath):
    """备份原文件"""
    if os.path.exists(filepath):
        backup_path = f"{filepath}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy2(filepath, backup_path)
        print(f"✅ 已备份: {filepath} -> {backup_path}")
        return backup_path
    return None


def upgrade_main_py():
    """更新main.py使用新的热键管理器"""
    print("\n📝 更新 main.py...")
    
    # 在文件开头添加导入
    import_code = """from core.hotkey_manager import HotkeyManager
from core.platform_helper import platform_helper
"""
    
    # 读取main.py
    with open('main.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经导入
    if 'HotkeyManager' not in content:
        # 在其他core导入后添加
        insert_pos = content.find('from core.config_manager import ConfigManager')
        if insert_pos != -1:
            end_of_line = content.find('\n', insert_pos)
            content = content[:end_of_line+1] + import_code + content[end_of_line+1:]
            
        # 备份并写入
        backup_file('main.py')
        with open('main.py', 'w', encoding='utf-8') as f:
            f.write(content)
        print("✅ main.py 已更新")
    else:
        print("⏩ main.py 已包含新的导入")


def upgrade_desktop_py():
    """更新vibemuse_desktop.py使用新的热键管理器"""
    print("\n📝 更新 vibemuse_desktop.py...")
    
    # 在文件开头添加导入
    import_code = """from core.hotkey_manager import HotkeyManager
from core.platform_helper import platform_helper
"""
    
    # 读取文件
    with open('vibemuse_desktop.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经导入
    if 'HotkeyManager' not in content:
        # 在其他core导入后添加
        insert_pos = content.find('from core.config_manager import ConfigManager')
        if insert_pos != -1:
            end_of_line = content.find('\n', insert_pos)
            content = content[:end_of_line+1] + import_code + content[end_of_line+1:]
            
        # 备份并写入
        backup_file('vibemuse_desktop.py')
        with open('vibemuse_desktop.py', 'w', encoding='utf-8') as f:
            f.write(content)
        print("✅ vibemuse_desktop.py 已更新")
    else:
        print("⏩ vibemuse_desktop.py 已包含新的导入")


def create_example_usage():
    """创建使用示例"""
    example_code = '''#!/usr/bin/env python3
"""
热键管理器使用示例
展示如何在VibeMuse中使用新的热键管理系统
"""

from core.hotkey_manager import HotkeyManager
from core.platform_helper import platform_helper
import time


def main():
    print("🎯 VibeMuse热键管理器示例")
    print(f"当前平台: {platform_helper.system}")
    
    # 创建热键管理器
    hotkey_mgr = HotkeyManager()
    
    # 显示可用热键
    print("\\n可用的热键组合:")
    available = hotkey_mgr.get_available_hotkeys()
    for key, config in list(available.items())[:10]:
        print(f"  • {config['description']}")
    
    # 设置热键
    hotkey_str = input("\\n请输入热键 (默认: ctrl+m): ").strip() or "ctrl+m"
    
    # 验证热键
    is_valid, message = hotkey_mgr.validate_hotkey(hotkey_str)
    if not is_valid:
        print(f"⚠️  {message}")
        return
    
    # 设置热键
    if hotkey_mgr.set_hotkey(hotkey_str):
        print(f"✅ 热键设置成功: {hotkey_mgr.get_display_name()}")
    else:
        print("❌ 热键设置失败")
        return
    
    # 定义回调函数
    def on_start():
        print("🎤 开始录音...")
    
    def on_stop():
        print("🛑 停止录音")
    
    # 开始监听
    print(f"\\n开始监听热键: {hotkey_mgr.get_display_name()}")
    print("按下热键测试，按 Ctrl+C 退出\\n")
    
    hotkey_mgr.start_listening(on_start, on_stop)
    
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\\n退出程序")
        hotkey_mgr.stop_listening()


if __name__ == "__main__":
    main()
'''
    
    with open('test_hotkey_manager.py', 'w', encoding='utf-8') as f:
        f.write(example_code)
    print("\n✅ 创建示例文件: test_hotkey_manager.py")


def update_requirements():
    """更新requirements.txt"""
    print("\n📝 更新 requirements.txt...")
    
    # 读取现有依赖
    if os.path.exists('requirements.txt'):
        with open('requirements.txt', 'r') as f:
            existing_deps = f.read()
    else:
        existing_deps = ""
    
    # 需要添加的依赖（Windows特定）
    new_deps = []
    if 'win10toast' not in existing_deps:
        new_deps.append('win10toast  # Windows通知支持')
    if 'pywin32' not in existing_deps:
        new_deps.append('pywin32  # Windows COM接口')
    if 'distro' not in existing_deps:
        new_deps.append('distro  # Linux发行版检测')
    
    if new_deps:
        backup_file('requirements.txt')
        with open('requirements.txt', 'a') as f:
            f.write('\n# 跨平台支持\n')
            for dep in new_deps:
                f.write(f'{dep}\n')
        print("✅ requirements.txt 已更新")
    else:
        print("⏩ requirements.txt 已包含所需依赖")


def main():
    print("="*60)
    print("🚀 VibeMuse 热键系统升级脚本")
    print("="*60)
    
    # 确保在正确的目录
    if not os.path.exists('main.py') or not os.path.exists('vibemuse_desktop.py'):
        print("❌ 请在VibeMuse项目根目录运行此脚本")
        return
    
    print("\n此脚本将:")
    print("  1. 备份原有文件")
    print("  2. 集成新的热键管理器")
    print("  3. 添加跨平台支持")
    print("  4. 创建测试示例")
    
    confirm = input("\n确定继续？(Y/N): ").strip().upper()
    if confirm != 'Y':
        print("已取消")
        return
    
    # 执行升级
    upgrade_main_py()
    upgrade_desktop_py()
    create_example_usage()
    update_requirements()
    
    print("\n"+"="*60)
    print("✅ 升级完成！")
    print("\n下一步:")
    print("  1. 测试热键管理器: python test_hotkey_manager.py")
    print("  2. 运行修复版安装脚本: ./install_fixed.sh")
    print("  3. Windows用户运行: install.bat")
    print("="*60)


if __name__ == "__main__":
    main()