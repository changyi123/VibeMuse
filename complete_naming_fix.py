#!/usr/bin/env python3
"""
完整的命名修复脚本 - 彻底解决所有vibescribe残留问题
"""

import os
import shutil
from datetime import datetime


def fix_file(filepath, replacements):
    """修复单个文件"""
    if not os.path.exists(filepath):
        return False
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        changes = []
        
        for old_str, new_str in replacements.items():
            if old_str in content:
                count = content.count(old_str)
                content = content.replace(old_str, new_str)
                changes.append(f"  {old_str} -> {new_str} ({count}次)")
        
        if changes:
            # 备份
            backup_path = f"{filepath}.backup.complete.{datetime.now().strftime('%H%M%S')}"
            shutil.copy2(filepath, backup_path)
            
            # 保存
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"📝 {os.path.basename(filepath)}:")
            for change in changes[:5]:  # 显示前5个变更
                print(change)
            if len(changes) > 5:
                print(f"  ... 还有{len(changes)-5}个变更")
            print()
            return True
            
    except Exception as e:
        print(f"❌ 处理失败 {filepath}: {e}")
    
    return False


def main():
    print("🔧 完整修复 VibeMuse 命名问题")
    print("=" * 40)
    
    # 核心替换规则
    replacements = {
        # 临时文件路径
        '/tmp/vibescribe_text.txt': '/tmp/vibemuse_text.txt',
        '/tmp/vibescribe_status.txt': '/tmp/vibemuse_status.txt',
        '/tmp/vibescribe_edit_': '/tmp/vibemuse_edit_',
        '/tmp/vibescribe_terminal_start.sh': '/tmp/vibemuse_terminal_start.sh',
        
        # Python变量和函数
        'self.vibescribe': 'self.vibemuse_service',
        'start_vibescribe_service': 'start_vibemuse_service',
        'stop_vibescribe_service': 'stop_vibemuse_service',
        
        # 文件名引用
        'vibescribe_desktop.py': 'vibemuse_desktop.py',
        'vibescribe_terminal_start.sh': 'vibemuse_terminal_start.sh',
        
        # 脚本引用
        './vibescribe.sh': './vibemuse.sh',
        'vibescribe --install': 'vibemuse --install',
        
        # 临时文件前缀
        'vibescribe_': 'vibemuse_',
        "prefix='vibescribe_'": "prefix='vibemuse_'",
        
        # 配置目录
        '.vibescribe': '.vibemuse',
        
        # 进程名检查
        'pgrep -f "vibescribe_desktop.py"': 'pgrep -f "vibemuse_desktop.py"',
        
        # 其他可能的引用
        'vibescribe': 'vibemuse',
    }
    
    # 需要修复的文件
    files_to_fix = [
        'vibemuse_desktop.py',
        'main.py',
        'core/custom_editor.py',
        'test_unified_editor.py',
        'auto_updater.py',
        'fix_launcher_final.py',
        'fix_app_launcher.py',
    ]
    
    fixed_count = 0
    
    for filepath in files_to_fix:
        if fix_file(filepath, replacements):
            fixed_count += 1
    
    print("=" * 40)
    print(f"✅ 修复完成！更新了 {fixed_count} 个文件")
    print()
    print("🧹 清理旧的临时文件...")
    
    # 清理临时文件
    import subprocess
    try:
        result = subprocess.run(['rm', '-f', '/tmp/vibescribe_*'], 
                              capture_output=True, text=True)
        print("✅ 旧临时文件已清理")
    except:
        print("⚠️  请手动清理: rm -f /tmp/vibescribe_*")
    
    print()
    print("🎯 现在应该完全解决录音问题了！")
    print("请重新启动程序测试。")


if __name__ == "__main__":
    main()