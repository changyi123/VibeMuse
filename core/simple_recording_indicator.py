#!/usr/bin/env python3

"""
简单的录音状态指示器 - 独立进程版本
解决macOS线程问题
"""

import tkinter as tk
import time
import os
import sys
import signal

class SimpleRecordingIndicator:
    def __init__(self, hotkey="热键"):
        self.hotkey = hotkey
        self.start_time = time.time()
        self.animation_running = True
        self.current_status = "recording"  # recording, processing
        self.status_label = None
        self.setup_window()
        self.setup_signal_handler()
        
    def setup_signal_handler(self):
        """设置信号处理器以便优雅退出和状态更新"""
        def signal_handler(signum, frame):
            if signum == signal.SIGUSR1:
                # SIGUSR1 用于切换到处理状态
                self.switch_to_processing()
            else:
                self.cleanup_and_exit()
        
        signal.signal(signal.SIGTERM, signal_handler)
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGUSR1, signal_handler)
    
    def setup_window(self):
        """设置录音指示器窗口"""
        self.root = tk.Tk()
        self.root.title("录音中")
        
        # 窗口设置
        window_width = 350
        window_height = 150
        
        # 居中显示
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # 窗口属性
        self.root.attributes('-topmost', True)  # 总是在最前面
        self.root.resizable(False, False)
        self.root.configure(bg='#2c3e50')
        
        # 防止用户关闭窗口
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_attempt)
        
        self.create_content()
        self.start_updates()
        
        # macOS特殊处理 - 强制置前
        self.bring_to_front()
    
    def create_content(self):
        """创建窗口内容"""
        # 主框架
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 顶部图标区域
        icon_frame = tk.Frame(main_frame, bg='#2c3e50')
        icon_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 录音图标
        self.icon_label = tk.Label(
            icon_frame,
            text="🎤",
            font=('Arial', 32),
            bg='#2c3e50',
            fg='#e74c3c'
        )
        self.icon_label.pack(side=tk.LEFT)
        
        # 动画点点
        self.dots_label = tk.Label(
            icon_frame,
            text="●●●",
            font=('Arial', 16),
            bg='#2c3e50',
            fg='#e74c3c'
        )
        self.dots_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # 状态文本
        self.status_label = tk.Label(
            main_frame,
            text="正在录音...",
            font=('Arial', 14, 'bold'),
            bg='#2c3e50',
            fg='#ffffff'
        )
        self.status_label.pack(pady=(0, 5))
        
        # 时间显示
        self.timer_var = tk.StringVar()
        self.timer_var.set("00:00")
        timer_label = tk.Label(
            main_frame,
            textvariable=self.timer_var,
            font=('Courier', 12),
            bg='#2c3e50',
            fg='#3498db'
        )
        timer_label.pack(pady=(0, 10))
        
        # 热键提示
        hotkey_display = self.hotkey.replace('+', ' + ').upper() if '+' in self.hotkey else self.hotkey.upper()
        hint_label = tk.Label(
            main_frame,
            text=f"松开 [{hotkey_display}] 停止录音",
            font=('Arial', 10),
            bg='#2c3e50',
            fg='#95a5a6'
        )
        hint_label.pack()
    
    def bring_to_front(self):
        """强制窗口置前 - macOS优化"""
        try:
            self.root.lift()
            self.root.focus_force()
            
            # macOS特殊处理
            if sys.platform == 'darwin':
                try:
                    import subprocess
                    # 激活当前Python进程
                    subprocess.run([
                        'osascript', '-e', 
                        f'tell application "System Events" to set frontmost of first process whose unix id is {os.getpid()} to true'
                    ], timeout=2, capture_output=True, check=False)
                except:
                    pass
        except Exception as e:
            print(f"窗口置前失败: {e}")
    
    def start_updates(self):
        """开始更新动画和计时器"""
        self.update_animation()
        self.update_timer()
    
    def update_animation(self):
        """更新动画效果"""
        if not self.animation_running:
            return
            
        try:
            current_dots = self.dots_label.cget('text')
            
            # 简单的循环动画
            animations = ['●●●', '●●○', '●○○', '○○○', '●○○', '●●○']
            try:
                current_index = animations.index(current_dots)
                next_index = (current_index + 1) % len(animations)
            except ValueError:
                next_index = 0
                
            self.dots_label.config(text=animations[next_index])
            
            # 继续动画
            if self.animation_running:
                self.root.after(300, self.update_animation)
                
        except Exception as e:
            print(f"动画更新失败: {e}")
    
    def update_timer(self):
        """更新计时器"""
        if not self.animation_running:
            return
            
        try:
            elapsed = time.time() - self.start_time
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            
            time_str = f"{minutes:02d}:{seconds:02d}"
            self.timer_var.set(time_str)
            
            # 继续更新
            if self.animation_running:
                self.root.after(1000, self.update_timer)
                
        except Exception as e:
            print(f"计时器更新失败: {e}")
    
    def switch_to_processing(self):
        """切换到文本处理状态"""
        try:
            self.current_status = "processing"
            if self.status_label:
                self.status_label.config(text="正在优化并转换为文字...")
                
            # 更改图标和颜色
            if self.icon_label:
                self.icon_label.config(text="⚙️", fg='#f39c12')  # 橙色处理图标
            
            # 修改动画为处理动画
            if self.dots_label:
                self.dots_label.config(fg='#f39c12')
                
            print("状态切换到文字处理")
        except Exception as e:
            print(f"状态切换失败: {e}")
    
    def on_close_attempt(self):
        """用户尝试关闭窗口时的处理"""
        # 不允许用户手动关闭，只能通过热键
        pass
    
    def cleanup_and_exit(self):
        """清理资源并退出"""
        self.animation_running = False
        try:
            if self.root:
                self.root.quit()
                self.root.destroy()
        except:
            pass
        sys.exit(0)
    
    def run(self):
        """运行指示器"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            pass
        finally:
            self.cleanup_and_exit()


def main():
    """主函数"""
    if len(sys.argv) < 2:
        hotkey = "热键"
    else:
        hotkey = sys.argv[1]
    
    try:
        indicator = SimpleRecordingIndicator(hotkey)
        indicator.run()
    except Exception as e:
        print(f"录音指示器错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()