#!/usr/bin/env python3

import tkinter as tk
from tkinter import messagebox
import pyperclip
import os
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SimpleTextEditor:
    def __init__(self):
        self.result = None
        self.root = None
        
    def show_editor(self, initial_text):
        """显示简化版编辑器"""
        logger.info("🎯 启动简化编辑器")
        
        try:
            # 第1步：创建窗口
            self.root = tk.Tk()
            logger.info("✅ Tk窗口创建成功")
            
            # 第2步：基本设置
            self.root.title("VibeScribe - 文本编辑器")
            self.root.geometry("600x400")
            logger.info("✅ 窗口基本设置完成")
            
            # 第3步：强制显示
            self._force_show()
            logger.info("✅ 窗口强制显示完成")
            
            # 第4步：创建界面
            self._create_simple_ui(initial_text)
            logger.info("✅ 界面创建完成")
            
            # 第5步：启动主循环
            logger.info("🔄 启动主循环...")
            self.root.mainloop()
            logger.info("✅ 主循环完成")
            
            return self.result
            
        except Exception as e:
            logger.error(f"❌ 简化编辑器错误: {e}")
            import traceback
            logger.error(f"详细错误: {traceback.format_exc()}")
            return 'error'
    
    def _force_show(self):
        """强制显示窗口"""
        try:
            # 居中显示
            self.root.update_idletasks()
            width = 600
            height = 400
            x = (self.root.winfo_screenwidth() // 2) - (width // 2)
            y = (self.root.winfo_screenheight() // 2) - (height // 2)
            self.root.geometry(f"{width}x{height}+{x}+{y}")
            
            # 强制置前
            self.root.lift()
            self.root.attributes('-topmost', True)
            self.root.focus_force()
            
            # 延迟取消置顶
            self.root.after(500, lambda: self.root.attributes('-topmost', False))
            
            logger.info("✅ 窗口强制显示设置完成")
        except Exception as e:
            logger.error(f"强制显示失败: {e}")
    
    def _create_simple_ui(self, initial_text):
        """创建简化界面"""
        try:
            # 标题
            title_label = tk.Label(self.root, text="📝 编辑您的文本", font=("Arial", 14, "bold"))
            title_label.pack(pady=10)
            
            # 文本编辑框
            self.text_widget = tk.Text(
                self.root, 
                wrap=tk.WORD,
                font=("Monaco", 12),
                padx=10,
                pady=10
            )
            self.text_widget.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
            
            # 插入文本
            self.text_widget.insert('1.0', initial_text)
            self.text_widget.focus_set()
            
            # 按钮区域
            button_frame = tk.Frame(self.root)
            button_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
            
            # 取消按钮
            cancel_btn = tk.Button(
                button_frame, 
                text="❌ 取消", 
                command=self._on_cancel,
                width=10
            )
            cancel_btn.pack(side=tk.LEFT)
            
            # 确定按钮
            confirm_btn = tk.Button(
                button_frame, 
                text="✅ 确定", 
                command=self._on_confirm,
                width=15
            )
            confirm_btn.pack(side=tk.RIGHT)
            
            # 绑定快捷键
            self.root.bind('<Command-Return>', lambda e: self._on_confirm())
            self.root.bind('<Escape>', lambda e: self._on_cancel())
            self.root.protocol("WM_DELETE_WINDOW", self._on_cancel)
            
            logger.info("✅ 简化界面创建完成")
            
        except Exception as e:
            logger.error(f"界面创建失败: {e}")
            raise
    
    def _on_confirm(self):
        """确定按钮"""
        try:
            text = self.text_widget.get('1.0', tk.END).strip()
            if text:
                pyperclip.copy(text)
                logger.info(f"✅ 文本已复制: {text[:50]}...")
            self.result = 'confirm'
            self.root.quit()
            self.root.destroy()
        except Exception as e:
            logger.error(f"确定操作失败: {e}")
    
    def _on_cancel(self):
        """取消按钮"""
        logger.info("❌ 用户取消编辑")
        self.result = 'cancel'
        self.root.quit()
        self.root.destroy()


def show_simple_editor(initial_text):
    """显示简化编辑器"""
    print("\n🎯 启动简化版自定义编辑器")
    print("⏱️  正在创建窗口...")
    
    try:
        editor = SimpleTextEditor()
        result = editor.show_editor(initial_text)
        print(f"✅ 编辑器完成，结果: {result}")
        return result
    except Exception as e:
        print(f"❌ 编辑器失败: {e}")
        logger.error(f"简化编辑器失败: {e}")
        return 'error'


# 测试
if __name__ == "__main__":
    test_text = "测试简化版编辑器\n支持基本的文本编辑功能"
    result = show_simple_editor(test_text)
    print(f"测试结果: {result}")