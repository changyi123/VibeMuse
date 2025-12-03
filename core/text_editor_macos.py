#!/usr/bin/env python3

import tempfile
import subprocess
import os
import pyperclip
from utils.logger import setup_logger

logger = setup_logger(__name__)

def show_macos_text_editor(initial_text):
    """使用macOS原生文本编辑器"""
    logger.info("🍎 使用 TextEdit 多行文本编辑器")
    
    try:
        # 创建临时文件，使用更好的文件名
        import time
        timestamp = int(time.time())
        temp_file = f"/tmp/vibescribe_edit_{timestamp}.txt"
        
        # 写入初始文本
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(initial_text)
        
        # 显示用户友好的提示
        print("\n" + "📝" * 25)
        print("🍎 TextEdit 多行文本编辑器")
        print("📝" * 25)
        print(f"📄 原始文本:\n{initial_text}")
        print("\n" + "📝" * 25)
        print("⏳ TextEdit 正在打开...")
        print("💡 请在 TextEdit 中编辑文本:")
        print("   • 支持多行编辑")
        print("   • 编辑完成后请按 Cmd+S 保存")
        print("   • 然后按 Cmd+Q 关闭 TextEdit")
        print("   • TextEdit 关闭后会自动继续")
        print("📝" * 25)
        
        # 使用 -W 参数等待TextEdit关闭
        result = subprocess.run(['open', '-W', '-a', 'TextEdit', temp_file], 
                              timeout=300)  # 5分钟超时
        
        # TextEdit关闭后，读取编辑后的内容
        try:
            with open(temp_file, 'r', encoding='utf-8') as f:
                edited_text = f.read().strip()
        except Exception as e:
            logger.error(f"读取文件失败: {e}")
            edited_text = initial_text
        
        # 检查是否有变化
        if edited_text == initial_text:
            print("📝 文本未发生变化")
        else:
            print(f"📝 编辑后文本:\n{edited_text}")
        
        # 复制到剪贴板
        pyperclip.copy(edited_text)
        print(f"\n✅ 已复制到剪贴板！")
        logger.info(f"✅ 文本已复制到剪贴板: {edited_text[:50]}{'...' if len(edited_text) > 50 else ''}")
        
        # 删除临时文件
        try:
            os.unlink(temp_file)
        except:
            pass
        
        return 'confirm'
        
    except subprocess.TimeoutExpired:
        logger.error("TextEdit 超时未关闭")
        print("⏰ TextEdit 使用超时，请手动关闭")
        return 'timeout'
    except Exception as e:
        logger.error(f"TextEdit 编辑器错误: {e}")
        print(f"❌ TextEdit 启动失败: {e}")
        return 'error'


def show_applescript_dialog(initial_text):
    """使用AppleScript显示编辑对话框"""
    logger.info("🍎 使用 AppleScript 对话框")
    
    try:
        # 创建AppleScript
        applescript = f'''
        tell application "System Events"
            activate
            set userText to text returned of (display dialog "编辑识别结果:" default answer "{initial_text}" with title "VibeScribe - 文本编辑" buttons {{"取消", "确定"}} default button "确定")
            return userText
        end tell
        '''
        
        # 执行AppleScript
        result = subprocess.run(['osascript', '-e', applescript], 
                              capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            edited_text = result.stdout.strip()
            # 复制到剪贴板
            pyperclip.copy(edited_text)
            logger.info(f"✅ 已复制到剪贴板: {edited_text}")
            return 'confirm'
        else:
            logger.info("❌ 用户取消了编辑")
            return 'cancel'
            
    except Exception as e:
        logger.error(f"AppleScript对话框错误: {e}")
        return 'error'


def show_terminal_editor(initial_text):
    """使用终端编辑器 (vim/nano)"""
    logger.info("💻 使用终端编辑器")
    
    try:
        # 创建临时文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(initial_text)
            temp_file = f.name
        
        print("\n" + "="*60)
        print("💻 终端文本编辑器")
        print("="*60)
        print("选择编辑器：")
        print("1. nano (简单易用)")
        print("2. vim (高级)")
        print("3. 取消")
        
        choice = input("\n请选择 (1-3) [默认: 1]: ").strip() or '1'
        
        if choice == '3':
            return 'cancel'
        
        editor = 'nano' if choice == '1' else 'vim'
        
        print(f"\n正在打开 {editor}...")
        if editor == 'nano':
            print("提示: Ctrl+X 退出并保存")
        else:
            print("提示: 按 i 进入编辑模式，:wq 保存退出")
        
        # 打开编辑器
        subprocess.run([editor, temp_file])
        
        # 读取编辑后的内容
        try:
            with open(temp_file, 'r', encoding='utf-8') as f:
                edited_text = f.read().strip()
        except Exception as e:
            logger.error(f"读取文件失败: {e}")
            edited_text = initial_text
        
        # 复制到剪贴板
        pyperclip.copy(edited_text)
        logger.info(f"✅ 已复制到剪贴板: {edited_text}")
        
        # 删除临时文件
        try:
            os.unlink(temp_file)
        except:
            pass
        
        return 'confirm'
        
    except Exception as e:
        logger.error(f"终端编辑器错误: {e}")
        return 'error'