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
            time.sleep(0.3)
            
            # 验证剪贴板内容
            clipboard_content = pyperclip.paste()
            if clipboard_content != text:
                logger.warning(f"⚠️ 剪贴板验证失败，期望: {text[:20]}，实际: {clipboard_content[:20]}")
                # 再次尝试
                pyperclip.copy(text)
                time.sleep(0.2)
            
            # 检查是否在macOS上
            import sys
            if sys.platform == 'darwin':
                # macOS特殊处理 - 使用多种方法尝试粘贴
                success = self._paste_macos(text)
                if not success:
                    logger.warning("⚠️ macOS自动输入失败，尝试备选方案...")
                    self._type_text_slowly(text)
            else:
                # 其他系统的标准粘贴
                logger.info("⌨️ 执行自动粘贴 (Cmd+V)")
                with self.keyboard.pressed(Key.cmd):
                    self.keyboard.press('v')
                    self.keyboard.release('v')
            
            # 等待粘贴完成
            time.sleep(0.5)
            
            # 恢复原始剪贴板内容（延迟恢复，避免干扰粘贴）
            if self.original_clipboard:
                time.sleep(0.5)
                try:
                    pyperclip.copy(self.original_clipboard)
                    logger.debug("📋 恢复原始剪贴板内容")
                except:
                    pass
            
            logger.info(f"✅ 自动输入完成: {text[:30]}...")
            
        except Exception as e:
            logger.error(f"❌ 自动输入失败: {e}")
            # 尝试恢复剪贴板
            try:
                if self.original_clipboard:
                    pyperclip.copy(self.original_clipboard)
            except:
                pass
    
    def _paste_macos(self, text):
        """macOS专用粘贴方法"""
        try:
            import subprocess
            
            # 方法1：使用osascript模拟粘贴
            logger.debug("🍎 尝试macOS粘贴方法1: osascript")
            
            # 先激活最前面的应用
            subprocess.run([
                'osascript', '-e',
                'tell application "System Events" to set frontProcess to first application process whose frontmost is true'
            ], capture_output=True, timeout=2)
            
            # 短暂延迟确保焦点
            time.sleep(0.2)
            
            # 执行粘贴
            subprocess.run([
                'osascript', '-e',
                'tell application "System Events" to keystroke "v" using command down'
            ], capture_output=True, timeout=2)
            
            logger.debug("✅ osascript粘贴命令已发送")
            return True
            
        except Exception as e:
            logger.debug(f"⚠️ macOS粘贴方法1失败: {e}")
            
            # 方法2：使用pynput标准方法
            try:
                logger.debug("🍎 尝试macOS粘贴方法2: pynput")
                # 多次尝试，增加成功率
                for i in range(2):
                    with self.keyboard.pressed(Key.cmd):
                        self.keyboard.press('v')
                        self.keyboard.release('v')
                    time.sleep(0.1)
                return True
            except Exception as e2:
                logger.debug(f"⚠️ macOS粘贴方法2失败: {e2}")
                return False
    
    def _type_text_slowly(self, text):
        """逐字符输入文本（备选方案）"""
        try:
            logger.info("⌨️ 使用逐字符输入模式...")
            for char in text:
                self.keyboard.type(char)
                time.sleep(0.01)  # 短暂延迟，避免输入太快
            logger.info("✅ 逐字符输入完成")
        except Exception as e:
            logger.error(f"❌ 逐字符输入失败: {e}")