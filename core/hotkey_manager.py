"""
热键管理器 - 支持跨平台的热键自定义
"""

import sys
import json
import os
from typing import Dict, List, Optional, Callable
from pynput import keyboard
from pynput.keyboard import Key, KeyCode
from utils.logger import setup_logger

logger = setup_logger(__name__)


class HotkeyManager:
    """统一的热键管理器，支持多平台和自定义热键"""
    
    # 预定义的热键组合
    PRESET_HOTKEYS = {
        'ctrl+m': {'modifiers': ['ctrl'], 'key': 'm', 'description': 'Ctrl+M (推荐)'},
        'ctrl+e': {'modifiers': ['ctrl'], 'key': 'e', 'description': 'Ctrl+E'},
        'ctrl+r': {'modifiers': ['ctrl'], 'key': 'r', 'description': 'Ctrl+R (录音Record)'},
        'alt+m': {'modifiers': ['alt'], 'key': 'm', 'description': 'Alt+M'},
        'alt+r': {'modifiers': ['alt'], 'key': 'r', 'description': 'Alt+R'},
        'shift+f1': {'modifiers': ['shift'], 'key': 'f1', 'description': 'Shift+F1'},
        'shift+f2': {'modifiers': ['shift'], 'key': 'f2', 'description': 'Shift+F2'},
        'ctrl+shift+m': {'modifiers': ['ctrl', 'shift'], 'key': 'm', 'description': 'Ctrl+Shift+M'},
        'ctrl+shift+r': {'modifiers': ['ctrl', 'shift'], 'key': 'r', 'description': 'Ctrl+Shift+R'},
        'ctrl+alt+m': {'modifiers': ['ctrl', 'alt'], 'key': 'm', 'description': 'Ctrl+Alt+M'},
    }
    
    # Windows特定热键
    WINDOWS_HOTKEYS = {
        'win+m': {'modifiers': ['win'], 'key': 'm', 'description': 'Win+M'},
        'win+r': {'modifiers': ['win'], 'key': 'r', 'description': 'Win+R'},
        'ctrl+space': {'modifiers': ['ctrl'], 'key': 'space', 'description': 'Ctrl+空格'},
        'alt+space': {'modifiers': ['alt'], 'key': 'space', 'description': 'Alt+空格'},
    }
    
    # macOS特定热键
    MACOS_HOTKEYS = {
        'cmd+m': {'modifiers': ['cmd'], 'key': 'm', 'description': 'Command+M'},
        'cmd+r': {'modifiers': ['cmd'], 'key': 'r', 'description': 'Command+R'},
        'cmd+shift+m': {'modifiers': ['cmd', 'shift'], 'key': 'm', 'description': 'Cmd+Shift+M'},
        'option+m': {'modifiers': ['alt'], 'key': 'm', 'description': 'Option+M (Mac)'},
    }
    
    # 功能键
    FUNCTION_KEYS = {
        'f1': {'modifiers': [], 'key': 'f1', 'description': 'F1'},
        'f2': {'modifiers': [], 'key': 'f2', 'description': 'F2'},
        'f3': {'modifiers': [], 'key': 'f3', 'description': 'F3'},
        'f4': {'modifiers': [], 'key': 'f4', 'description': 'F4'},
        'f5': {'modifiers': [], 'key': 'f5', 'description': 'F5'},
        'f6': {'modifiers': [], 'key': 'f6', 'description': 'F6'},
        'f7': {'modifiers': [], 'key': 'f7', 'description': 'F7'},
        'f8': {'modifiers': [], 'key': 'f8', 'description': 'F8'},
        'f9': {'modifiers': [], 'key': 'f9', 'description': 'F9'},
        'f10': {'modifiers': [], 'key': 'f10', 'description': 'F10'},
        'f11': {'modifiers': [], 'key': 'f11', 'description': 'F11'},
        'f12': {'modifiers': [], 'key': 'f12', 'description': 'F12'},
    }
    
    def __init__(self):
        self.current_hotkey = None
        self.modifier_keys_pressed = set()
        self.is_recording = False
        self.on_start_callback = None
        self.on_stop_callback = None
        self.keyboard_listener = None
        
        # 平台特定设置
        self.platform = sys.platform
        self.is_windows = self.platform == 'win32'
        self.is_macos = self.platform == 'darwin'
        self.is_linux = self.platform.startswith('linux')
        
    def get_available_hotkeys(self) -> Dict:
        """获取当前平台可用的热键列表"""
        hotkeys = self.PRESET_HOTKEYS.copy()
        hotkeys.update(self.FUNCTION_KEYS)
        
        if self.is_windows:
            hotkeys.update(self.WINDOWS_HOTKEYS)
        elif self.is_macos:
            hotkeys.update(self.MACOS_HOTKEYS)
            
        return hotkeys
    
    def parse_hotkey_string(self, hotkey_str: str) -> Optional[Dict]:
        """解析热键字符串，支持多种格式"""
        hotkey_str = hotkey_str.lower().strip()
        
        # 检查预定义热键
        available = self.get_available_hotkeys()
        if hotkey_str in available:
            return available[hotkey_str]
        
        # 尝试解析自定义热键 (例如: "ctrl+shift+a")
        parts = hotkey_str.split('+')
        if len(parts) >= 2:
            modifiers = []
            key = parts[-1]
            
            for part in parts[:-1]:
                part = part.strip()
                # 标准化修饰键名称
                if part in ['ctrl', 'control']:
                    modifiers.append('ctrl')
                elif part in ['alt', 'option']:
                    modifiers.append('alt')
                elif part in ['shift']:
                    modifiers.append('shift')
                elif part in ['cmd', 'command', 'super', 'win', 'windows']:
                    if self.is_macos:
                        modifiers.append('cmd')
                    elif self.is_windows:
                        modifiers.append('win')
                    else:
                        modifiers.append('super')
                else:
                    logger.warning(f"未知的修饰键: {part}")
                    
            if modifiers and key:
                return {
                    'modifiers': modifiers,
                    'key': key,
                    'description': hotkey_str.upper()
                }
        
        # 单键热键
        if len(parts) == 1 and parts[0]:
            return {
                'modifiers': [],
                'key': parts[0],
                'description': parts[0].upper()
            }
            
        return None
    
    def set_hotkey(self, hotkey_str: str) -> bool:
        """设置热键"""
        hotkey_config = self.parse_hotkey_string(hotkey_str)
        if not hotkey_config:
            logger.error(f"无效的热键格式: {hotkey_str}")
            return False
            
        self.current_hotkey = hotkey_config
        logger.info(f"设置热键: {hotkey_config['description']}")
        return True
    
    def validate_hotkey(self, hotkey_str: str) -> tuple[bool, str]:
        """验证热键是否有效并返回提示信息"""
        hotkey_config = self.parse_hotkey_string(hotkey_str)
        if not hotkey_config:
            return False, "无效的热键格式"
        
        # 检查系统保留热键
        dangerous_combinations = {
            'ctrl+c': '复制',
            'ctrl+v': '粘贴',
            'ctrl+x': '剪切',
            'ctrl+z': '撤销',
            'ctrl+s': '保存',
            'ctrl+a': '全选',
            'ctrl+w': '关闭窗口',
            'ctrl+q': '退出',
            'alt+f4': '关闭程序',
            'alt+tab': '切换窗口',
        }
        
        if self.is_macos:
            dangerous_combinations.update({
                'cmd+c': '复制',
                'cmd+v': '粘贴',
                'cmd+x': '剪切',
                'cmd+z': '撤销',
                'cmd+s': '保存',
                'cmd+a': '全选',
                'cmd+w': '关闭窗口',
                'cmd+q': '退出程序',
                'cmd+tab': '切换应用',
            })
        elif self.is_windows:
            dangerous_combinations.update({
                'win+l': '锁定屏幕',
                'win+d': '显示桌面',
                'win+tab': '任务视图',
            })
        
        hotkey_lower = hotkey_str.lower()
        if hotkey_lower in dangerous_combinations:
            return False, f"热键 {hotkey_str.upper()} 是系统保留快捷键（{dangerous_combinations[hotkey_lower]}），建议更换"
        
        return True, "热键有效"
    
    def check_key_match(self, key) -> bool:
        """检查按键是否匹配当前热键"""
        if not self.current_hotkey:
            return False
        
        target_key = self.current_hotkey['key']
        required_modifiers = set(self.current_hotkey['modifiers'])
        
        # 检查修饰键
        modifiers_match = required_modifiers == self.modifier_keys_pressed
        
        # 检查目标键
        key_match = False
        if hasattr(key, 'char') and key.char:
            key_match = key.char.lower() == target_key.lower()
        elif hasattr(key, 'name'):
            key_match = key.name.lower() == target_key.lower()
        # 特殊处理功能键
        elif isinstance(key, Key):
            key_name = str(key).replace('Key.', '').lower()
            key_match = key_name == target_key.lower()
            
        return modifiers_match and key_match
    
    def on_press(self, key):
        """按键按下事件"""
        try:
            # 更新修饰键状态
            if key in [Key.ctrl, Key.ctrl_l, Key.ctrl_r]:
                self.modifier_keys_pressed.add('ctrl')
            elif key in [Key.alt, Key.alt_l, Key.alt_r]:
                self.modifier_keys_pressed.add('alt')
            elif key in [Key.shift, Key.shift_l, Key.shift_r]:
                self.modifier_keys_pressed.add('shift')
            elif self.is_macos and key in [Key.cmd, Key.cmd_l, Key.cmd_r]:
                self.modifier_keys_pressed.add('cmd')
            elif self.is_windows and hasattr(Key, 'cmd') and key in [Key.cmd, Key.cmd_l, Key.cmd_r]:
                self.modifier_keys_pressed.add('win')
            
            # 检查热键匹配
            if self.check_key_match(key) and not self.is_recording:
                self.is_recording = True
                if self.on_start_callback:
                    self.on_start_callback()
                    
        except Exception as e:
            logger.error(f"按键处理错误: {e}")
    
    def on_release(self, key):
        """按键释放事件"""
        try:
            # 更新修饰键状态
            if key in [Key.ctrl, Key.ctrl_l, Key.ctrl_r]:
                self.modifier_keys_pressed.discard('ctrl')
            elif key in [Key.alt, Key.alt_l, Key.alt_r]:
                self.modifier_keys_pressed.discard('alt')
            elif key in [Key.shift, Key.shift_l, Key.shift_r]:
                self.modifier_keys_pressed.discard('shift')
            elif self.is_macos and key in [Key.cmd, Key.cmd_l, Key.cmd_r]:
                self.modifier_keys_pressed.discard('cmd')
            elif self.is_windows and hasattr(Key, 'cmd') and key in [Key.cmd, Key.cmd_l, Key.cmd_r]:
                self.modifier_keys_pressed.discard('win')
            
            # 检查是否应该停止录音
            if self.is_recording:
                # 如果热键的任何部分被释放，停止录音
                if not self.current_hotkey:
                    return
                    
                required_modifiers = set(self.current_hotkey['modifiers'])
                target_key = self.current_hotkey['key']
                
                # 检查修饰键是否仍然满足
                modifiers_released = required_modifiers - self.modifier_keys_pressed
                
                # 检查目标键是否释放
                key_released = False
                if hasattr(key, 'char') and key.char:
                    key_released = key.char.lower() == target_key.lower()
                elif hasattr(key, 'name'):
                    key_released = key.name.lower() == target_key.lower()
                
                if modifiers_released or key_released:
                    self.is_recording = False
                    if self.on_stop_callback:
                        self.on_stop_callback()
                        
        except Exception as e:
            logger.error(f"按键释放处理错误: {e}")
    
    def start_listening(self, on_start: Callable, on_stop: Callable):
        """开始监听热键"""
        self.on_start_callback = on_start
        self.on_stop_callback = on_stop
        
        if self.keyboard_listener:
            self.stop_listening()
            
        self.keyboard_listener = keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release
        )
        self.keyboard_listener.start()
        logger.info(f"开始监听热键: {self.current_hotkey['description'] if self.current_hotkey else '未设置'}")
    
    def stop_listening(self):
        """停止监听热键"""
        if self.keyboard_listener:
            self.keyboard_listener.stop()
            self.keyboard_listener = None
            logger.info("停止热键监听")
    
    def get_display_name(self, hotkey_str: str = None) -> str:
        """获取热键的显示名称"""
        if hotkey_str:
            config = self.parse_hotkey_string(hotkey_str)
            if config:
                return config['description']
            return hotkey_str.upper()
        
        if self.current_hotkey:
            return self.current_hotkey['description']
        
        return "未设置"
    
    def export_config(self) -> Dict:
        """导出热键配置"""
        if not self.current_hotkey:
            return {}
            
        # 重建热键字符串
        modifiers = self.current_hotkey['modifiers']
        key = self.current_hotkey['key']
        
        if modifiers:
            hotkey_str = '+'.join(modifiers + [key])
        else:
            hotkey_str = key
            
        return {
            'hotkey': hotkey_str,
            'description': self.current_hotkey['description']
        }
    
    def import_config(self, config: Dict) -> bool:
        """导入热键配置"""
        if 'hotkey' in config:
            return self.set_hotkey(config['hotkey'])
        return False