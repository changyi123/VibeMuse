#!/usr/bin/env python3
"""
自动修复命名问题 - 无需用户交互
"""

import os
import glob
import shutil
from datetime import datetime


def rename_in_file(filepath, replacements):
    """在文件中执行重命名"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        changes_made = []
        
        for old_str, new_str in replacements.items():
            if old_str in content:
                count = content.count(old_str)
                content = content.replace(old_str, new_str)
                changes_made.append(f"  ✅ {old_str} -> {new_str} ({count} 处)")
        
        if changes_made:
            # 备份原文件
            backup_path = f"{filepath}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            shutil.copy2(filepath, backup_path)
            
            # 写入新内容
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"📝 更新: {os.path.basename(filepath)}")
            for change in changes_made[:3]:  # 只显示前3个变更
                print(change)
            if len(changes_made) > 3:
                print(f"    ... 还有 {len(changes_made) - 3} 个变更")
            print()
            return True
            
    except Exception as e:
        print(f"❌ 失败: {filepath} - {e}")
        return False
    
    return False


def main():
    print("🔧 自动修复 VibeMuse 命名问题...")
    
    # 核心替换规则 - 专注于临时文件路径问题
    replacements = {
        # 关键的临时文件路径
        '/tmp/vibescribe_text.txt': '/tmp/vibemuse_text.txt',
        '/tmp/vibescribe_status.txt': '/tmp/vibemuse_status.txt',
        '/tmp/vibescribe_edit_': '/tmp/vibemuse_edit_',
        'vibescribe_edit_': 'vibemuse_edit_',
    }
    
    # 只处理核心文件
    core_files = [
        'main.py',
        'vibemuse_desktop.py',
        'core/unified_subprocess_editor.py',
        'core/terminal_editor.py',
        'core/text_editor_macos.py',
        'core/advanced_text_editor.py',
    ]
    
    updated_files = 0
    
    for filepath in core_files:
        if os.path.isfile(filepath):
            if rename_in_file(filepath, replacements):
                updated_files += 1
    
    print(f"✅ 修复完成！更新了 {updated_files} 个核心文件")
    print("\n这应该解决录音按下就停止的问题！")
    print("现在请重新测试录音功能。")


if __name__ == "__main__":
    main()