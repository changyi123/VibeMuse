#!/usr/bin/env python3

import tkinter as tk
from tkinter import messagebox
import pyperclip
import threading
import time
import queue
import os
from utils.logger import setup_logger

logger = setup_logger(__name__)

class TextEditor:
    def __init__(self):
        self.result = None
        self.root = None
        self.result_queue = queue.Queue()
    
    def show_edit_dialog(self, initial_text):
        """显示文本编辑对话框"""
        self.result = None
        
        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("VibeScribe - 编辑识别结果")
        self.root.geometry("600x400")
        self.root.resizable(True, True)
        
        # 设置窗口图标和样式
        self.root.configure(bg='#f0f0f0')
        
        # 居中显示窗口
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.root.winfo_screenheight() // 2) - (400 // 2)
        self.root.geometry(f"600x400+{x}+{y}")
        
        # 使窗口置于最前面 (macOS特殊处理)
        self.root.attributes('-topmost', True)
        self.root.lift()
        self.root.focus_force()
        
        # macOS特殊处理：确保窗口可见
        try:
            import platform
            if platform.system() == 'Darwin':  # macOS
                # 尝试激活应用程序
                try:
                    import subprocess
                    # 尝试激活当前Python进程
                    subprocess.run(['osascript', '-e', 
                                  'tell application "System Events" to set frontmost of first process whose unix id is {} to true'.format(
                                      os.getpid())], 
                                 timeout=2, capture_output=True, check=False)
                except Exception as e:
                    logger.debug(f"激活窗口失败: {e}")
        except Exception as e:
            logger.debug(f"窗口激活处理失败: {e}")
        
        # 标题标签
        title_label = tk.Label(
            self.root, 
            text="📝 编辑识别结果", 
            font=("Arial", 14, "bold"),
            bg='#f0f0f0',
            fg='#333333'
        )
        title_label.pack(pady=(10, 5))
        
        # 提示标签
        hint_label = tk.Label(
            self.root,
            text="您可以编辑下方的文本，完成后点击确定复制到剪贴板",
            font=("Arial", 10),
            bg='#f0f0f0',
            fg='#666666'
        )
        hint_label.pack(pady=(0, 10))
        
        # 创建文本框框架
        text_frame = tk.Frame(self.root, bg='#f0f0f0')
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        
        # 创建文本框和滚动条
        self.text_widget = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Arial", 12),
            bg='#ffffff',
            fg='#333333',
            relief='solid',
            borderwidth=1,
            padx=10,
            pady=10
        )
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.text_widget.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.text_widget.yview)
        
        # 插入初始文本
        self.text_widget.insert('1.0', initial_text)
        self.text_widget.tag_add('sel', '1.0', tk.END)  # 选中所有文本
        self.text_widget.focus_set()  # 设置焦点到文本框
        
        # 按钮框架
        button_frame = tk.Frame(self.root, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        # 取消按钮
        cancel_button = tk.Button(
            button_frame,
            text="取消",
            command=self.on_cancel,
            font=("Arial", 11),
            bg='#e0e0e0',
            fg='#666666',
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2'
        )
        cancel_button.pack(side=tk.LEFT)
        
        # 确定按钮
        confirm_button = tk.Button(
            button_frame,
            text="确定 (复制到剪贴板)",
            command=self.on_confirm,
            font=("Arial", 11, "bold"),
            bg='#007acc',
            fg='white',
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2'
        )
        confirm_button.pack(side=tk.RIGHT)
        
        # 绑定键盘事件
        self.root.bind('<Command-Return>', lambda e: self.on_confirm())  # Cmd+Enter
        self.root.bind('<Control-Return>', lambda e: self.on_confirm())  # Ctrl+Enter
        self.root.bind('<Escape>', lambda e: self.on_cancel())  # ESC
        
        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_cancel)
        
        # 状态栏
        status_frame = tk.Frame(self.root, bg='#e8e8e8', relief='sunken')
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        status_label = tk.Label(
            status_frame,
            text="💡 快捷键: Cmd+Enter 确定 | ESC 取消",
            font=("Arial", 9),
            bg='#e8e8e8',
            fg='#888888'
        )
        status_label.pack(pady=3)
        
        # 运行主循环
        try:
            self.root.mainloop()
        except Exception as e:
            logger.error(f"编辑对话框错误: {e}")
            self.result = 'cancel'
        
        return self.result
    
    def on_confirm(self):
        """确定按钮点击事件"""
        try:
            # 获取编辑后的文本
            edited_text = self.text_widget.get('1.0', tk.END).strip()
            
            if not edited_text:
                messagebox.showwarning("警告", "文本不能为空！")
                return
            
            # 复制到剪贴板
            pyperclip.copy(edited_text)
            logger.info(f"📋 已复制到剪贴板: {edited_text}")
            
            # 显示成功提示（短暂显示）
            self.show_success_message("已复制到剪贴板！")
            
            self.result = 'confirm'
            self.root.quit()
            self.root.destroy()
            
        except Exception as e:
            logger.error(f"复制到剪贴板失败: {e}")
            messagebox.showerror("错误", f"复制失败: {e}")
    
    def on_cancel(self):
        """取消按钮点击事件"""
        self.result = 'cancel'
        self.root.quit()
        self.root.destroy()
    
    def show_success_message(self, message):
        """显示成功消息（短暂显示）"""
        try:
            # 创建一个临时的成功提示窗口
            success_window = tk.Toplevel()
            success_window.title("成功")
            success_window.geometry("250x80")
            success_window.configure(bg='#d4edda')
            success_window.attributes('-topmost', True)
            success_window.resizable(False, False)
            
            # 计算居中位置
            success_window.update_idletasks()
            x = (success_window.winfo_screenwidth() // 2) - (250 // 2)
            y = (success_window.winfo_screenheight() // 2) - (80 // 2)
            success_window.geometry(f"250x80+{x}+{y}")
            
            # 成功消息
            success_label = tk.Label(
                success_window,
                text=f"✅ {message}",
                font=("Arial", 11),
                bg='#d4edda',
                fg='#155724'
            )
            success_label.pack(expand=True)
            
            # 2秒后自动关闭
            def close_success():
                time.sleep(2)
                if success_window.winfo_exists():
                    success_window.destroy()
            
            threading.Thread(target=close_success, daemon=True).start()
            
        except Exception as e:
            logger.warning(f"显示成功消息失败: {e}")


def show_text_editor(initial_text):
    """显示文本编辑器的便捷函数"""
    logger.info(f"🖊️ 启动编辑器，初始文本: {initial_text}")
    
    # 在macOS上优先使用原生方法
    try:
        import platform
        if platform.system() == 'Darwin':  # macOS
            logger.info("🍎 检测到 macOS，使用多行文本编辑器")
            
            # 询问用户是否需要高级编辑选项（仅在交互模式下）
            try:
                if len(initial_text) > 100 or '\n' in initial_text:
                    print("📝 检测到长文本或多行文本")
                    use_advanced = input("是否使用高级编辑器选择？ (y/n) [默认: n]: ").strip().lower()
                    if use_advanced in ['y', 'yes']:
                        try:
                            from core.advanced_text_editor import show_advanced_text_editor
                            return show_advanced_text_editor(initial_text)
                        except Exception as e:
                            logger.warning(f"高级编辑器失败: {e}")
            except (EOFError, KeyboardInterrupt):
                logger.debug("非交互模式或用户中断，使用默认编辑器")
            
            # 默认使用TextEdit（支持多行编辑）
            try:
                from core.text_editor_macos import show_macos_text_editor
                return show_macos_text_editor(initial_text)
            except Exception as e:
                logger.warning(f"TextEdit方法失败: {e}")
            
            # 如果TextEdit失败，提供高级选项
            try:
                print("🔧 TextEdit失败，提供其他编辑选项")
                from core.advanced_text_editor import show_advanced_text_editor
                return show_advanced_text_editor(initial_text)
            except Exception as e:
                logger.warning(f"高级编辑器失败: {e}")
    
    except Exception as e:
        logger.warning(f"macOS原生方法检查失败: {e}")
    
    # 回退到tkinter GUI
    print("\n" + "🖊️" * 20)
    print("📝 编辑窗口即将打开，请查看您的屏幕！")
    print("如果窗口没有出现在前台，请检查Dock或按Cmd+Tab切换")
    print("🖊️" * 20)
    
    try:
        # 确保tkinter可用
        import tkinter as tk
        
        # 直接在当前线程运行
        editor = TextEditor()
        result = editor.show_edit_dialog(initial_text)
        logger.info(f"🖊️ 编辑器返回结果: {result}")
        return result
    except Exception as e:
        logger.error(f"编辑器错误: {e}")
        import traceback
        logger.error(f"详细错误: {traceback.format_exc()}")
        
        # 最后回退到终端输入
        logger.info("📝 所有GUI方法失败，使用终端输入模式")
        return fallback_terminal_editor(initial_text)


def fallback_terminal_editor(initial_text):
    """终端回退编辑器"""
    print("\n" + "="*60)
    print("📝 文本编辑模式 (终端版)")
    print("="*60)
    print(f"\n原始识别结果:\n{initial_text}")
    print("\n请编辑上方文本 (直接按回车使用原文本):")
    
    try:
        edited_text = input("编辑后的文本: ").strip()
        
        if not edited_text:
            # 用户没输入，使用原文本
            edited_text = initial_text
        
        # 复制到剪贴板
        pyperclip.copy(edited_text)
        print(f"✅ 已复制到剪贴板: {edited_text}")
        return 'confirm'
        
    except KeyboardInterrupt:
        print("\n❌ 用户取消编辑")
        return 'cancel'
    except Exception as e:
        logger.error(f"终端编辑器错误: {e}")
        return 'error'


# 测试代码
if __name__ == "__main__":
    # 测试编辑器
    test_text = "这是一个测试文本，您可以编辑它。"
    result = show_text_editor(test_text)
    print(f"用户操作结果: {result}")