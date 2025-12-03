#!/usr/bin/env python3

"""
录音状态指示器 - 显示录音进行中的视觉反馈
"""

import tkinter as tk
from tkinter import ttk
import threading
import subprocess
import signal
import time
import os
from utils.logger import setup_logger

logger = setup_logger(__name__)

class RecordingIndicator:
    def __init__(self):
        self.root = None
        self.is_showing = False
        self.animation_running = False
        self.start_time = None
        self.timer_var = None
        
    def show(self, hotkey="热键"):
        """显示录音指示器"""
        if self.is_showing:
            return
            
        self.is_showing = True
        self.start_time = time.time()
        
        # 在主线程中创建窗口
        if threading.current_thread() == threading.main_thread():
            self._create_window(hotkey)
        else:
            # 如果在子线程中，使用after方法在主线程创建
            threading.Thread(target=self._create_window_thread, args=(hotkey,), daemon=True).start()
    
    def _create_window_thread(self, hotkey):
        """在独立线程中创建窗口"""
        try:
            self._create_window(hotkey)
        except Exception as e:
            logger.error(f"录音指示器线程错误: {e}")
    
    def _create_window(self, hotkey):
        """创建录音指示器窗口"""
        try:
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
            
            # 移除标题栏装饰（可选）
            # self.root.overrideredirect(True)
            
            self._create_content(hotkey)
            self._start_animation()
            
            # 强制显示窗口
            self._bring_to_front()
            
            # 运行事件循环
            self.root.mainloop()
            
        except Exception as e:
            logger.error(f"创建录音指示器失败: {e}")
            self.is_showing = False
    
    def _create_content(self, hotkey):
        """创建窗口内容"""
        # 主框架
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 录音图标和动画区域
        icon_frame = tk.Frame(main_frame, bg='#2c3e50')
        icon_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 录音图标（使用emoji或文本）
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
        status_label = tk.Label(
            main_frame,
            text="正在录音...",
            font=('Arial', 14, 'bold'),
            bg='#2c3e50',
            fg='#ffffff'
        )
        status_label.pack(pady=(0, 5))
        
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
        hotkey_display = hotkey.replace('+', ' + ').upper() if '+' in hotkey else hotkey.upper()
        hint_label = tk.Label(
            main_frame,
            text=f"松开 [{hotkey_display}] 停止录音",
            font=('Arial', 10),
            bg='#2c3e50',
            fg='#95a5a6'
        )
        hint_label.pack()
    
    def _bring_to_front(self):
        """强制窗口置前"""
        try:
            self.root.lift()
            self.root.focus_force()
            
            # macOS特殊处理
            if os.name == 'posix':
                try:
                    import subprocess
                    # 激活Python进程
                    subprocess.run(['osascript', '-e', 
                                  f'tell application "System Events" to set frontmost of first process whose unix id is {os.getpid()} to true'], 
                                 timeout=2, capture_output=True, check=False)
                except:
                    pass
        except Exception as e:
            logger.error(f"窗口置前失败: {e}")
    
    def _start_animation(self):
        """开始动画效果"""
        self.animation_running = True
        self._animate_dots()
        self._update_timer()
    
    def _animate_dots(self):
        """动画点点效果"""
        if not self.animation_running or not self.root:
            return
            
        try:
            current_dots = self.dots_label.cget('text')
            
            # 循环动画：●●● -> ●●○ -> ●○○ -> ○○○ -> ●○○ -> ●●○ -> ●●●
            animations = ['●●●', '●●○', '●○○', '○○○', '●○○', '●●○']
            try:
                current_index = animations.index(current_dots)
                next_index = (current_index + 1) % len(animations)
            except ValueError:
                next_index = 0
                
            self.dots_label.config(text=animations[next_index])
            
            # 继续动画
            if self.animation_running:
                self.root.after(300, self._animate_dots)
                
        except Exception as e:
            logger.error(f"动画更新失败: {e}")
    
    def _update_timer(self):
        """更新计时器"""
        if not self.animation_running or not self.root or not self.start_time:
            return
            
        try:
            elapsed = time.time() - self.start_time
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            
            time_str = f"{minutes:02d}:{seconds:02d}"
            self.timer_var.set(time_str)
            
            # 继续更新
            if self.animation_running:
                self.root.after(1000, self._update_timer)
                
        except Exception as e:
            logger.error(f"计时器更新失败: {e}")
    
    def hide(self):
        """隐藏录音指示器"""
        if not self.is_showing:
            return
            
        self.is_showing = False
        self.animation_running = False
        
        try:
            if self.root:
                self.root.quit()
                self.root.destroy()
                self.root = None
                
            logger.info("录音指示器已关闭")
            
        except Exception as e:
            logger.error(f"关闭录音指示器失败: {e}")


class SubprocessRecordingIndicator:
    """基于子进程的录音指示器 - 解决macOS线程问题"""
    
    def __init__(self):
        self.process = None
        self.is_showing = False
        
    def show(self, hotkey="热键"):
        """显示录音指示器（子进程方式）"""
        if self.is_showing and self.process:
            return
            
        try:
            import subprocess
            import sys
            
            # 获取当前脚本所在目录
            current_dir = os.path.dirname(os.path.abspath(__file__))
            indicator_script = os.path.join(current_dir, "simple_recording_indicator.py")
            
            # 启动子进程
            self.process = subprocess.Popen([
                sys.executable, indicator_script, hotkey
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            self.is_showing = True
            logger.info(f"录音指示器已启动 (PID: {self.process.pid})")
            
        except Exception as e:
            logger.error(f"启动录音指示器失败: {e}")
            self.process = None
            self.is_showing = False
    
    def switch_to_processing(self):
        """切换到文本处理状态"""
        if not self.is_showing or not self.process:
            return
            
        try:
            # 发送信号切换状态
            self.process.send_signal(signal.SIGUSR1)
            logger.info("录音指示器切换到文本处理状态")
        except Exception as e:
            logger.error(f"状态切换失败: {e}")
    
    def hide(self):
        """隐藏录音指示器"""
        if not self.is_showing or not self.process:
            return
            
        try:
            # 终止子进程
            self.process.terminate()
            
            # 等待进程结束
            try:
                self.process.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                # 强制杀死进程
                self.process.kill()
                self.process.wait()
                
            logger.info("录音指示器已关闭")
            
        except Exception as e:
            logger.error(f"关闭录音指示器失败: {e}")
        finally:
            self.process = None
            self.is_showing = False


# 全局实例
recording_indicator = SubprocessRecordingIndicator()

def show_recording_indicator(hotkey="热键"):
    """显示录音指示器的便捷函数"""
    recording_indicator.show(hotkey)

def hide_recording_indicator():
    """隐藏录音指示器的便捷函数"""  
    recording_indicator.hide()

def switch_recording_to_processing():
    """切换录音指示器到文字处理状态的便捷函数"""
    recording_indicator.switch_to_processing()


# 测试代码
if __name__ == "__main__":
    def test_indicator():
        print("🎤 测试录音指示器")
        print("显示录音指示器 5 秒...")
        
        show_recording_indicator("Ctrl+M")
        
        # 等待5秒
        time.sleep(5)
        
        print("关闭录音指示器")
        hide_recording_indicator()
        
        time.sleep(1)
        print("测试完成")
    
    test_indicator()