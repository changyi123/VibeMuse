#!/usr/bin/env python3

import tempfile
import subprocess
import os
import pyperclip
from utils.logger import setup_logger

logger = setup_logger(__name__)

def show_advanced_text_editor(initial_text):
    """高级多行文本编辑器选择器"""
    logger.info("🔧 启动高级文本编辑器选择器")
    
    print("\n" + "🔧" * 30)
    print("🔧 高级多行文本编辑器")
    print("🔧" * 30)
    print(f"📄 需要编辑的文本:\n{initial_text}")
    print("\n选择编辑器:")
    print("1. 📝 TextEdit (推荐，图形界面)")
    print("2. 💻 VS Code (如果已安装)")
    print("3. 🖋️  nano (终端编辑器，简单)")
    print("4. ⚡ vim (终端编辑器，高级)")
    print("5. 📋 直接输入 (多行终端输入)")
    print("6. ❌ 取消编辑")
    
    while True:
        choice = input("\n请选择编辑器 (1-6) [默认: 1]: ").strip() or "1"
        
        if choice == "1":
            return use_textedit(initial_text)
        elif choice == "2":
            return use_vscode(initial_text)
        elif choice == "3":
            return use_nano(initial_text)
        elif choice == "4":
            return use_vim(initial_text)
        elif choice == "5":
            return use_multiline_input(initial_text)
        elif choice == "6":
            print("❌ 取消编辑")
            return 'cancel'
        else:
            print("❌ 无效选择，请输入 1-6")


def use_textedit(initial_text):
    """使用TextEdit编辑"""
    try:
        from core.text_editor_macos import show_macos_text_editor
        return show_macos_text_editor(initial_text)
    except Exception as e:
        logger.error(f"TextEdit失败: {e}")
        return 'error'


def use_vscode(initial_text):
    """使用VS Code编辑"""
    try:
        import time
        timestamp = int(time.time())
        temp_file = f"/tmp/vibescribe_edit_{timestamp}.txt"
        
        # 写入文件
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(initial_text)
        
        print("🆚 启动 VS Code...")
        print("💡 在VS Code中编辑完成后请保存并关闭文件")
        
        # 尝试使用VS Code打开
        result = subprocess.run(['code', '-w', temp_file], 
                              timeout=300, capture_output=True)
        
        if result.returncode != 0:
            print("❌ VS Code 未找到或启动失败")
            return use_nano(initial_text)  # 回退到nano
        
        # 读取编辑后的内容
        with open(temp_file, 'r', encoding='utf-8') as f:
            edited_text = f.read().strip()
        
        pyperclip.copy(edited_text)
        print(f"✅ VS Code 编辑完成，已复制到剪贴板")
        
        os.unlink(temp_file)
        return 'confirm'
        
    except FileNotFoundError:
        print("❌ VS Code 未安装，使用nano编辑器")
        return use_nano(initial_text)
    except Exception as e:
        logger.error(f"VS Code编辑失败: {e}")
        return use_nano(initial_text)


def use_nano(initial_text):
    """使用nano编辑"""
    try:
        import time
        timestamp = int(time.time())
        temp_file = f"/tmp/vibescribe_edit_{timestamp}.txt"
        
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(initial_text)
        
        print("📝 启动 nano 编辑器...")
        print("💡 nano 快捷键:")
        print("   • Ctrl+O 保存")
        print("   • Ctrl+X 退出")
        print("   • Ctrl+G 查看帮助")
        
        subprocess.run(['nano', temp_file])
        
        with open(temp_file, 'r', encoding='utf-8') as f:
            edited_text = f.read().strip()
        
        pyperclip.copy(edited_text)
        print(f"✅ nano 编辑完成，已复制到剪贴板")
        
        os.unlink(temp_file)
        return 'confirm'
        
    except Exception as e:
        logger.error(f"nano编辑失败: {e}")
        return 'error'


def use_vim(initial_text):
    """使用vim编辑"""
    try:
        import time
        timestamp = int(time.time())
        temp_file = f"/tmp/vibescribe_edit_{timestamp}.txt"
        
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(initial_text)
        
        print("⚡ 启动 vim 编辑器...")
        print("💡 vim 基本操作:")
        print("   • i 进入插入模式")
        print("   • ESC 退出插入模式")  
        print("   • :w 保存")
        print("   • :wq 保存并退出")
        print("   • :q! 不保存退出")
        
        subprocess.run(['vim', temp_file])
        
        with open(temp_file, 'r', encoding='utf-8') as f:
            edited_text = f.read().strip()
        
        pyperclip.copy(edited_text)
        print(f"✅ vim 编辑完成，已复制到剪贴板")
        
        os.unlink(temp_file)
        return 'confirm'
        
    except Exception as e:
        logger.error(f"vim编辑失败: {e}")
        return 'error'


def use_multiline_input(initial_text):
    """使用多行终端输入"""
    try:
        print("\n📝 多行文本输入模式")
        print("="*40)
        print(f"当前文本:\n{initial_text}")
        print("="*40)
        print("💡 输入新的文本内容（支持多行）")
        print("💡 完成后输入单独一行的 'END' 结束输入")
        print("💡 或直接按 Ctrl+D")
        print("="*40)
        
        lines = []
        line_num = 1
        
        try:
            while True:
                try:
                    line = input(f"{line_num:2d}> ")
                    if line.strip() == 'END':
                        break
                    lines.append(line)
                    line_num += 1
                except EOFError:  # Ctrl+D
                    break
        except KeyboardInterrupt:
            print("\n❌ 取消输入")
            return 'cancel'
        
        if not lines:
            print("📝 未输入任何内容，使用原文本")
            edited_text = initial_text
        else:
            edited_text = '\n'.join(lines)
        
        print(f"\n📝 编辑后的文本:\n{edited_text}")
        confirm = input("\n确认使用这个文本吗？ (y/n) [默认: y]: ").strip().lower()
        
        if confirm in ['', 'y', 'yes']:
            pyperclip.copy(edited_text)
            print("✅ 已复制到剪贴板")
            return 'confirm'
        else:
            print("❌ 取消编辑")
            return 'cancel'
            
    except Exception as e:
        logger.error(f"多行输入失败: {e}")
        return 'error'