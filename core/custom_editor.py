#!/usr/bin/env python3

import tkinter as tk
from tkinter import ttk, messagebox, font
import pyperclip
import threading
import time
import os
from utils.logger import setup_logger

logger = setup_logger(__name__)

class CustomTextEditor:
    def __init__(self):
        self.result = None
        self.root = None
        self.text_widget = None
        self.status_var = None
        self.word_count_var = None
        self.original_text = ""
        self.is_modified = False
        
    def show_editor(self, initial_text, title="VibeScribe - 智能文本编辑器"):
        """显示自定义编辑器"""
        self.original_text = initial_text
        self.result = None
        
        # 创建主窗口
        self.root = tk.Tk()
        self.root.title(title)
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # 设置应用图标和样式
        self.root.configure(bg='#f8f9fa')
        
        # 创建样式
        style = ttk.Style()
        style.theme_use('aqua' if os.name == 'posix' else 'clam')
        
        # 创建界面
        self._create_interface()
        
        # 居中显示窗口
        self._center_window()
        
        # 确保窗口置前（在界面创建后）
        self._bring_to_front()
        
        # 插入初始文本
        self.text_widget.insert('1.0', initial_text)
        self.text_widget.mark_set('insert', '1.0')  # 光标设置到开始
        self.text_widget.focus_set()
        
        # 绑定事件
        self._bind_events()
        
        # 更新状态
        self._update_status()
        
        # 运行主循环
        try:
            self.root.mainloop()
        except Exception as e:
            logger.error(f"编辑器错误: {e}")
            self.result = 'error'
        
        return self.result
    
    def _center_window(self):
        """将窗口居中显示"""
        self.root.update_idletasks()
        width = 800
        height = 600
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def _bring_to_front(self):
        """将窗口置于前台"""
        # 更强的窗口显示方法
        self.root.withdraw()  # 先隐藏
        self.root.update()    # 更新
        self.root.deiconify()  # 再显示
        
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.focus_force()
        
        # 使用after确保窗口完全创建后再操作
        def finalize_window():
            self.root.attributes('-topmost', False)
            self.root.focus_force()
            
            # macOS特殊处理
            try:
                import platform
                if platform.system() == 'Darwin':
                    import subprocess
                    
                    # 强制激活Python进程
                    subprocess.run(['osascript', '-e', 
                                  f'tell application "System Events" to set frontmost of first process whose unix id is {os.getpid()} to true'], 
                                 timeout=3, capture_output=True, check=False)
                    
                    # 发送通知
                    subprocess.run([
                        'osascript', '-e',
                        'display notification "✨ 编辑器已打开，请查看窗口" with title "VibeScribe" sound name "Ping"'
                    ], timeout=1, capture_output=True, check=False)
            except:
                pass
            
            # 发出提示音
            try:
                self.root.bell()
            except:
                pass
        
        # 延迟执行，确保窗口已完全创建
        self.root.after(100, finalize_window)
        
        # 强制更新所有待处理事件
        self.root.update_idletasks()
        self.root.update()
    
    def _create_interface(self):
        """创建用户界面"""
        # 顶部工具栏
        self._create_toolbar()
        
        # 主编辑区域
        self._create_editor_area()
        
        # 底部按钮区域
        self._create_button_area()
        
        # 状态栏
        self._create_status_bar()
    
    def _create_toolbar(self):
        """创建工具栏"""
        toolbar_frame = tk.Frame(self.root, bg='#e9ecef', relief='flat', bd=1)
        toolbar_frame.pack(fill=tk.X, padx=0, pady=0)
        
        # 标题区域
        title_frame = tk.Frame(toolbar_frame, bg='#e9ecef')
        title_frame.pack(fill=tk.X, padx=10, pady=8)
        
        # 主标题
        title_label = tk.Label(
            title_frame,
            text="🎙️ VibeScribe 智能文本编辑器",
            font=('SF Pro Display', 16, 'bold') if os.name == 'posix' else ('Segoe UI', 16, 'bold'),
            bg='#e9ecef',
            fg='#2c3e50'
        )
        title_label.pack(side=tk.LEFT)
        
        # 工具按钮区域（为将来扩展准备）
        tools_frame = tk.Frame(title_frame, bg='#e9ecef')
        tools_frame.pack(side=tk.RIGHT)
        
        # 示例：AI增强按钮（将来可以扩展）
        self.ai_enhance_btn = tk.Button(
            tools_frame,
            text="✨ AI增强",
            command=self._ai_enhance_placeholder,
            font=('SF Pro Text', 10, 'bold') if os.name == 'posix' else ('Segoe UI', 10, 'bold'),
            bg='#000000',  # 黑色背景
            fg='#ffffff',  # 白色字体
            activebackground='#333333',
            activeforeground='#ffffff',
            relief='raised',
            bd=2,
            padx=12,
            pady=4,
            cursor='hand2',
            state='disabled'  # 暂时禁用
        )
        self.ai_enhance_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        # 格式化按钮
        format_btn = tk.Button(
            tools_frame,
            text="📝 格式化",
            command=self._format_text,
            font=('SF Pro Text', 10, 'bold') if os.name == 'posix' else ('Segoe UI', 10, 'bold'),
            bg='#000000',  # 黑色背景
            fg='#ffffff',  # 白色字体
            activebackground='#333333',
            activeforeground='#ffffff',
            relief='raised',
            bd=2,
            padx=12,
            pady=4,
            cursor='hand2'
        )
        format_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        # 清空按钮
        clear_btn = tk.Button(
            tools_frame,
            text="🗑️ 清空",
            command=self._clear_text,
            font=('SF Pro Text', 10, 'bold') if os.name == 'posix' else ('Segoe UI', 10, 'bold'),
            bg='#000000',  # 黑色背景
            fg='#ffffff',  # 白色字体
            activebackground='#333333',
            activeforeground='#ffffff',
            relief='raised',
            bd=2,
            padx=12,
            pady=4,
            cursor='hand2'
        )
        clear_btn.pack(side=tk.RIGHT, padx=(5, 0))
    
    def _create_editor_area(self):
        """创建编辑区域"""
        # 编辑器框架
        editor_frame = tk.Frame(self.root, bg='#f8f9fa')
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 0))
        
        # 提示标签
        hint_label = tk.Label(
            editor_frame,
            text="💡 在下方编辑您的文本内容，支持多行输入和格式化",
            font=('SF Pro Text', 11) if os.name == 'posix' else ('Segoe UI', 11),
            bg='#f8f9fa',
            fg='#6c757d'
        )
        hint_label.pack(anchor='w', pady=(0, 8))
        
        # 文本编辑器容器
        text_container = tk.Frame(editor_frame, relief='solid', bd=1, bg='#ffffff')
        text_container.pack(fill=tk.BOTH, expand=True)
        
        # 创建文本编辑器和滚动条
        self.text_widget = tk.Text(
            text_container,
            wrap=tk.WORD,
            font=('SF Mono', 12) if os.name == 'posix' else ('Consolas', 12),
            bg='#ffffff',
            fg='#2c3e50',
            selectbackground='#3498db',
            selectforeground='white',
            insertbackground='#2c3e50',
            relief='flat',
            bd=0,
            padx=15,
            pady=15,
            spacing1=2,
            spacing2=1,
            spacing3=2
        )
        
        # 垂直滚动条
        v_scrollbar = ttk.Scrollbar(text_container, orient=tk.VERTICAL, command=self.text_widget.yview)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.text_widget.config(yscrollcommand=v_scrollbar.set)
    
    def _create_button_area(self):
        """创建按钮区域"""
        button_frame = tk.Frame(self.root, bg='#f8f9fa')
        button_frame.pack(fill=tk.X, padx=15, pady=15)
        
        # 左侧按钮
        left_buttons = tk.Frame(button_frame, bg='#f8f9fa')
        left_buttons.pack(side=tk.LEFT)
        
        # 取消按钮
        cancel_btn = tk.Button(
            left_buttons,
            text="❌ 取消",
            command=self._on_cancel,
            font=('SF Pro Text', 12, 'bold') if os.name == 'posix' else ('Segoe UI', 12, 'bold'),
            bg='#ffffff',  # 白色背景
            fg='#000000',  # 黑色文字
            activebackground='#f0f0f0',
            activeforeground='#000000',
            relief='raised',
            bd=3,
            padx=20,
            pady=10,
            cursor='hand2'
        )
        cancel_btn.pack(side=tk.LEFT)
        
        # 右侧按钮
        right_buttons = tk.Frame(button_frame, bg='#f8f9fa')
        right_buttons.pack(side=tk.RIGHT)
        
        # 确定并复制按钮
        confirm_copy_btn = tk.Button(
            right_buttons,
            text="📋 确定并复制",
            command=self._on_confirm_copy,
            font=('SF Pro Text', 12, 'bold') if os.name == 'posix' else ('Segoe UI', 12, 'bold'),
            bg='#ffffff',  # 白色背景
            fg='#000000',  # 黑色文字
            activebackground='#f0f0f0',
            activeforeground='#000000',
            relief='raised',
            bd=3,
            padx=25,
            pady=10,
            cursor='hand2'
        )
        confirm_copy_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # 确定并自动输入按钮
        confirm_input_btn = tk.Button(
            right_buttons,
            text="⌨️ 确定并自动输入",
            command=self._on_confirm_input,
            font=('SF Pro Text', 12, 'bold') if os.name == 'posix' else ('Segoe UI', 12, 'bold'),
            bg='#ffffff',  # 白色背景
            fg='#000000',  # 黑色文字
            activebackground='#f0f0f0',
            activeforeground='#000000',
            relief='raised',
            bd=3,
            padx=25,
            pady=10,
            cursor='hand2'
        )
        confirm_input_btn.pack(side=tk.RIGHT, padx=(10, 0))
    
    def _create_status_bar(self):
        """创建状态栏"""
        status_frame = tk.Frame(self.root, bg='#e9ecef', relief='sunken', bd=1)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        # 状态信息
        self.status_var = tk.StringVar()
        self.status_var.set("准备就绪")
        
        status_label = tk.Label(
            status_frame,
            textvariable=self.status_var,
            font=('SF Pro Text', 10) if os.name == 'posix' else ('Segoe UI', 10),
            bg='#e9ecef',
            fg='#495057',
            anchor='w'
        )
        status_label.pack(side=tk.LEFT, padx=10, pady=3)
        
        # 字数统计
        self.word_count_var = tk.StringVar()
        word_count_label = tk.Label(
            status_frame,
            textvariable=self.word_count_var,
            font=('SF Pro Text', 10) if os.name == 'posix' else ('Segoe UI', 10),
            bg='#e9ecef',
            fg='#495057',
            anchor='e'
        )
        word_count_label.pack(side=tk.RIGHT, padx=10, pady=3)
        
        # 快捷键提示
        shortcut_label = tk.Label(
            status_frame,
            text="💡 快捷键: Cmd+Enter自动输入 | Cmd+C复制 | Esc取消",
            font=('SF Pro Text', 10) if os.name == 'posix' else ('Segoe UI', 10),
            bg='#e9ecef',
            fg='#6c757d'
        )
        shortcut_label.pack(side=tk.RIGHT, padx=20, pady=3)
    
    def _bind_events(self):
        """绑定事件"""
        # 快捷键
        self.root.bind('<Command-Return>', lambda e: self._on_confirm_input())
        self.root.bind('<Control-Return>', lambda e: self._on_confirm_input())
        self.root.bind('<Command-c>', lambda e: self._on_confirm_copy())
        self.root.bind('<Control-c>', lambda e: self._on_confirm_copy())
        self.root.bind('<Escape>', lambda e: self._on_cancel())
        
        # 文本变化事件
        self.text_widget.bind('<KeyRelease>', self._on_text_change)
        self.text_widget.bind('<Button-1>', self._on_text_change)
        
        # 窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self._on_cancel)
        
        # 焦点事件
        self.text_widget.bind('<FocusIn>', lambda e: self.status_var.set("正在编辑..."))
    
    def _on_text_change(self, event=None):
        """文本变化时的回调"""
        self._update_status()
        
        # 检查是否有修改
        current_text = self.text_widget.get('1.0', tk.END).rstrip('\n')
        self.is_modified = current_text != self.original_text
        
        if self.is_modified:
            self.root.title("VibeScribe - 智能文本编辑器 *")
        else:
            self.root.title("VibeScribe - 智能文本编辑器")
    
    def _update_status(self):
        """更新状态栏"""
        text = self.text_widget.get('1.0', tk.END)
        char_count = len(text) - 1  # 减去末尾的换行符
        word_count = len(text.split())
        line_count = int(self.text_widget.index(tk.END).split('.')[0]) - 1
        
        self.word_count_var.set(f"字符: {char_count} | 单词: {word_count} | 行数: {line_count}")
    
    def _ai_enhance_placeholder(self):
        """AI增强占位符方法（将来扩展用）"""
        messagebox.showinfo("功能预告", "AI增强功能正在开发中，敬请期待！")
    
    def _format_text(self):
        """格式化文本"""
        text = self.text_widget.get('1.0', tk.END).strip()
        
        # 简单的格式化：去除多余空行，统一标点
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            line = line.strip()
            if line:  # 非空行
                formatted_lines.append(line)
        
        formatted_text = '\n'.join(formatted_lines)
        
        self.text_widget.delete('1.0', tk.END)
        self.text_widget.insert('1.0', formatted_text)
        self.status_var.set("文本已格式化")
        self.root.after(2000, lambda: self.status_var.set("准备就绪"))
    
    def _clear_text(self):
        """清空文本"""
        if messagebox.askyesno("确认清空", "确定要清空所有文本内容吗？"):
            self.text_widget.delete('1.0', tk.END)
            self.status_var.set("文本已清空")
            self.root.after(2000, lambda: self.status_var.set("准备就绪"))
    
    def _on_confirm_copy(self):
        """确定并复制按钮回调"""
        text = self.text_widget.get('1.0', tk.END).strip()
        
        if not text:
            messagebox.showwarning("警告", "文本不能为空！")
            return
        
        # 复制到剪贴板
        pyperclip.copy(text)
        logger.info(f"✅ 文本已复制到剪贴板: {text[:50]}{'...' if len(text) > 50 else ''}")
        
        self.result = 'confirm_copy'
        self.root.quit()
        self.root.destroy()
    
    def _on_confirm_input(self):
        """确定并自动输入按钮回调"""
        text = self.text_widget.get('1.0', tk.END).strip()
        
        if not text:
            messagebox.showwarning("警告", "文本不能为空！")
            return
        
        # 复制到剪贴板
        pyperclip.copy(text)
        logger.info(f"✅ 文本已复制并将自动输入: {text[:50]}{'...' if len(text) > 50 else ''}")
        
        self.result = 'confirm_input'
        self.root.quit()
        self.root.destroy()
    
    def _on_cancel(self):
        """取消按钮回调"""
        if self.is_modified:
            if not messagebox.askyesno("确认取消", "文本已修改，确定要取消吗？"):
                return
        
        logger.info("❌ 用户取消了文本编辑")
        self.result = 'cancel'
        self.root.quit()
        self.root.destroy()


def show_custom_editor(initial_text, title="VibeScribe - 智能文本编辑器"):
    """显示自定义编辑器的便捷函数"""
    logger.info(f"🎨 启动自定义编辑器")
    
    # 在终端显示明显提示
    print("\n" + "🎨" * 30)
    print("✨ VibeScribe 自定义编辑器启动中...")
    print("🎨" * 30)
    print("🔊 系统将发出提示音和通知")
    print("👀 请注意查找编辑器窗口：")
    print("   • 检查桌面是否有新窗口出现")
    print("   • 查看Dock中的Python图标 🐍")
    print("   • 按 Cmd+Tab 切换应用程序")
    print("   • 听到 'Ping' 提示音表示窗口已打开")
    print("   • 查看右上角的系统通知")
    print("🎨" * 30)
    print("⏱️  窗口正在创建，请稍等...")
    
    # 检查线程状态
    import threading
    if threading.current_thread() != threading.main_thread():
        logger.warning("⚠️ 检测到子线程，启动独立进程运行编辑器")
        return _run_editor_in_subprocess(initial_text, title)
    
    try:
        # 在主线程中直接运行
        logger.info("🎨 在主线程创建编辑器")
        
        # 清理可能的tkinter残留
        import gc
        gc.collect()
        
        editor = CustomTextEditor()
        result = editor.show_editor(initial_text, title)
        logger.info(f"🎨 编辑器返回结果: {result}")
        
        # 清理资源
        del editor
        gc.collect()
        
        return result
    except Exception as e:
        logger.error(f"自定义编辑器错误: {e}")
        import traceback
        logger.error(f"详细错误: {traceback.format_exc()}")
        return 'error'


def _run_editor_in_subprocess(initial_text, title):
    """在独立子进程中运行编辑器"""
    import tempfile
    import subprocess
    import json
    import os
    
    try:
        # 创建临时文件存储数据
        temp_fd, temp_file = tempfile.mkstemp(suffix='.json', prefix='vibescribe_')
        
        with os.fdopen(temp_fd, 'w', encoding='utf-8') as f:
            json.dump({
                'text': initial_text,
                'title': title
            }, f, ensure_ascii=False)
        
        # 获取当前脚本目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        standalone_script = os.path.join(current_dir, 'simple_standalone_editor.py')
        
        logger.info(f"🚀 启动独立编辑器进程: {standalone_script}")
        
        # 运行独立编辑器
        result = subprocess.run([
            'python3', standalone_script, temp_file
        ], capture_output=True, text=True, timeout=300)  # 5分钟超时
        
        if result.returncode == 0:
            # 读取结果
            with open(temp_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            editor_result = data.get('result', 'error')
            logger.info(f"📥 独立编辑器返回: {editor_result}")
            
            # 清理临时文件
            os.unlink(temp_file)
            return editor_result
        else:
            logger.error(f"独立编辑器进程失败: {result.stderr}")
            # 清理临时文件
            try:
                os.unlink(temp_file)
            except:
                pass
            return 'error'
            
    except subprocess.TimeoutExpired:
        logger.error("编辑器超时")
        try:
            os.unlink(temp_file)
        except:
            pass
        return 'cancel'
    except Exception as e:
        logger.error(f"启动独立编辑器失败: {e}")
        try:
            os.unlink(temp_file)
        except:
            pass
        return 'error'


# 测试代码
if __name__ == "__main__":
    # 测试自定义编辑器
    test_text = """这是一个测试文本。
    
    您可以在这里编辑多行文本，
    支持各种格式化功能，
    以及将来可能扩展的AI增强功能。
    
    编辑完成后点击确定即可。"""
    
    result = show_custom_editor(test_text)
    print(f"编辑结果: {result}")