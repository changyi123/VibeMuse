import pyperclip
import time
from pynput import keyboard
from pynput.keyboard import Key, Controller as KeyboardController
from utils.logger import setup_logger

logger = setup_logger(__name__)

class KeyboardManager:
    def __init__(self):
        self.keyboard = KeyboardController()
        self.original_clipboard = ""
        
    def paste_text(self, text):
        if not text:
            logger.warning("⚠️ 没有文本需要粘贴")
            return
            
        try:
            # 保存原始剪贴板内容
            try:
                self.original_clipboard = pyperclip.paste()
                logger.debug(f"📋 保存原始剪贴板内容: {len(self.original_clipboard)} 字符")
            except Exception as e:
                logger.warning(f"⚠️ 无法读取剪贴板: {e}")
                self.original_clipboard = ""
            
            # 复制新文本到剪贴板
            pyperclip.copy(text)
            logger.info(f"📋 已复制文本到剪贴板: {text[:30]}...")
            
            # 等待剪贴板更新
            time.sleep(0.2)
            
            # 验证剪贴板内容
            clipboard_content = pyperclip.paste()
            if clipboard_content != text:
                logger.warning(f"⚠️ 剪贴板验证失败，期望: {text[:20]}，实际: {clipboard_content[:20]}")
            
            # 执行粘贴操作
            logger.info("⌨️ 执行自动粘贴 (Cmd+V)")
            with self.keyboard.pressed(Key.cmd):
                self.keyboard.press('v')
                self.keyboard.release('v')
            
            # 等待粘贴完成
            time.sleep(0.3)
            
            # 恢复原始剪贴板内容
            if self.original_clipboard:
                pyperclip.copy(self.original_clipboard)
                logger.debug("📋 恢复原始剪贴板内容")
            
            logger.info(f"✅ 自动输入成功: {text[:30]}...")
            
        except Exception as e:
            logger.error(f"❌ 自动输入失败: {e}")
            # 尝试恢复剪贴板
            try:
                if self.original_clipboard:
                    pyperclip.copy(self.original_clipboard)
            except:
                pass