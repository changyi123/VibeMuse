#!/usr/bin/env python3

"""
独立运行的自定义编辑器 - 用于解决线程冲突问题
"""

import sys
import tempfile
import os
import json

# 添加父目录到路径，以便导入模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.custom_editor import CustomTextEditor

def main():
    if len(sys.argv) != 2:
        print("用法: python standalone_editor.py <temp_file>")
        sys.exit(1)
    
    temp_file = sys.argv[1]
    
    # 读取输入数据
    try:
        with open(temp_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        initial_text = data.get('text', '')
        title = data.get('title', 'VibeScribe - 文本编辑器')
        
    except Exception as e:
        print(f"读取输入文件失败: {e}")
        sys.exit(1)
    
    # 创建编辑器并运行
    try:
        editor = CustomTextEditor()
        result = editor.show_editor(initial_text, title)
        
        # 将结果写回文件
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump({'result': result}, f)
        
        sys.exit(0)
        
    except Exception as e:
        print(f"编辑器错误: {e}")
        # 写入错误结果
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump({'result': 'error'}, f)
        except:
            pass
        sys.exit(1)

if __name__ == "__main__":
    main()