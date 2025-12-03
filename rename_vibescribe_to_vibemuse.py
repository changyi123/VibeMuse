#!/usr/bin/env python3
"""
批量将代码中的 vibescribe 重命名为 vibemuse
这是导致录音问题的根本原因 - 文件名不匹配
"""

import os
import glob
import shutil
from datetime import datetime


def backup_file(filepath):
    """备份文件"""
    backup_path = f"{filepath}.backup.rename.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(filepath, backup_path)
    print(f"📄 备份: {os.path.basename(filepath)} -> {os.path.basename(backup_path)}")
    return backup_path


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
            backup_file(filepath)
            
            # 写入新内容
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"📝 更新文件: {filepath}")
            for change in changes_made:
                print(change)
            print()
            return True
        else:
            print(f"⏩ 跳过文件: {filepath} (无需更改)")
            return False
            
    except Exception as e:
        print(f"❌ 处理文件失败: {filepath} - {e}")
        return False


def main():
    print("="*60)
    print("🔄 VibeMuse 名称统一修复工具")
    print("="*60)
    print("将代码中残留的 'vibescribe' 全部改为 'vibemuse'")
    print("这可能是导致录音问题的根本原因！")
    print()
    
    # 定义替换规则
    replacements = {
        # 临时文件路径
        '/tmp/vibescribe_text.txt': '/tmp/vibemuse_text.txt',
        '/tmp/vibescribe_status.txt': '/tmp/vibemuse_status.txt',
        '/tmp/vibescribe_edit_': '/tmp/vibemuse_edit_',
        'vibescribe_edit_': 'vibemuse_edit_',
        
        # 脚本和进程名
        'vibescribe_desktop.py': 'vibemuse_desktop.py',
        'vibescribe_terminal_start.sh': 'vibemuse_terminal_start.sh',
        
        # 变量名和函数名
        'self.vibescribe': 'self.vibemuse_service',
        'start_vibescribe_service': 'start_vibemuse_service',
        'stop_vibescribe_service': 'stop_vibemuse_service',
        
        # 提示信息
        './vibescribe.sh': './vibemuse.sh',
        'vibescribe --install': 'vibemuse --install',
        'VibeSscribe': 'VibeMuse',
        
        # 其他可能的变体
        'vibescribe': 'vibemuse',
        'VibeSscribe': 'VibeMuse',
    }
    
    # 扫描所有Python文件
    python_files = []
    for pattern in ['**/*.py', '**/*.sh']:
        python_files.extend(glob.glob(pattern, recursive=True))
    
    print(f"🔍 找到 {len(python_files)} 个文件需要检查")
    print()
    
    # 询问确认
    response = input("确定要执行批量重命名吗？(y/N): ").strip().lower()
    if response != 'y':
        print("❌ 操作已取消")
        return
    
    print("\n开始处理文件...")
    print("-" * 40)
    
    updated_files = 0
    
    for filepath in sorted(python_files):
        if os.path.isfile(filepath) and not filepath.endswith('.backup'):
            if rename_in_file(filepath, replacements):
                updated_files += 1
    
    print("=" * 40)
    print(f"✅ 完成！共更新了 {updated_files} 个文件")
    print()
    print("🎯 修复的关键问题:")
    print("  • 统一了所有临时文件名 (vibescribe -> vibemuse)")
    print("  • 修复了进程名称不匹配问题")
    print("  • 统一了脚本引用")
    print()
    print("🔄 建议后续操作:")
    print("  1. 清理旧的临时文件: rm -f /tmp/vibescribe_*")
    print("  2. 重新启动程序测试录音功能")
    print("  3. 如果问题解决，可以删除备份文件")
    print()
    print("🧹 清理备份文件命令:")
    print("  find . -name '*.backup.rename.*' -delete")


if __name__ == "__main__":
    main()