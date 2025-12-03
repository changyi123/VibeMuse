#!/usr/bin/env python3

"""
统一录音编辑器 - 子进程版本
从录音开始就显示，包含所有状态的单一窗口
"""

import tkinter as tk
from tkinter import ttk
import time
import sys
import json
import threading

class UnifiedRecordingEditor:
    """统一的录音和编辑界面 - 子进程版本"""
    
    def __init__(self):
        self.start_time = time.time()
        self.animation_running = True
        self.current_status = "recording"  # recording, processing, editing
        self.result = 'cancel'
        
        # UI组件
        self.root = None
        self.status_label = None
        self.icon_label = None
        self.timer_var = None
        self.hint_label = None
        self.text_widget = None
        self.button_frame = None
        self.dots_text = "●●●"
        
        self.setup_window()
        self.start_status_monitor()
    
    def setup_window(self):
        """设置主窗口"""
        self.root = tk.Tk()
        self.root.title("🎙️ VibeMuse 录音编辑器")
        
        # 窗口设置
        self.root.geometry("600x700")
        self.root.minsize(500, 600)
        self.root.configure(bg='#f8f9fa')
        
        # 窗口属性
        self.root.attributes('-topmost', True)
        self.root.resizable(True, True)
        
        # 防止用户关闭窗口
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_attempt)
        
        # 居中显示
        self.center_window()
        
        # 创建界面
        self.create_interface()
        
        # 强制获取焦点
        self.bring_to_front()
        
        # 开始动画更新
        self.start_updates()
    
    def center_window(self):
        """窗口居中"""
        self.root.update_idletasks()
        width = 600
        height = 700
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def bring_to_front(self):
        """强制窗口置前并获得焦点"""
        try:
            self.root.lift()
            self.root.focus_force()
            self.root.grab_set()  # 模态窗口，确保获得焦点
            
            # macOS 特殊处理
            if sys.platform == 'darwin':
                try:
                    import subprocess
                    import os
                    subprocess.run([
                        'osascript', '-e', 
                        f'tell application "System Events" to set frontmost of first process whose unix id is {os.getpid()} to true'
                    ], timeout=2, capture_output=True, text=True, encoding='utf-8', check=False)
                except:
                    pass
        except Exception as e:
            print(f"窗口置前失败: {e}")
    
    def create_interface(self):
        """创建用户界面"""
        # 顶部录音状态区域
        self.create_status_area()
        
        # 分割线
        separator = ttk.Separator(self.root, orient='horizontal')
        separator.pack(fill='x', padx=15, pady=5)
        
        # 文本编辑区域
        self.create_text_area()
        
        # 操作按钮区域
        self.create_button_area()
    
    def create_status_area(self):
        """创建录音状态显示区域"""
        status_frame = tk.Frame(self.root, bg='#2c3e50', height=100)
        status_frame.pack(fill='x', padx=10, pady=(10, 0))
        status_frame.pack_propagate(False)
        
        # 主容器
        content_frame = tk.Frame(status_frame, bg='#2c3e50')
        content_frame.pack(expand=True, fill='both')
        
        # 图标行
        icon_row = tk.Frame(content_frame, bg='#2c3e50')
        icon_row.pack(pady=(15, 5))
        
        # 录音图标
        self.icon_label = tk.Label(
            icon_row,
            text="🎤",
            font=('Arial', 28),
            bg='#2c3e50',
            fg='#e74c3c'
        )
        self.icon_label.pack(side='left', padx=(0, 10))
        
        # 动画点
        self.dots_label = tk.Label(
            icon_row,
            text=self.dots_text,
            font=('Arial', 14),
            bg='#2c3e50',
            fg='#e74c3c'
        )
        self.dots_label.pack(side='left')
        
        # 状态文本和计时器
        info_row = tk.Frame(content_frame, bg='#2c3e50')
        info_row.pack(pady=(0, 5))
        
        self.status_label = tk.Label(
            info_row,
            text="正在录音...",
            font=('Arial', 11, 'bold'),
            bg='#2c3e50',
            fg='#ffffff'
        )
        self.status_label.pack(side='left', padx=(0, 10))
        
        # 计时器
        self.timer_var = tk.StringVar()
        self.timer_var.set("00:00")
        timer_label = tk.Label(
            info_row,
            textvariable=self.timer_var,
            font=('Courier', 11),
            bg='#2c3e50',
            fg='#3498db'
        )
        timer_label.pack(side='left')
        
        # 提示文本
        self.hint_label = tk.Label(
            content_frame,
            text="松开热键停止录音",
            font=('Arial', 9),
            bg='#2c3e50',
            fg='#95a5a6'
        )
        self.hint_label.pack(pady=(0, 10))
    
    def create_text_area(self):
        """创建文本编辑区域"""
        text_frame = tk.Frame(self.root, bg='#f8f9fa')
        text_frame.pack(fill='both', expand=True, padx=15, pady=10)
        
        # 标签
        label = tk.Label(
            text_frame,
            text="📝 识别结果",
            font=('Arial', 11, 'bold'),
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
            font=('Arial', 12),  # 使用更通用的字体
            bg='#ffffff',
            fg='#2c3e50',  # 深色文字
            insertbackground='#2c3e50',  # 光标颜色
            selectbackground='#3498db',
            selectforeground='white',
            relief='flat',
            bd=5,
            padx=10,
            pady=10,
            state='normal'
        )
        
        # 滚动条
        scrollbar = tk.Scrollbar(text_container, command=self.text_widget.yview)
        self.text_widget.config(yscrollcommand=scrollbar.set)
        
        self.text_widget.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # 初始提示文本
        self.text_widget.insert('1.0', "🎤 正在录音中，请说话...\n\n语音内容将在识别后显示在这里")
        self.text_widget.config(state='disabled', fg='#95a5a6')
    
    def create_button_area(self):
        """创建操作按钮区域"""
        self.button_frame = tk.Frame(self.root, bg='#f8f9fa')
        self.button_frame.pack(fill='x', padx=15, pady=(0, 15))
        
        # 初始状态：显示录音提示
        self.update_buttons_for_recording()
    
    def update_buttons_for_recording(self):
        """更新按钮区域为录音状态"""
        for widget in self.button_frame.winfo_children():
            widget.destroy()
        
        info_label = tk.Label(
            self.button_frame,
            text="🎙️ 录音进行中...",
            font=('Arial', 10),
            bg='#f8f9fa',
            fg='#7f8c8d'
        )
        info_label.pack(pady=5)
    
    def update_buttons_for_editing(self):
        """更新按钮区域为编辑状态"""
        for widget in self.button_frame.winfo_children():
            widget.destroy()
        
        # 按钮容器
        button_container = tk.Frame(self.button_frame, bg='#f8f9fa')
        button_container.pack(expand=True, fill='x')
        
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
            pady=10,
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
            pady=10,
            cursor='hand2'
        )
        input_btn.pack(side='left', expand=True, fill='x')
    
    def switch_to_processing(self):
        """切换到处理状态"""
        self.current_status = "processing"
        
        # 更新状态显示
        self.icon_label.config(text="⚙️", fg='#f39c12')
        self.status_label.config(text="正在转换文字...")
        self.dots_label.config(fg='#f39c12')
        self.hint_label.config(text="处理中，请稍候...")
        
        # 更新文本区域
        self.text_widget.config(state='normal')
        self.text_widget.delete('1.0', 'end')
        self.text_widget.insert('1.0', "🔄 正在处理语音...\n\n识别和优化中，请稍等...")
        self.text_widget.config(state='disabled', fg='#f39c12')
    
    def switch_to_editing(self, text_content):
        """切换到编辑状态"""
        print(f"DEBUG: 切换到编辑状态，文本内容: '{text_content}'")
        print(f"DEBUG: 文本长度: {len(text_content) if text_content else 0}")
        
        self.current_status = "editing"
        self.animation_running = False
        
        # 更新状态显示
        self.icon_label.config(text="✅", fg='#27ae60')
        self.status_label.config(text="识别完成")
        self.dots_label.config(text="")
        self.hint_label.config(text="可以编辑文本后选择操作")
        
        # 显示识别的文本
        self.text_widget.config(state='normal', fg='#2c3e50', bg='#ffffff')
        self.text_widget.delete('1.0', 'end')
        if text_content:
            self.text_widget.insert('1.0', text_content)
            print(f"DEBUG: 文本已插入到编辑器")
        else:
            self.text_widget.insert('1.0', "（没有识别到文本）")
            print(f"DEBUG: 没有识别到文本，插入提示信息")
        
        # 更新按钮
        self.update_buttons_for_editing()
        
        # 多次尝试获取焦点
        self.root.after(50, self.ensure_editing_focus)
        self.root.after(200, self.ensure_editing_focus)
        self.root.after(500, self.ensure_editing_focus)
    
    def ensure_editing_focus(self):
        """确保编辑状态下的焦点正确"""
        try:
            # 确保窗口在最前面
            self.root.attributes('-topmost', True)
            self.root.lift()
            self.root.focus_force()
            
            # 短暂后取消置顶，避免影响其他应用
            self.root.after(1000, lambda: self.root.attributes('-topmost', False))
            
            # 设置文本框焦点
            if self.text_widget and self.current_status == "editing":
                self.text_widget.focus_set()
                
                # 选中所有文本，方便编辑
                try:
                    self.text_widget.tag_add('sel', '1.0', 'end-1c')
                    self.text_widget.mark_set('insert', 'end')
                except:
                    pass
            
            # macOS 再次激活
            if sys.platform == 'darwin':
                try:
                    import subprocess
                    import os
                    subprocess.run([
                        'osascript', '-e', 
                        f'tell application "System Events" to set frontmost of first process whose unix id is {os.getpid()} to true'
                    ], timeout=1, capture_output=True, text=True, encoding='utf-8', check=False)
                except:
                    pass
                    
        except Exception as e:
            print(f"设置编辑焦点失败: {e}")
    
    def confirm_copy(self):
        """确定并复制"""
        text = self.text_widget.get('1.0', 'end-1c')
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        # 保存文本到临时文件，确保主进程能获取
        self._save_text_to_file(text)
        self.result = 'confirm_copy'
        self.root.quit()
    
    def confirm_input(self):
        """确定并自动输入"""
        text = self.text_widget.get('1.0', 'end-1c')
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        # 保存文本到临时文件，确保主进程能获取
        self._save_text_to_file(text)
        self.result = 'confirm_input'
        self.root.quit()
    
    def _save_text_to_file(self, text):
        """保存文本到临时文件"""
        try:
            with open('/tmp/vibemuse_text.txt', 'w', encoding='utf-8') as f:
                f.write(text)
        except Exception as e:
            print(f"保存文本失败: {e}")
    
    def on_close_attempt(self):
        """用户尝试关闭窗口"""
        if self.current_status == 'editing':
            self.result = 'cancel'
            self.root.quit()
        # 录音和处理阶段不允许关闭
    
    def _safe_remove_file(self, file_path):
        """安全删除文件"""
        try:
            import os
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"DEBUG: 已删除状态文件: {file_path}")
        except Exception as e:
            print(f"DEBUG: 删除文件失败: {e}")
    
    def start_status_monitor(self):
        """启动状态监听线程"""
        # 启动前清理可能存在的旧状态文件
        self._clear_stale_status()
        monitor_thread = threading.Thread(target=self.monitor_status_file, daemon=True)
        monitor_thread.start()
    
    def _clear_stale_status(self):
        """清理可能存在的旧状态文件"""
        try:
            import os
            status_file = "/tmp/vibemuse_status.txt"
            if os.path.exists(status_file):
                # 检查文件是否是最近创建的（5秒内）
                import time
                file_age = time.time() - os.path.getctime(status_file)
                if file_age > 5:  # 超过5秒的状态文件认为是旧的
                    os.remove(status_file)
                    print(f"DEBUG: 清理旧状态文件，文件年龄: {file_age:.1f}秒")
        except Exception as e:
            print(f"DEBUG: 清理旧状态文件失败: {e}")
    
    def monitor_status_file(self):
        """监听状态文件的变化"""
        import os
        status_file = "/tmp/vibemuse_status.txt"
        
        while self.animation_running:
            try:
                if os.path.exists(status_file):
                    with open(status_file, 'r', encoding='utf-8') as f:
                        data = json.loads(f.read())
                    
                    if data.get('status') == 'processing' and self.current_status == 'recording':
                        self.root.after(0, self.switch_to_processing)
                    elif data.get('status') == 'complete' and self.current_status != 'editing':
                        text = data.get('text', '')
                        print(f"DEBUG: 收到完成状态，文本: '{text}'", flush=True)
                        
                        def switch_with_text():
                            print(f"DEBUG: 准备切换到编辑状态，文本: '{text}'", flush=True)
                            self.switch_to_editing(text)
                        
                        self.root.after(0, switch_with_text)
                        # 延迟删除状态文件，确保状态切换完成
                        self.root.after(100, lambda: self._safe_remove_file(status_file))
                        break
                
                time.sleep(0.2)
            except Exception:
                pass
    
    def start_updates(self):
        """开始动画和计时器更新"""
        self.update_animation()
        self.update_timer()
    
    def update_animation(self):
        """更新动画效果"""
        if not self.animation_running or self.current_status == 'editing':
            return
        
        try:
            animations = ['●●●', '●●○', '●○○', '○○○', '●○○', '●●○']
            current = self.dots_label.cget('text')
            
            try:
                idx = animations.index(current)
                next_idx = (idx + 1) % len(animations)
            except ValueError:
                next_idx = 0
            
            self.dots_label.config(text=animations[next_idx])
            self.root.after(400, self.update_animation)
        except:
            pass
    
    def update_timer(self):
        """更新计时器"""
        if self.current_status == 'editing':
            return
        
        try:
            elapsed = time.time() - self.start_time
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            self.timer_var.set(f"{minutes:02d}:{seconds:02d}")
            
            if self.current_status != 'editing':
                self.root.after(1000, self.update_timer)
        except:
            pass
    
    def run(self):
        """运行编辑器"""
        try:
            self.root.mainloop()
            return self.result
        except:
            return 'error'


def main():
    """主函数"""
    editor = UnifiedRecordingEditor()
    result = editor.run()
    
    # 输出结果供父进程读取
    print(f"RESULT:{result}")
    sys.exit(0)


if __name__ == "__main__":
    main()