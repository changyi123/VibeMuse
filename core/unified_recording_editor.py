#!/usr/bin/env python3

"""
统一录音编辑器 - 集成录音状态显示和文本编辑功能
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
import os
import sys
import signal
import subprocess

class UnifiedRecordingEditor:
    """统一的录音和编辑界面"""
    
    def __init__(self, hotkey="Ctrl+M"):
        self.hotkey = hotkey
        self.start_time = time.time()
        self.animation_running = True
        self.current_status = "recording"  # recording, processing, editing
        self.result = None
        
        # UI组件
        self.root = None
        self.status_label = None
        self.icon_label = None
        self.dots_label = None
        self.timer_var = None
        self.hint_label = None
        self.text_widget = None
        self.button_frame = None
        
        self.setup_signals()
        self.setup_window()
    
    def setup_signals(self):
        """设置信号处理"""
        def signal_handler(signum, frame):
            if signum == signal.SIGUSR1:
                # 切换到处理状态
                self.switch_to_processing()
            elif signum == signal.SIGUSR2:
                # 切换到编辑状态并显示文本
                text_data = getattr(frame, 'text_data', '')
                self.switch_to_editing(text_data)
            else:
                self.cleanup_and_exit()
        
        signal.signal(signal.SIGTERM, signal_handler)
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGUSR1, signal_handler)
        signal.signal(signal.SIGUSR2, signal_handler)
    
    def setup_window(self):
        """设置主窗口"""
        self.root = tk.Tk()
        self.root.title("🎙️ VibeScribe")
        
        # 窗口属性
        self.root.geometry("500x600")
        self.root.minsize(400, 500)
        self.root.configure(bg='#f8f9fa')
        self.root.attributes('-topmost', True)
        self.root.resizable(True, True)
        
        # 居中显示
        self.center_window()
        
        # 创建界面
        self.create_interface()
        
        # 强制置前
        self.bring_to_front()
        
        # 开始动画
        self.start_updates()
    
    def center_window(self):
        """窗口居中"""
        self.root.update_idletasks()
        width = 500
        height = 600
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def bring_to_front(self):
        """强制窗口置前"""
        try:
            self.root.lift()
            self.root.focus_force()
            
            # macOS特殊处理
            if sys.platform == 'darwin':
                try:
                    subprocess.run([
                        'osascript', '-e', 
                        f'tell application "System Events" to set frontmost of first process whose unix id is {os.getpid()} to true'
                    ], timeout=2, capture_output=True, check=False)
                except:
                    pass
        except Exception as e:
            print(f"窗口置前失败: {e}")
    
    def create_interface(self):
        """创建用户界面"""
        # 录音状态区域
        self.create_status_area()
        
        # 分割线
        separator = ttk.Separator(self.root, orient='horizontal')
        separator.pack(fill='x', padx=20, pady=10)
        
        # 文本编辑区域
        self.create_text_area()
        
        # 操作按钮区域
        self.create_button_area()
    
    def create_status_area(self):
        """创建录音状态显示区域"""
        status_frame = tk.Frame(self.root, bg='#2c3e50', height=120)
        status_frame.pack(fill='x', padx=10, pady=10)
        status_frame.pack_propagate(False)
        
        # 图标和动画区域
        icon_frame = tk.Frame(status_frame, bg='#2c3e50')
        icon_frame.pack(expand=True, fill='both')
        
        # 录音图标
        self.icon_label = tk.Label(
            icon_frame,
            text="🎤",
            font=('Arial', 24),
            bg='#2c3e50',
            fg='#e74c3c'
        )
        self.icon_label.pack(pady=(10, 0))
        
        # 状态文本
        self.status_label = tk.Label(
            icon_frame,
            text="正在录音...",
            font=('Arial', 12, 'bold'),
            bg='#2c3e50',
            fg='#ffffff'
        )
        self.status_label.pack(pady=(5, 0))
        
        # 时间和动画
        info_frame = tk.Frame(icon_frame, bg='#2c3e50')
        info_frame.pack(pady=(5, 0))
        
        # 计时器
        self.timer_var = tk.StringVar()
        self.timer_var.set("00:00")
        timer_label = tk.Label(
            info_frame,
            textvariable=self.timer_var,
            font=('Courier', 10),
            bg='#2c3e50',
            fg='#3498db'
        )
        timer_label.pack(side='left', padx=(0, 10))
        
        # 动画点点
        self.dots_label = tk.Label(
            info_frame,
            text="●●●",
            font=('Arial', 10),
            bg='#2c3e50',
            fg='#e74c3c'
        )
        self.dots_label.pack(side='left')
        
        # 热键提示
        hotkey_display = self.hotkey.replace('+', ' + ').upper() if '+' in self.hotkey else self.hotkey.upper()
        self.hint_label = tk.Label(
            icon_frame,
            text=f"松开 [{hotkey_display}] 停止录音",
            font=('Arial', 9),
            bg='#2c3e50',
            fg='#95a5a6'
        )
        self.hint_label.pack(pady=(5, 10))
    
    def create_text_area(self):
        """创建文本编辑区域"""
        text_frame = tk.Frame(self.root, bg='#f8f9fa')
        text_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # 标签
        label = tk.Label(
            text_frame,
            text="📝 识别结果",
            font=('Arial', 12, 'bold'),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        label.pack(anchor='w', pady=(0, 5))
        
        # 文本框容器
        text_container = tk.Frame(text_frame, relief='solid', bd=1, bg='#ffffff')
        text_container.pack(fill='both', expand=True)
        
        # 文本编辑器
        self.text_widget = tk.Text(
            text_container,
            wrap=tk.WORD,
            font=('SF Pro Text', 11),
            bg='#ffffff',
            fg='#2c3e50',
            selectbackground='#3498db',
            selectforeground='white',
            relief='flat',
            bd=5,
            padx=10,
            pady=10,
            state='disabled'  # 录音时不可编辑
        )
        
        # 滚动条
        scrollbar = tk.Scrollbar(text_container, command=self.text_widget.yview)
        self.text_widget.config(yscrollcommand=scrollbar.set)
        
        self.text_widget.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # 初始提示文本
        self.text_widget.config(state='normal')
        self.text_widget.insert('1.0', "正在录音中，请说话...\n\n录音完成后，识别的文字将显示在这里。")
        self.text_widget.config(state='disabled')
    
    def create_button_area(self):
        """创建操作按钮区域"""
        self.button_frame = tk.Frame(self.root, bg='#f8f9fa')
        self.button_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        # 录音阶段：只显示停止提示
        info_label = tk.Label(
            self.button_frame,
            text="🎙️ 录音进行中...",
            font=('Arial', 10),
            bg='#f8f9fa',
            fg='#7f8c8d'
        )
        info_label.pack(pady=10)
    
    def switch_to_processing(self):
        """切换到文本处理状态"""
        try:
            self.current_status = "processing"
            
            # 更新状态显示
            if self.status_label:
                self.status_label.config(text="正在优化并转换为文字...")
                
            if self.icon_label:
                self.icon_label.config(text="⚙️", fg='#f39c12')
                
            if self.dots_label:
                self.dots_label.config(fg='#f39c12')
                
            if self.hint_label:
                self.hint_label.config(text="处理中，请稍候...")
            
            # 更新文本区域
            if self.text_widget:
                self.text_widget.config(state='normal')
                self.text_widget.delete('1.0', 'end')
                self.text_widget.insert('1.0', "🔄 正在处理录音...\n\n语音识别中，请稍等...")
                self.text_widget.config(state='disabled')
            
            print("状态切换到文字处理")
        except Exception as e:
            print(f"处理状态切换失败: {e}")
    
    def switch_to_editing(self, text_content=""):
        """切换到编辑状态"""
        try:
            self.current_status = "editing"
            self.animation_running = False  # 停止动画
            
            # 更新状态区域
            if self.status_label:
                self.status_label.config(text="识别完成，可编辑文本")
                
            if self.icon_label:
                self.icon_label.config(text="📝", fg='#27ae60')
                
            if self.dots_label:
                self.dots_label.config(text="✓", fg='#27ae60')
                
            if self.hint_label:
                self.hint_label.config(text="可以编辑下方文本后选择操作")
            
            # 显示识别的文本
            if self.text_widget:
                self.text_widget.config(state='normal')
                self.text_widget.delete('1.0', 'end')
                if text_content:
                    self.text_widget.insert('1.0', text_content)
                else:
                    self.text_widget.insert('1.0', "暂无识别结果，请重新录音。")
                self.text_widget.focus_set()
                # 选中所有文本便于编辑
                self.text_widget.tag_add('sel', '1.0', 'end-1c')
            
            # 更新按钮区域
            self.update_button_area_for_editing()
            
            print(f"状态切换到编辑模式，文本: {text_content[:50]}...")
        except Exception as e:
            print(f"编辑状态切换失败: {e}")
    
    def update_button_area_for_editing(self):
        """更新按钮区域为编辑模式"""
        # 清空现有按钮
        for widget in self.button_frame.winfo_children():
            widget.destroy()
        
        # 创建操作按钮
        button_container = tk.Frame(self.button_frame, bg='#f8f9fa')
        button_container.pack(expand=True, fill='x', pady=10)
        
        # 确定并复制按钮
        copy_btn = tk.Button(
            button_container,
            text="📋 确定并复制",
            command=self.confirm_copy,
            font=('Arial', 12, 'bold'),
            bg='#ffffff',
            fg='#000000',
            relief='solid',
            bd=1,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        copy_btn.pack(side='left', padx=(0, 10), expand=True, fill='x')
        
        # 确定并自动输入按钮
        input_btn = tk.Button(
            button_container,
            text="⌨️ 确定并自动输入",
            command=self.confirm_input,
            font=('Arial', 12, 'bold'),
            bg='#ffffff',
            fg='#000000',
            relief='solid',
            bd=1,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        input_btn.pack(side='left', padx=(10, 0), expand=True, fill='x')
        
        # 取消按钮
        cancel_btn = tk.Button(
            button_container,
            text="❌ 取消",
            command=self.cancel,
            font=('Arial', 10),
            bg='#ecf0f1',
            fg='#7f8c8d',
            relief='solid',
            bd=1,
            padx=15,
            pady=8,
            cursor='hand2'
        )
        cancel_btn.pack(pady=(10, 0))
    
    def confirm_copy(self):
        """确定并复制到剪贴板"""
        try:
            text = self.text_widget.get('1.0', 'end-1c')
            # 复制到剪贴板
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.result = 'confirm_copy'
            self.cleanup_and_exit()
        except Exception as e:
            print(f"复制失败: {e}")
    
    def confirm_input(self):
        """确定并自动输入"""
        try:
            text = self.text_widget.get('1.0', 'end-1c')
            # 复制到剪贴板（自动输入由主程序处理）
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.result = 'confirm_input'
            self.cleanup_and_exit()
        except Exception as e:
            print(f"自动输入失败: {e}")
    
    def cancel(self):
        """取消操作"""
        self.result = 'cancel'
        self.cleanup_and_exit()
    
    def start_updates(self):
        """开始动画和计时器更新"""
        self.update_animation()
        self.update_timer()
    
    def update_animation(self):
        """更新动画效果"""
        if not self.animation_running or not self.root:
            return
            
        try:
            if self.current_status in ['recording', 'processing']:
                current_dots = self.dots_label.cget('text')
                
                if self.current_status == 'recording':
                    animations = ['●●●', '●●○', '●○○', '○○○', '●○○', '●●○']
                else:  # processing
                    animations = ['⚙️⚙️⚙️', '⚙️⚙️○', '⚙️○○', '○○○', '⚙️○○', '⚙️⚙️○']
                
                try:
                    current_index = animations.index(current_dots)
                    next_index = (current_index + 1) % len(animations)
                except ValueError:
                    next_index = 0
                    
                self.dots_label.config(text=animations[next_index])
                
                # 继续动画
                if self.animation_running:
                    self.root.after(400, self.update_animation)
                    
        except Exception as e:
            print(f"动画更新失败: {e}")
    
    def update_timer(self):
        """更新计时器"""
        if not self.root or self.current_status == 'editing':
            return
            
        try:
            elapsed = time.time() - self.start_time
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            
            time_str = f"{minutes:02d}:{seconds:02d}"
            self.timer_var.set(time_str)
            
            # 继续更新
            if self.current_status != 'editing':
                self.root.after(1000, self.update_timer)
                
        except Exception as e:
            print(f"计时器更新失败: {e}")
    
    def cleanup_and_exit(self):
        """清理并退出"""
        self.animation_running = False
        try:
            if self.root:
                self.root.quit()
                self.root.destroy()
        except:
            pass
        sys.exit(0)
    
    def run(self):
        """运行编辑器"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            pass
        finally:
            return self.result or 'cancel'


def show_unified_recording_editor(hotkey="Ctrl+M", initial_text=""):
    """显示统一录音编辑器的便捷函数"""
    try:
        editor = UnifiedRecordingEditor(hotkey)
        
        # 如果有初始文本，直接切换到编辑模式
        if initial_text:
            editor.root.after(100, lambda: editor.switch_to_editing(initial_text))
        
        return editor.run()
    except Exception as e:
        print(f"统一编辑器错误: {e}")
        return 'error'


def main():
    """主函数 - 用于测试"""
    if len(sys.argv) < 2:
        hotkey = "Ctrl+M"
    else:
        hotkey = sys.argv[1]
    
    # 测试模式
    result = show_unified_recording_editor(hotkey)
    print(f"结果: {result}")


if __name__ == "__main__":
    main()