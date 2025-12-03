#!/usr/bin/env python3

"""
简化独立编辑器 - 不依赖外部模块
"""

import sys
import json
import tkinter as tk
from tkinter import ttk, messagebox
import pyperclip
import os

class SimpleEditor:
    def __init__(self):
        self.result = None
        self.root = None
        
    def show_editor(self, initial_text, title="VibeScribe - 文本编辑器"):
        # 创建主窗口
        self.root = tk.Tk()
        self.root.title(title)
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # 设置样式和焦点
        self.root.configure(bg='#f8f9fa')
        self.root.grab_set()  # 独占焦点，确保窗口激活
        
        # 创建界面
        self._create_interface()
        
        # 居中显示窗口
        self._center_window()
        
        # 强制显示
        self._bring_to_front()
        
        # 插入初始文本
        self.text_widget.insert('1.0', initial_text)
        
        # 设置文本选中和焦点
        self.text_widget.mark_set('insert', '1.0')
        self.text_widget.focus_set()
        
        # 延迟确保焦点设置
        self.root.after(100, self._ensure_focus)
        
        # 绑定事件
        self._bind_events()
        
        # 运行主循环
        try:
            self.root.mainloop()
        except Exception as e:
            print(f"编辑器错误: {e}")
            self.result = 'error'
        
        return self.result
    
    def _center_window(self):
        self.root.update_idletasks()
        width = 800
        height = 600
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def _bring_to_front(self):
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.focus_force()
        self.root.after(500, lambda: self.root.attributes('-topmost', False))
        
        # macOS特殊处理
        try:
            import subprocess
            subprocess.run(['osascript', '-e', 
                          f'tell application "System Events" to set frontmost of first process whose unix id is {os.getpid()} to true'], 
                         timeout=3, capture_output=True, check=False)
        except:
            pass
    
    def _ensure_focus(self):
        """确保文本编辑器获得焦点"""
        try:
            self.root.focus_force()
            self.text_widget.focus_set()
            # 选中所有文本，方便用户编辑
            self.text_widget.tag_add('sel', '1.0', 'end-1c')
            # 定位光标到末尾，便于追加内容
            self.text_widget.mark_set('insert', 'end')
        except Exception as e:
            print(f"设置焦点失败: {e}")
    
    def _create_interface(self):
        # 标题
        title_frame = tk.Frame(self.root, bg='#e9ecef', height=50)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="🎙️ VibeScribe 文本编辑器",
            font=('Arial', 16, 'bold'),
            bg='#e9ecef',
            fg='#2c3e50'
        )
        title_label.pack(expand=True)
        
        # 文本编辑区域
        editor_frame = tk.Frame(self.root, bg='#f8f9fa')
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 文本编辑器
        text_container = tk.Frame(editor_frame, relief='solid', bd=1, bg='#ffffff')
        text_container.pack(fill=tk.BOTH, expand=True)
        
        self.text_widget = tk.Text(
            text_container,
            wrap=tk.WORD,
            font=('Monaco', 12),
            bg='#ffffff',
            fg='#2c3e50',
            selectbackground='#3498db',
            selectforeground='white',
            relief='flat',
            bd=0,
            padx=15,
            pady=15
        )
        
        # 滚动条
        v_scrollbar = ttk.Scrollbar(text_container, orient=tk.VERTICAL, command=self.text_widget.yview)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.text_widget.config(yscrollcommand=v_scrollbar.set)
        
        # 按钮区域
        button_frame = tk.Frame(self.root, bg='#f8f9fa')
        button_frame.pack(fill=tk.X, padx=15, pady=15)
        
        # 左侧 - 确定并复制按钮
        confirm_copy_btn = tk.Button(
            button_frame,
            text="📋 确定并复制",
            command=self._on_confirm_copy,
            font=('Arial', 14, 'bold'),
            bg='#ffffff',  # 白色背景
            fg='#000000',  # 黑色文字
            activebackground='#f0f0f0',
            activeforeground='#000000',
            relief='raised',
            bd=3,
            padx=30,
            pady=12,
            cursor='hand2'
        )
        confirm_copy_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 右侧 - 确定并自动输入按钮
        confirm_input_btn = tk.Button(
            button_frame,
            text="⌨️ 确定并自动输入",
            command=self._on_confirm_input,
            font=('Arial', 14, 'bold'),
            bg='#ffffff',  # 白色背景
            fg='#000000',  # 黑色文字
            activebackground='#f0f0f0',
            activeforeground='#000000',
            relief='raised',
            bd=3,
            padx=30,
            pady=12,
            cursor='hand2'
        )
        confirm_input_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # 中间 - 取消按钮
        cancel_btn = tk.Button(
            button_frame,
            text="❌ 取消",
            command=self._on_cancel,
            font=('Arial', 12, 'bold'),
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
        cancel_btn.pack(expand=True)
    
    def _bind_events(self):
        # 快捷键
        self.root.bind('<Command-Return>', lambda e: self._on_confirm_input())
        self.root.bind('<Control-Return>', lambda e: self._on_confirm_input())
        self.root.bind('<Command-c>', lambda e: self._on_confirm_copy())
        self.root.bind('<Control-c>', lambda e: self._on_confirm_copy())
        self.root.bind('<Escape>', lambda e: self._on_cancel())
        
        # 窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self._on_cancel)
    
    def _on_confirm_copy(self):
        """确定并复制到剪贴板"""
        text = self.text_widget.get('1.0', tk.END).strip()
        if not text:
            messagebox.showwarning("警告", "文本内容不能为空！")
            return
        
        try:
            pyperclip.copy(text)
            print(f"✅ 文本已复制到剪贴板: {text[:50]}{'...' if len(text) > 50 else ''}")
            self.result = 'confirm_copy'
            self.root.quit()
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("错误", f"复制失败: {e}")
    
    def _on_confirm_input(self):
        """确定并自动输入到命令行"""
        text = self.text_widget.get('1.0', tk.END).strip()
        if not text:
            messagebox.showwarning("警告", "文本内容不能为空！")
            return
        
        try:
            # 先复制到剪贴板
            pyperclip.copy(text)
            print(f"✅ 文本已复制并准备自动输入: {text[:50]}{'...' if len(text) > 50 else ''}")
            
            # 返回特殊标识，让主程序知道需要执行自动输入
            self.result = 'confirm_input'
            self.root.quit()
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("错误", f"操作失败: {e}")
    
    def _on_cancel(self):
        """取消编辑"""
        print("❌ 用户取消编辑")
        self.result = 'cancel'
        self.root.quit()
        self.root.destroy()


def main():
    if len(sys.argv) != 2:
        print("用法: python simple_standalone_editor.py <temp_file>")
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
        print(f"🎨 启动简化编辑器...")
        editor = SimpleEditor()
        result = editor.show_editor(initial_text, title)
        
        # 将结果写回文件
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump({'result': result}, f)
        
        print(f"📥 编辑器结果: {result}")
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