#!/usr/bin/env python3

import tempfile
import subprocess
import os
import sys
import pyperclip
from utils.logger import setup_logger

logger = setup_logger(__name__)

class TerminalTextEditor:
    def __init__(self):
        self.result = None
        
    def show_editor(self, initial_text):
        """显示基于终端的文本编辑器"""
        logger.info("💻 启动终端文本编辑器")
        
        print("\n" + "📝" * 50)
        print("🎙️ VibeScribe 智能文本编辑器 (终端版)")
        print("📝" * 50)
        
        # 显示原始文本
        print(f"\n📄 原始识别结果:")
        print("-" * 40)
        print(initial_text)
        print("-" * 40)
        
        # 显示编辑选项
        print(f"\n🔧 编辑选项:")
        print("1. 💻 使用外部编辑器 (推荐)")
        print("2. 📝 终端多行输入")
        print("3. ✏️  单行快速编辑")
        print("4. ✅ 直接使用原文本")
        print("5. ❌ 取消")
        
        try:
            while True:
                choice = input(f"\n请选择 (1-5) [默认: 1]: ").strip() or "1"
                
                if choice == "1":
                    return self._external_editor(initial_text)
                elif choice == "2":
                    return self._multiline_input(initial_text)
                elif choice == "3":
                    return self._single_line_edit(initial_text)
                elif choice == "4":
                    return self._use_original(initial_text)
                elif choice == "5":
                    return self._cancel()
                else:
                    print("❌ 无效选择，请输入 1-5")
        except (EOFError, KeyboardInterrupt):
            # 非交互模式或用户中断，使用默认选择
            logger.info("非交互模式，使用默认编辑选项")
            return self._use_original(initial_text)
    
    def _external_editor(self, initial_text):
        """使用外部编辑器"""
        print("\n🔧 选择外部编辑器:")
        print("1. 📝 nano (简单易用)")
        print("2. ⚡ vim (高级用户)")
        print("3. 🆚 VS Code (如果已安装)")
        print("4. 📄 TextEdit (macOS)")
        print("5. 🔙 返回上级菜单")
        
        try:
            while True:
                editor_choice = input("\n请选择编辑器 (1-5) [默认: 1]: ").strip() or "1"
                
                if editor_choice == "1":
                    return self._use_nano(initial_text)
                elif editor_choice == "2":
                    return self._use_vim(initial_text)
                elif editor_choice == "3":
                    return self._use_vscode(initial_text)
                elif editor_choice == "4":
                    return self._use_textedit(initial_text)
                elif editor_choice == "5":
                    return self.show_editor(initial_text)
                else:
                    print("❌ 无效选择，请输入 1-5")
        except (EOFError, KeyboardInterrupt):
            # 非交互模式，使用默认编辑器
            return self._use_nano(initial_text)
    
    def _use_nano(self, initial_text):
        """使用nano编辑器"""
        try:
            temp_file = self._create_temp_file(initial_text)
            
            print("\n💻 启动 nano 编辑器...")
            print("💡 nano 使用说明:")
            print("   • 直接编辑文本内容")
            print("   • Ctrl+O 然后回车 保存")
            print("   • Ctrl+X 退出")
            print("   • Ctrl+G 查看完整帮助")
            
            input("\n按回车键打开 nano...")
            
            # 清屏并启动nano
            os.system('clear')
            result = subprocess.run(['nano', temp_file])
            
            if result.returncode == 0:
                edited_text = self._read_temp_file(temp_file)
                return self._finish_editing(edited_text, initial_text, "nano")
            else:
                print("❌ nano 启动失败")
                return 'error'
                
        except Exception as e:
            logger.error(f"nano编辑失败: {e}")
            return 'error'
    
    def _use_vim(self, initial_text):
        """使用vim编辑器"""
        try:
            temp_file = self._create_temp_file(initial_text)
            
            print("\n⚡ 启动 vim 编辑器...")
            print("💡 vim 基本操作:")
            print("   • i 进入插入模式 (开始编辑)")
            print("   • ESC 退出插入模式")
            print("   • :w 保存文件")
            print("   • :wq 保存并退出")
            print("   • :q! 不保存强制退出")
            
            input("\n按回车键打开 vim...")
            
            # 清屏并启动vim
            os.system('clear')
            result = subprocess.run(['vim', temp_file])
            
            if result.returncode == 0:
                edited_text = self._read_temp_file(temp_file)
                return self._finish_editing(edited_text, initial_text, "vim")
            else:
                print("❌ vim 启动失败")
                return 'error'
                
        except Exception as e:
            logger.error(f"vim编辑失败: {e}")
            return 'error'
    
    def _use_vscode(self, initial_text):
        """使用VS Code编辑器"""
        try:
            temp_file = self._create_temp_file(initial_text)
            
            print("\n🆚 启动 VS Code 编辑器...")
            print("💡 VS Code 使用说明:")
            print("   • VS Code 将在新窗口中打开")
            print("   • 编辑完成后保存文件 (Cmd+S)")
            print("   • 关闭文件或VS Code")
            print("   • 回到终端继续")
            
            input("\n按回车键打开 VS Code...")
            
            # 尝试使用VS Code打开，等待编辑完成
            result = subprocess.run(['code', '--wait', temp_file])
            
            if result.returncode == 0:
                edited_text = self._read_temp_file(temp_file)
                return self._finish_editing(edited_text, initial_text, "VS Code")
            else:
                print("❌ VS Code 未找到，请先安装或选择其他编辑器")
                return self._external_editor(initial_text)
                
        except FileNotFoundError:
            print("❌ VS Code 未安装，请选择其他编辑器")
            return self._external_editor(initial_text)
        except Exception as e:
            logger.error(f"VS Code编辑失败: {e}")
            return 'error'
    
    def _use_textedit(self, initial_text):
        """使用TextEdit编辑器"""
        try:
            temp_file = self._create_temp_file(initial_text)
            
            print("\n📄 启动 TextEdit 编辑器...")
            print("💡 TextEdit 使用说明:")
            print("   • TextEdit 将自动打开文件")
            print("   • 在 TextEdit 中编辑文本")
            print("   • 保存文件 (Cmd+S)")
            print("   • 关闭 TextEdit")
            print("   • 回到终端按回车继续")
            
            # 使用open命令打开TextEdit，但不等待
            subprocess.Popen(['open', '-a', 'TextEdit', temp_file])
            
            input("\n✅ TextEdit 已启动，编辑完成并保存后按回车继续...")
            
            edited_text = self._read_temp_file(temp_file)
            return self._finish_editing(edited_text, initial_text, "TextEdit")
                
        except Exception as e:
            logger.error(f"TextEdit编辑失败: {e}")
            return 'error'
    
    def _multiline_input(self, initial_text):
        """终端多行输入"""
        print("\n📝 多行文本输入模式")
        print("=" * 50)
        print("💡 输入说明:")
        print("   • 支持多行输入")
        print("   • 每行输入后按回车")
        print("   • 输入 'END' 单独一行结束编辑")
        print("   • 输入 'CANCEL' 取消编辑")
        print("   • 或按 Ctrl+D 结束输入")
        print("=" * 50)
        print(f"原始文本: {initial_text}")
        print("=" * 50)
        print("开始输入新内容:")
        
        lines = []
        line_num = 1
        
        try:
            while True:
                try:
                    line = input(f"{line_num:3d}│ ")
                    
                    if line.strip() == 'END':
                        break
                    elif line.strip() == 'CANCEL':
                        return self._cancel()
                    
                    lines.append(line)
                    line_num += 1
                    
                except EOFError:  # Ctrl+D
                    break
        except KeyboardInterrupt:
            print("\n❌ 输入被中断")
            return 'cancel'
        
        if not lines:
            print("\n📝 未输入任何内容，使用原文本")
            edited_text = initial_text
        else:
            edited_text = '\n'.join(lines)
        
        return self._finish_editing(edited_text, initial_text, "终端输入")
    
    def _single_line_edit(self, initial_text):
        """单行快速编辑"""
        print("\n✏️  单行快速编辑模式")
        print("=" * 50)
        print(f"原始文本: {initial_text}")
        print("=" * 50)
        print("💡 在下方输入新文本，直接按回车使用原文本:")
        
        try:
            edited_text = input("编辑内容: ").strip()
            
            if not edited_text:
                edited_text = initial_text
                print("✅ 使用原文本")
            
            return self._finish_editing(edited_text, initial_text, "单行编辑")
            
        except KeyboardInterrupt:
            print("\n❌ 编辑被中断")
            return 'cancel'
    
    def _use_original(self, initial_text):
        """直接使用原文本"""
        print("\n✅ 使用原文本，不做修改")
        return self._finish_editing(initial_text, initial_text, "保持原文")
    
    def _cancel(self):
        """取消编辑"""
        print("\n❌ 取消编辑")
        return 'cancel'
    
    def _create_temp_file(self, content):
        """创建临时文件"""
        import time
        timestamp = int(time.time())
        temp_file = f"/tmp/vibescribe_edit_{timestamp}.txt"
        
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return temp_file
    
    def _read_temp_file(self, temp_file):
        """读取临时文件"""
        try:
            with open(temp_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 清理临时文件
            os.unlink(temp_file)
            return content.strip()
            
        except Exception as e:
            logger.error(f"读取临时文件失败: {e}")
            return ""
    
    def _finish_editing(self, edited_text, original_text, method):
        """完成编辑"""
        print("\n" + "🎉" * 50)
        print(f"📝 使用 {method} 编辑完成")
        print("🎉" * 50)
        
        # 显示编辑结果
        if edited_text == original_text:
            print("📝 文本未发生变化")
        else:
            print("📝 编辑后的文本:")
            print("-" * 40)
            print(edited_text)
            print("-" * 40)
        
        # 确认操作
        print("\n🔧 选择操作:")
        print("1. ✅ 确定并复制到剪贴板")
        print("2. 📋 仅复制到剪贴板 (不退出)")
        print("3. 🔄 重新编辑")
        print("4. ❌ 取消")
        
        while True:
            action = input("\n请选择 (1-4) [默认: 1]: ").strip() or "1"
            
            if action == "1":
                pyperclip.copy(edited_text)
                print(f"\n✅ 文本已复制到剪贴板！")
                print(f"📊 统计: {len(edited_text)} 字符, {len(edited_text.split())} 单词")
                logger.info(f"✅ 文本编辑完成并复制: {edited_text[:50]}{'...' if len(edited_text) > 50 else ''}")
                return 'confirm'
                
            elif action == "2":
                pyperclip.copy(edited_text)
                print(f"\n📋 文本已复制到剪贴板")
                print("💡 您可以继续编辑或选择其他操作")
                # 继续循环，不退出
                
            elif action == "3":
                return self.show_editor(original_text)
                
            elif action == "4":
                return 'cancel'
                
            else:
                print("❌ 无效选择，请输入 1-4")


def show_terminal_editor(initial_text):
    """显示终端编辑器的便捷函数"""
    logger.info(f"💻 启动终端文本编辑器")
    
    # 检查是否为交互模式
    if not sys.stdin.isatty():
        logger.info("非交互模式，直接使用原文本")
        print("\n📝 检测到非交互模式，直接使用原文本")
        pyperclip.copy(initial_text)
        print("✅ 文本已复制到剪贴板")
        return 'confirm'
    
    try:
        editor = TerminalTextEditor()
        result = editor.show_editor(initial_text)
        logger.info(f"💻 终端编辑器返回结果: {result}")
        return result
    except Exception as e:
        logger.error(f"终端编辑器错误: {e}")
        import traceback
        logger.error(f"详细错误: {traceback.format_exc()}")
        return 'error'


# 测试代码
if __name__ == "__main__":
    test_text = """这是一个测试文本。
    
可以测试多行编辑功能，
以及各种编辑器的集成。

编辑完成后会复制到剪贴板。"""
    
    result = show_terminal_editor(test_text)
    print(f"\n最终结果: {result}")