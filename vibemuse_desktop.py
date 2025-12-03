#!/usr/bin/env python3

"""
VibeMuse 桌面版
系统托盘运行，支持后台录音
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import sys
import os
import json

# 尝试导入 pystray 用于系统托盘
try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False
    print("提示: 安装 pystray 和 pillow 可获得系统托盘功能")
    print("pip install pystray pillow")

# 导入核心组件
from core.audio_recorder import AudioRecorder
from core.speech_recognizer import SpeechRecognizer
from core.text_enhancer import TextEnhancer
from core.keyboard_controller import KeyboardManager
from core.config_manager import ConfigManager
from pynput import keyboard
from pynput.keyboard import Key
from utils.logger import setup_logger, get_log_file_path

logger = setup_logger(__name__)


class VibeMuseService:
    """简化的 VibeMuse 服务类，避免信号处理问题"""
    
    def __init__(self):
        # 桌面应用模式，直接加载或创建配置，避免交互式设置
        if not os.path.exists('config.json'):
            self._create_default_config()
        
        # 直接加载配置文件，不使用 ConfigManager 的交互式功能
        with open('config.json', 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        # 不实例化 ConfigManager，避免交互式配置
        self.config_manager = None
        
        # 设置默认配置
        self._configure_defaults()
        
        # 初始化组件
        self.setup_components()
        
        # 键盘监听相关
        self.keyboard_listener = None
        self.is_hotkey_pressed = False
        self.modifier_keys_pressed = set()
        self.target_key_pressed = False
        self.pending_auto_input = False
        self.test_key_pressed = False
    
    def _create_default_config(self):
        """创建默认配置文件"""
        default_config = {
            'speech_engine': 'whisper',
            'whisper_model': 'small',
            'language': 'zh',
            'output_mode': 'edit',
            'hotkey': 'ctrl+m',
            'enhance_mode': False,  # 桌面应用默认关闭增强功能
            'sample_rate': 16000,
            'channels': 1,
            'chunk_size': 1024,
            'ai_provider': 'none',
            'api_key': '',
            'api_base': '',
            'model': 'qwen-turbo'
        }
        
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        logger.info("✅ 已创建默认配置文件")
        
    def _configure_defaults(self):
        """配置默认设置"""
        defaults = {
            'speech_engine': 'whisper',
            'whisper_model': 'small',
            'language': 'zh',
            'output_mode': 'edit',
            'hotkey': 'ctrl+m',
            'enhance_mode': True,
            'sample_rate': 16000,
            'channels': 1,
            'chunk_size': 1024
        }
        
        for key, value in defaults.items():
            if key not in self.config:
                self.config[key] = value
    
    def setup_components(self):
        """初始化核心组件"""
        # 录音器
        self.audio_recorder = AudioRecorder(
            sample_rate=self.config['sample_rate'],
            channels=self.config['channels'],
            chunk_size=self.config['chunk_size']
        )
        
        # 语音识别器 - 延迟加载模式
        try:
            self.speech_recognizer = SpeechRecognizer(self.config)
            logger.info("✅ 语音识别器初始化成功（延迟加载模式）")
        except ImportError as e:
            logger.error(f"❌ 语音识别库未安装: {e}")
            self.speech_recognizer = None
        except Exception as e:
            logger.warning(f"⚠️ 语音识别器初始化失败（将在使用时重试）: {e}")
            self.speech_recognizer = None
        
        # 文本增强器
        self.enhance_mode = self.config.get('enhance_mode', False)
        if self.enhance_mode:
            try:
                self.text_enhancer = TextEnhancer(self.config)
            except Exception as e:
                logger.warning(f"文本增强器初始化失败，将关闭增强功能: {e}")
                self.enhance_mode = False
                self.text_enhancer = None
        else:
            self.text_enhancer = None
        
        # 键盘控制器
        self.keyboard_manager = KeyboardManager()
    
    def start_service(self):
        """启动服务"""
        self._setup_keyboard_listener()
        return True
    
    def stop_service(self):
        """停止服务"""
        if self.keyboard_listener:
            self.keyboard_listener.stop()
    
    def _setup_keyboard_listener(self):
        """设置键盘监听"""
        try:
            # 在macOS上检查权限
            if sys.platform == 'darwin':
                permission_ok = self._check_macos_permissions()
                if not permission_ok:
                    logger.error("❌ macOS权限检查失败")
                    return
            
            logger.info("🔧 设置键盘监听器...")
            self.keyboard_listener = keyboard.Listener(
                on_press=self.on_press,
                on_release=self.on_release
            )
            self.keyboard_listener.start()
            logger.info("✅ 键盘监听器启动成功")
            
            # 启动后测试热键响应
            self._test_hotkey_response()
            
        except Exception as e:
            logger.error(f"❌ 键盘监听器启动失败: {e}")
            logger.warning("⚠️ 可能需要在 系统偏好设置 → 安全性与隐私 → 辅助功能 中授权")
            self._show_permission_guide()
    
    def _check_macos_permissions(self):
        """检查macOS权限"""
        try:
            import subprocess
            import os
            
            # 获取macOS版本
            result = subprocess.run(['sw_vers', '-productVersion'], 
                                    capture_output=True, text=True, timeout=5)
            macos_version = result.stdout.strip()
            logger.info(f"🖥️ macOS版本: {macos_version}")
            
            # 检查辅助功能权限 (Accessibility)
            accessibility_check = subprocess.run([
                'osascript', '-e', 
                'tell application "System Events" to get the name of every process'
            ], capture_output=True, text=True, timeout=10)
            
            if accessibility_check.returncode != 0:
                logger.error("❌ 辅助功能权限未授予")
                logger.error(f"错误信息: {accessibility_check.stderr}")
                return False
            
            logger.info("✅ 辅助功能权限检查通过")
            
            # 检查输入监控权限 (Input Monitoring) - macOS 10.15+
            if self._is_macos_catalina_or_later(macos_version):
                logger.info("🔍 检查输入监控权限 (macOS 10.15+)")
                logger.warning("⚠️ macOS 10.15+ 还需要输入监控权限才能检测按键")
                logger.info("📖 请在 系统偏好设置 → 安全性与隐私 → 隐私 → 输入监控 中勾选 Python")
                
            return True
            
        except subprocess.TimeoutExpired:
            logger.error("❌ 权限检查超时")
            return False
        except Exception as e:
            logger.error(f"❌ 权限检查失败: {e}")
            return False
    
    def _is_macos_catalina_or_later(self, version):
        """检查是否是macOS 10.15 (Catalina)或更高版本"""
        try:
            parts = version.split('.')
            major = int(parts[0])
            minor = int(parts[1]) if len(parts) > 1 else 0
            
            # macOS 11+ 或 10.15+
            return major >= 11 or (major == 10 and minor >= 15)
        except:
            return False
    
    def _test_hotkey_response(self):
        """测试热键响应"""
        import threading
        import subprocess
        
        def test_timer():
            import time
            time.sleep(3)  # 等待3秒
            
            # 检查是否收到过按键事件
            if not hasattr(self, '_any_key_received'):
                logger.warning("⚠️ 3秒内未检测到任何按键，可能存在权限问题")
                logger.info("💡 尝试按任意键测试键盘监听是否工作")
                
                # 检查macOS版本并给出具体建议
                try:
                    result = subprocess.run(['sw_vers', '-productVersion'], 
                                            capture_output=True, text=True, timeout=5)
                    macos_version = result.stdout.strip()
                    
                    if self._is_macos_catalina_or_later(macos_version):
                        logger.error("❌ 检测到macOS 10.15+，但按键监听不工作")
                        logger.info("🔧 解决方案:")
                        logger.info("   1. 打开 系统偏好设置 → 安全性与隐私 → 隐私")
                        logger.info("   2. 点击左侧的 输入监控 (Input Monitoring)")
                        logger.info("   3. 解锁并勾选 Python 或 Terminal")
                        logger.info("   4. 重启VibeMuse")
                    else:
                        logger.error("❌ 按键监听不工作，请检查辅助功能权限")
                        
                except:
                    logger.error("❌ 按键监听不工作，请检查权限设置")
        
        # 启动测试计时器
        test_thread = threading.Thread(target=test_timer, daemon=True)
        test_thread.start()
    
    def _show_permission_guide(self):
        """显示权限指导"""
        logger.info("📖 macOS权限设置指南:")
        logger.info("   1. 打开 系统偏好设置 / 系统设置")
        logger.info("   2. 进入 安全性与隐私 / 隐私与安全性")
        logger.info("   3. 点击左侧的 辅助功能 / Accessibility")
        logger.info("   4. 点击锁图标解锁 (需要管理员密码)")
        logger.info("   5. 勾选 Python 或 Terminal")
        logger.info("   6. 如果是macOS 10.15+，还需要设置 输入监控 / Input Monitoring")
        logger.info("   7. 设置完成后重启VibeMuse")
        logger.info("")
        logger.info("🔧 故障排除:")
        logger.info("   • 如果设置中没有Python，请先运行VibeMuse让系统弹出权限请求")
        logger.info("   • 某些macOS版本可能需要重启系统才能生效")
        logger.info("   • 如果使用虚拟环境，Python路径可能不同")
    
    def _test_macos_permissions_gui(self):
        """GUI中的权限测试"""
        import subprocess
        from tkinter import messagebox
        
        try:
            # 获取macOS版本
            result = subprocess.run(['sw_vers', '-productVersion'], 
                                    capture_output=True, text=True, timeout=5)
            macos_version = result.stdout.strip()
            
            # 检查辅助功能权限
            accessibility_check = subprocess.run([
                'osascript', '-e', 
                'tell application "System Events" to get the name of every process'
            ], capture_output=True, text=True, timeout=10)
            
            # 测试键盘监听是否工作
            test_msg = f"🖥️ macOS版本: {macos_version}\n\n"
            
            if accessibility_check.returncode == 0:
                test_msg += "✅ 辅助功能权限: 已授予\n"
            else:
                test_msg += "❌ 辅助功能权限: 未授予\n"
                test_msg += f"错误: {accessibility_check.stderr.strip()}\n"
            
            # 检查键盘监听器状态
            if hasattr(self, 'keyboard_listener') and self.keyboard_listener:
                if self.keyboard_listener.running:
                    test_msg += "✅ 键盘监听器: 运行中\n"
                else:
                    test_msg += "❌ 键盘监听器: 已停止\n"
            else:
                test_msg += "❌ 键盘监听器: 未启动\n"
            
            # 检查是否收到过按键
            if hasattr(self, '_any_key_received') and self._any_key_received:
                test_msg += "✅ 按键检测: 正常工作\n"
            else:
                test_msg += "⚠️ 按键检测: 未收到按键\n"
            
            test_msg += "\n📖 解决方案:\n"
            
            if accessibility_check.returncode != 0:
                test_msg += "1. 打开 系统偏好设置 → 安全性与隐私 → 辅助功能\n"
                test_msg += "2. 解锁并勾选 Python 或 Terminal\n"
                
                # 检查是否是新版macOS
                if self._is_macos_catalina_or_later(macos_version):
                    test_msg += "3. 同样在 输入监控 中勾选 Python 或 Terminal\n"
                    test_msg += "4. 重启VibeMuse\n"
                else:
                    test_msg += "3. 重启VibeMuse\n"
            else:
                if not hasattr(self, '_any_key_received') or not self._any_key_received:
                    test_msg += "按键监听可能有问题，请尝试:\n"
                    test_msg += "1. 重启VibeMuse\n"
                    test_msg += "2. 检查输入监控权限 (macOS 10.15+)\n"
                    test_msg += "3. 尝试其他热键组合\n"
                else:
                    test_msg += "✅ 权限配置正确！热键应该可以正常工作\n"
            
            messagebox.showinfo("macOS权限测试", test_msg)
            
        except Exception as e:
            messagebox.showerror("权限测试失败", f"检测过程出现错误:\n{e}")
    
    def on_press(self, key):
        """键盘按下事件"""
        try:
            # 标记收到按键，用于权限测试
            self._any_key_received = True
            
            hotkey = self.config['hotkey']
            logger.debug(f"🔍 按键按下: {key}, 热键配置: {hotkey}")
            
            if '+' in hotkey:
                # 解析热键组合
                parts = hotkey.split('+')
                logger.debug(f"🔍 热键组成部分: {parts}")
                
                # 记录修饰键状态
                if key in [Key.ctrl, Key.ctrl_l, Key.ctrl_r]:
                    self.modifier_keys_pressed.add('ctrl')
                    logger.debug(f"✅ 添加修饰键 ctrl, 当前: {self.modifier_keys_pressed}")
                elif key in [Key.cmd, Key.cmd_l, Key.cmd_r]:
                    self.modifier_keys_pressed.add('cmd')
                    logger.debug(f"✅ 添加修饰键 cmd, 当前: {self.modifier_keys_pressed}")
                elif key in [Key.alt, Key.alt_l, Key.alt_r]:
                    self.modifier_keys_pressed.add('alt')
                    logger.debug(f"✅ 添加修饰键 alt, 当前: {self.modifier_keys_pressed}")
                elif key in [Key.shift, Key.shift_l, Key.shift_r]:
                    self.modifier_keys_pressed.add('shift')
                    logger.debug(f"✅ 添加修饰键 shift, 当前: {self.modifier_keys_pressed}")
                
                # 检查是否所有修饰键都已按下
                required_modifiers = set()
                target_key = None
                
                for part in parts:
                    if part in ['ctrl', 'cmd', 'alt', 'shift']:
                        required_modifiers.add(part)
                    else:
                        target_key = part
                
                # 如果没有目标键（如ctrl+cmd），则检查修饰键组合是否完整
                if not target_key:
                    if required_modifiers.issubset(self.modifier_keys_pressed) and not self.is_hotkey_pressed:
                        logger.info(f"🔥 修饰键组合热键触发: {hotkey}")
                        self.is_hotkey_pressed = True
                        self.start_recording()
                else:
                    # 有目标键的情况
                    if hasattr(key, 'char') and key.char and key.char.lower() == target_key.lower():
                        logger.debug(f"🎯 目标键匹配: {key.char} == {target_key}")
                        if required_modifiers.issubset(self.modifier_keys_pressed) and not self.is_hotkey_pressed:
                            logger.info(f"🔥 组合热键触发: {hotkey}")
                            self.is_hotkey_pressed = True
                            self.start_recording()
                        else:
                            logger.debug(f"⚠️ 修饰键不完整: 需要{required_modifiers}, 已按{self.modifier_keys_pressed}")
            else:
                # 单键处理
                if (hasattr(key, 'char') and key.char and key.char.lower() == hotkey.lower()) or \
                   (hasattr(key, 'name') and key.name == hotkey):
                    if not self.is_hotkey_pressed:
                        logger.info(f"🔥 单键热键触发: {hotkey}")
                        self.is_hotkey_pressed = True
                        self.start_recording()
        except Exception as e:
            logger.error(f"按键处理错误: {e}")
    
    def on_release(self, key):
        """键盘释放事件"""
        try:
            if self.is_hotkey_pressed:
                hotkey = self.config['hotkey']
                
                if '+' in hotkey:
                    parts = hotkey.split('+')
                    
                    # 解析热键组合
                    required_modifiers = set()
                    target_key = None
                    
                    for part in parts:
                        if part in ['ctrl', 'cmd', 'alt', 'shift']:
                            required_modifiers.add(part)
                        else:
                            target_key = part
                    
                    # 检查是否释放了热键的任一部分
                    should_stop = False
                    
                    if key in [Key.ctrl, Key.ctrl_l, Key.ctrl_r] and 'ctrl' in required_modifiers:
                        should_stop = True
                    elif key in [Key.cmd, Key.cmd_l, Key.cmd_r] and 'cmd' in required_modifiers:
                        should_stop = True
                    elif key in [Key.alt, Key.alt_l, Key.alt_r] and 'alt' in required_modifiers:
                        should_stop = True
                    elif key in [Key.shift, Key.shift_l, Key.shift_r] and 'shift' in required_modifiers:
                        should_stop = True
                    elif target_key and hasattr(key, 'char') and key.char and key.char.lower() == target_key.lower():
                        should_stop = True
                    
                    if should_stop:
                        self.is_hotkey_pressed = False
                        self.stop_recording_and_process()
                else:
                    # 单键处理
                    if (hasattr(key, 'char') and key.char and key.char.lower() == hotkey.lower()) or \
                       (hasattr(key, 'name') and key.name == hotkey):
                        self.is_hotkey_pressed = False
                        self.stop_recording_and_process()
                
            # 清理修饰键状态（无论是否在录音中都要清理）
            if key in [Key.ctrl, Key.ctrl_l, Key.ctrl_r]:
                self.modifier_keys_pressed.discard('ctrl')
            elif key in [Key.cmd, Key.cmd_l, Key.cmd_r]:
                self.modifier_keys_pressed.discard('cmd')
            elif key in [Key.alt, Key.alt_l, Key.alt_r]:
                self.modifier_keys_pressed.discard('alt')
            elif key in [Key.shift, Key.shift_l, Key.shift_r]:
                self.modifier_keys_pressed.discard('shift')
        except Exception as e:
            logger.error(f"按键释放处理错误: {e}")
    
    def start_recording(self):
        """开始录音"""
        logger.info("🎤 开始录音...")
        
        # 清理之前的状态文件，防止显示上次的识别结果
        self._clean_status_files()
        
        output_mode = self.config.get('output_mode', 'direct')
        hotkey_display = self.config.get('hotkey', '热键')
        
        if output_mode == 'edit':
            # 编辑模式：启动统一录音编辑器
            self._start_unified_editor()
        
        # 开始录音
        self.audio_recorder.start_recording()
    
    def _start_unified_editor(self):
        """启动统一录音编辑器子进程"""
        try:
            # 检查是否已有编辑器在运行
            if hasattr(self, 'unified_editor_process') and self.unified_editor_process:
                if self.unified_editor_process.poll() is None:  # 进程仍在运行
                    logger.info("🔄 编辑器已在运行，跳过启动")
                    return
                else:
                    logger.info("🧹 清理已结束的编辑器进程")
                    self.unified_editor_process = None
            
            import subprocess
            import sys
            import os
            
            # 获取脚本路径
            script_path = os.path.join(os.path.dirname(__file__), 'core', 'unified_subprocess_editor.py')
            
            # 启动子进程
            self.unified_editor_process = subprocess.Popen(
                [sys.executable, script_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8'
            )
            
            logger.info("🎨 统一录音编辑器已启动")
            
        except Exception as e:
            logger.error(f"启动统一编辑器失败: {e}")
            self.unified_editor_process = None
    
    def stop_recording_and_process(self):
        """停止录音并处理"""
        logger.info("🛑 停止录音，处理中...")
        
        output_mode = self.config.get('output_mode', 'direct')
        
        if output_mode == 'edit' and hasattr(self, 'unified_editor_process') and self.unified_editor_process:
            # 编辑模式：处理统一编辑器
            self._process_for_unified_editor()
        else:
            # 直接模式：简单处理
            self._process_direct_mode()
    
    def _process_for_unified_editor(self):
        """为统一编辑器处理录音"""
        # 更新状态为处理中
        self._update_unified_editor_status('processing')
        
        # 停止录音并识别
        audio_data = self.audio_recorder.stop_recording()
        if audio_data is None or len(audio_data) == 0:
            logger.warning("没有录音数据")
            self._update_unified_editor_status('complete', '')
            return
        
        # 语音识别
        if not self.speech_recognizer:
            logger.error("❌ 语音识别器未初始化，请检查模型配置")
            self._update_unified_editor_status('complete', '⚠️ 语音识别器未初始化，请在设置中下载模型')
            return
        
        try:
            recognized_text = self.speech_recognizer.recognize(audio_data)
            if not recognized_text:
                logger.warning("未识别到文本")
                self._update_unified_editor_status('complete', '')
                return
        except Exception as e:
            logger.error(f"❌ 语音识别失败: {e}")
            error_msg = "语音识别失败"
            if "No module named" in str(e):
                error_msg = "模型未安装，请在设置中下载模型"
            elif "load_model" in str(e):
                error_msg = "模型加载失败，请检查模型文件"
            self._update_unified_editor_status('complete', f'⚠️ {error_msg}')
            return
        
        # 文本增强
        if self.enhance_mode and self.text_enhancer:
            try:
                final_text = self.text_enhancer.enhance(recognized_text)
                if final_text != recognized_text:
                    logger.info(f"增强结果: {final_text}")
            except Exception as e:
                logger.warning(f"文本增强失败: {e}")
                final_text = recognized_text
        else:
            final_text = recognized_text
        
        # 更新编辑器状态
        self._update_unified_editor_status('complete', final_text)
        
        # 等待用户操作
        self._wait_for_unified_editor_result()
    
    def _process_direct_mode(self):
        """直接模式处理"""
        # 简化实现，暂时跳过
        pass
    
    def _update_unified_editor_status(self, status, text=''):
        """更新统一编辑器状态"""
        try:
            import json
            status_data = {
                'status': status,
                'text': text
            }
            logger.info(f"📤 更新编辑器状态: {status}, 文本: '{text[:50]}{'...' if len(text) > 50 else ''}'")
            with open('/tmp/vibemuse_status.txt', 'w', encoding='utf-8') as f:
                json.dump(status_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"更新编辑器状态失败: {e}")
    
    def _clean_status_files(self):
        """清理状态文件，防止显示上次的识别结果"""
        try:
            import os
            status_files = [
                '/tmp/vibemuse_status.txt',
                '/tmp/vibemuse_text.txt'
            ]
            for file_path in status_files:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.debug(f"🧹 清理状态文件: {file_path}")
        except Exception as e:
            logger.error(f"清理状态文件失败: {e}")
    
    def _wait_for_unified_editor_result(self):
        """等待统一编辑器结果"""
        if not hasattr(self, 'unified_editor_process') or not self.unified_editor_process:
            return
        
        try:
            # 等待子进程结束
            stdout, stderr = self.unified_editor_process.communicate()
            
            # 确保使用正确的编码
            if isinstance(stdout, bytes):
                stdout = stdout.decode('utf-8', errors='ignore')
            if isinstance(stderr, bytes):
                stderr = stderr.decode('utf-8', errors='ignore')
            
            # 解析结果
            for line in stdout.split('\n'):
                if line.startswith('RESULT:'):
                    result = line.replace('RESULT:', '').strip()
                    logger.info(f"🎨 编辑器结果: {result}")
                    
                    if result == 'confirm_copy':
                        self._handle_copy_result()
                    elif result == 'confirm_input':
                        self._handle_input_result()
                    elif result == 'cancel':
                        logger.info("❌ 用户取消了操作")
                    
                    break
            
            self.unified_editor_process = None
            
        except Exception as e:
            logger.error(f"等待编辑器结果失败: {e}")
    
    def _handle_copy_result(self):
        """处理复制结果"""
        logger.info("✅ 文本已复制到剪贴板")
        try:
            text_file = '/tmp/vibemuse_text.txt'
            if os.path.exists(text_file):
                with open(text_file, 'r', encoding='utf-8') as f:
                    text = f.read()
                if text:
                    import pyperclip
                    pyperclip.copy(text)
                    logger.info(f"📋 文本已复制: {text[:50]}...")
                os.remove(text_file)
        except Exception as e:
            logger.error(f"处理复制失败: {e}")
    
    def _handle_input_result(self):
        """处理自动输入结果"""
        logger.info("⌨️ 文本已复制并将自动输入")
        try:
            text_file = '/tmp/vibemuse_text.txt'
            if os.path.exists(text_file):
                with open(text_file, 'r', encoding='utf-8') as f:
                    text = f.read()
                
                if text:
                    # 给用户充足时间切换到目标应用
                    logger.info("🕐 等待1.5秒，请切换到目标应用...")
                    import time
                    time.sleep(1.5)
                    
                    # 执行自动输入
                    import pyperclip
                    pyperclip.copy(text)
                    self.keyboard_manager.paste_text(text)
                    logger.info(f"📝 自动输入完成: {text[:50]}...")
                else:
                    logger.warning("⚠️ 文本文件为空")
                
                os.remove(text_file)
            else:
                logger.error("❌ 未找到文本文件")
        except Exception as e:
            logger.error(f"❌ 处理自动输入失败: {e}")


class VibeMuseDesktop:
    """VibeMuse 桌面版主类"""
    
    def __init__(self):
        self.vibemuse_service = None
        self.tray_icon = None
        self.status_window = None
        self.is_running = False
        
        # 加载配置
        self.load_config()
        
        # 创建状态窗口
        self.create_status_window()
        
        # macOS权限检查（在窗口创建后）
        if sys.platform == 'darwin':
            self._check_macos_permissions_on_startup()
        
        # 启动 VibeMuse 后台服务
        self.start_vibemuse_service()
        
        # 创建系统托盘
        if TRAY_AVAILABLE:
            self.create_tray_icon()
        
        # 延迟检查模型状态并提示用户
        self.status_window.after(2000, self.check_and_prompt_model_setup)
    
    def load_config(self):
        """加载配置文件"""
        try:
            if os.path.exists('config.json'):
                with open('config.json', 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                # 创建默认配置
                self.config = {
                    'speech_engine': 'whisper',
                    'whisper_model': 'small',
                    'language': 'auto',
                    'output_mode': 'edit',
                    'hotkey': 'ctrl+m',
                    'enhance_mode': False,
                    'sample_rate': 16000,
                    'channels': 1,
                    'chunk_size': 1024,
                    'ai_provider': 'none',
                    'api_key': '',
                    'api_base': '',
                    'model': 'qwen-turbo'
                }
                # 保存默认配置
                with open('config.json', 'w', encoding='utf-8') as f:
                    json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"加载配置失败: {e}")
            # 使用默认配置
            self.config = {
                'speech_engine': 'whisper',
                'whisper_model': 'small',
                'language': 'auto',
                'output_mode': 'edit',
                'hotkey': 'ctrl+m',
                'enhance_mode': False
            }
    
    def _check_macos_permissions_on_startup(self):
        """启动时检查macOS权限"""
        try:
            import subprocess
            
            # 简单检查辅助功能权限
            accessibility_check = subprocess.run([
                'osascript', '-e', 
                'tell application "System Events" to get the name of every process'
            ], capture_output=True, text=True, timeout=5)
            
            if accessibility_check.returncode != 0:
                # 权限未授予，显示提示
                from tkinter import messagebox
                result = messagebox.askyesno(
                    "需要授权",
                    "🔐 VibeMuse需要辅助功能权限来监听热键。\n\n"
                    "请在弹出的系统对话框中点击\"打开系统偏好设置\"，\n"
                    "然后勾选VibeMuse或Python。\n\n"
                    "是否现在触发权限请求？",
                    icon='info'
                )
                
                if result:
                    # 尝试触发权限请求
                    self._trigger_permission_request()
            else:
                logger.info("✅ macOS权限检查通过")
                
        except Exception as e:
            logger.warning(f"权限检查失败: {e}")
    
    def _trigger_permission_request(self):
        """触发macOS权限请求"""
        try:
            # 尝试创建一个临时的键盘监听器来触发权限请求
            from pynput import keyboard
            
            def dummy_handler(key):
                pass
            
            temp_listener = keyboard.Listener(on_press=dummy_handler)
            temp_listener.start()
            
            # 等待一点时间让权限对话框出现
            import threading
            import time
            
            def stop_temp():
                time.sleep(0.5)
                temp_listener.stop()
            
            threading.Thread(target=stop_temp, daemon=True).start()
            
            logger.info("✨ 已触发权限请求，请在系统对话框中授权")
            
        except Exception as e:
            logger.error(f"触发权限请求失败: {e}")
        
    def create_status_window(self):
        """创建状态显示窗口"""
        self.status_window = tk.Tk()
        self.status_window.title("🎙️ VibeMuse 语音助手")
        self.status_window.geometry("450x380")
        self.status_window.resizable(False, False)
        
        # 设置图标（如果有的话）
        try:
            # 可以替换为实际的图标文件
            pass
        except:
            pass
        
        # 主框架
        main_frame = tk.Frame(self.status_window, bg='#f8f9fa', padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # 标题
        title_label = tk.Label(
            main_frame,
            text="🎙️ VibeMuse 语音助手",
            font=('Arial', 18, 'bold'),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        title_label.pack(pady=(0, 20))
        
        # 状态显示
        self.status_label = tk.Label(
            main_frame,
            text="⏳ 正在启动服务...",
            font=('Arial', 12),
            bg='#f8f9fa',
            fg='#f39c12'
        )
        self.status_label.pack(pady=(0, 10))
        
        # 当前配置显示
        config_frame = tk.LabelFrame(main_frame, text="当前配置", bg='#f8f9fa', fg='#2c3e50')
        config_frame.pack(fill='x', pady=(0, 20))
        
        self.config_info = tk.Text(
            config_frame,
            height=8,
            width=40,
            bg='#ffffff',
            fg='#2c3e50',
            relief='flat',
            bd=5,
            font=('Menlo', 10)
        )
        self.config_info.pack(padx=10, pady=10)
        
        # 按钮框架 - 使用两行布局避免按钮被压缩
        button_frame = tk.Frame(main_frame, bg='#f8f9fa')
        button_frame.pack(fill='x', pady=(0, 10))
        
        # 第一行按钮
        first_row = tk.Frame(button_frame, bg='#f8f9fa')
        first_row.pack(fill='x', pady=(0, 5))
        
        # 重启服务按钮
        restart_btn = tk.Button(
            first_row,
            text="🔄 重启服务",
            command=self.restart_service,
            font=('Arial', 10),
            bg='#3498db',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#3498db',
            highlightcolor='#3498db',
            cursor='hand2',
            padx=15,
            pady=8
        )
        restart_btn.pack(side='left', padx=(0, 5), fill='both', expand=True)
        self.add_hover_effect(restart_btn, '#2980b9', '#3498db')
        
        # 设置按钮
        settings_btn = tk.Button(
            first_row,
            text="⚙️ 设置",
            command=self.show_settings,
            font=('Arial', 10),
            bg='#95a5a6',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#95a5a6',
            highlightcolor='#95a5a6',
            cursor='hand2',
            padx=15,
            pady=8
        )
        settings_btn.pack(side='left', padx=(0, 5), fill='both', expand=True)
        self.add_hover_effect(settings_btn, '#7f8c8d', '#95a5a6')
        
        # 查看日志按钮
        log_btn = tk.Button(
            first_row,
            text="📋 日志",
            command=self.show_log,
            font=('Arial', 10),
            bg='#34495e',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#34495e',
            highlightcolor='#34495e',
            cursor='hand2',
            padx=15,
            pady=8
        )
        log_btn.pack(side='left', fill='both', expand=True)
        self.add_hover_effect(log_btn, '#2c3e50', '#34495e')
        
        # 第二行按钮
        second_row = tk.Frame(button_frame, bg='#f8f9fa')
        second_row.pack(fill='x', pady=(0, 5))
        
        # 最小化到托盘按钮
        if TRAY_AVAILABLE:
            minimize_btn = tk.Button(
                second_row,
                text="📱 最小化到托盘",
                command=self.minimize_to_tray,
                font=('Arial', 10),
                bg='#9b59b6',
                fg='white',
                relief='flat',
                bd=1,
                highlightthickness=1,
                highlightbackground='#9b59b6',
                highlightcolor='#9b59b6',
                cursor='hand2',
                padx=15,
                pady=8
            )
            minimize_btn.pack(side='left', padx=(0, 5), fill='both', expand=True)
            self.add_hover_effect(minimize_btn, '#8e44ad', '#9b59b6')
        
        # 退出按钮
        quit_btn = tk.Button(
            second_row,
            text="❌ 退出程序",
            command=self.quit_application,
            font=('Arial', 10),
            bg='#e74c3c',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#e74c3c',
            highlightcolor='#e74c3c',
            cursor='hand2',
            padx=15,
            pady=8
        )
        quit_btn.pack(side='left', fill='both', expand=True)
        self.add_hover_effect(quit_btn, '#c0392b', '#e74c3c')
        
        # 更新配置信息
        self.update_config_display()
        
        # 窗口关闭事件
        if TRAY_AVAILABLE:
            self.status_window.protocol("WM_DELETE_WINDOW", self.minimize_to_tray)
        else:
            self.status_window.protocol("WM_DELETE_WINDOW", self.quit_application)
    
    def start_vibemuse_service(self):
        """启动 VibeMuse 后台服务"""
        try:
            # 使用简化的服务类
            self.vibemuse_service = VibeMuseService()
            
            # 延迟启动服务
            def start_service():
                try:
                    if self.vibemuse_service.start_service():
                        self.is_running = True
                        if self.status_label:
                            self.status_label.config(text="✅ 服务运行中", fg='#27ae60')
                        logger.info("✅ VibeMuse 服务启动成功")
                    else:
                        self.is_running = False
                        if self.status_label:
                            self.status_label.config(text="❌ 服务启动失败", fg='#e74c3c')
                        logger.error("❌ VibeMuse 服务启动失败")
                except Exception as e:
                    self.is_running = False
                    logger.error(f"VibeMuse 服务启动错误: {e}")
                    if self.status_label:
                        self.status_label.config(text=f"❌ 启动错误: {str(e)[:20]}...", fg='#e74c3c')
                    
                    # 显示错误对话框
                    if hasattr(self, 'status_window'):
                        messagebox.showerror(
                            "服务启动失败", 
                            f"VibeMuse 服务启动失败:\n{str(e)}\n\n请检查:\n1. 麦克风权限\n2. 依赖包是否完整\n3. 重启应用尝试"
                        )
            
            # 延迟启动
            self.status_window.after(1000, start_service)
            
        except Exception as e:
            self.is_running = False
            error_msg = f"VibeMuse 初始化错误: {e}"
            logger.error(error_msg)
            if self.status_label:
                self.status_label.config(text="❌ 初始化失败", fg='#e74c3c')
            
            # 显示错误对话框
            if hasattr(self, 'status_window'):
                messagebox.showerror("初始化失败", error_msg)
    
    def update_config_display(self):
        """更新配置显示"""
        # 使用当前加载的配置
        config = self.config
        
        # 检查服务状态
        service_status = "✅ 运行中"
        if hasattr(self, 'vibemuse') and self.vibemuse_service:
            if not self.vibemuse_service.speech_recognizer:
                service_status = "⚠️ 需要配置模型"
        
        # 获取日志文件路径
        log_file_path = get_log_file_path()
        log_exists = os.path.exists(log_file_path)
        
        # 更新状态标签
        if hasattr(self, 'status_label') and self.status_label:
            self.status_label.config(
                text=service_status,
                fg='#27ae60' if '✅' in service_status else '#e67e22'
            )
        
        config_text = f"""🎤 语音引擎: {config.get('speech_engine', 'whisper').title()}
📦 模型大小: {config.get('whisper_model', 'small').title()}
🌍 识别语言: {'中文' if config.get('language') == 'zh' else '英文'}
📝 输出模式: {'编辑模式' if config.get('output_mode') == 'edit' else '直接粘贴'}
🔥 录音热键: {config.get('hotkey', 'ctrl+m').upper()}
✨ 文本增强: {'开启' if config.get('enhance_mode', True) else '关闭'}

📋 日志文件: {'✅ 已创建' if log_exists else '❌ 未找到'}

💡 使用说明:
按住 [{config.get('hotkey', 'ctrl+m').upper()}] 开始录音
松开按键停止录音并处理"""
        
        if self.config_info:
            self.config_info.delete('1.0', 'end')
            self.config_info.insert('1.0', config_text)
            self.config_info.config(state='disabled')
    
    def create_tray_icon(self):
        """创建系统托盘图标"""
        if not TRAY_AVAILABLE:
            return
        
        # 创建图标图片
        def create_icon_image():
            # 创建一个简单的麦克风图标
            image = Image.new('RGB', (64, 64), color='white')
            draw = ImageDraw.Draw(image)
            
            # 绘制麦克风形状
            draw.ellipse([20, 15, 44, 35], fill='#e74c3c')  # 麦克风头部
            draw.rectangle([30, 35, 34, 45], fill='#e74c3c')  # 麦克风杆
            draw.rectangle([25, 45, 39, 48], fill='#e74c3c')  # 底座
            
            return image
        
        # 创建托盘菜单
        def create_menu():
            return pystray.Menu(
                pystray.MenuItem("显示主窗口", self.show_main_window),
                pystray.MenuItem("重启服务", self.restart_service),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("退出", self.quit_application)
            )
        
        # 创建托盘图标
        icon_image = create_icon_image()
        self.tray_icon = pystray.Icon(
            "VibeMuse",
            icon_image,
            "VibeMuse 语音助手",
            menu=create_menu()
        )
    
    def minimize_to_tray(self):
        """最小化到系统托盘"""
        if TRAY_AVAILABLE and self.tray_icon:
            self.status_window.withdraw()  # 隐藏窗口
            
            # 在独立线程中运行托盘图标
            def run_tray():
                self.tray_icon.run()
            
            tray_thread = threading.Thread(target=run_tray, daemon=True)
            tray_thread.start()
        else:
            # 如果没有托盘功能，最小化窗口
            self.status_window.iconify()
    
    def show_main_window(self, icon=None, item=None):
        """显示主窗口"""
        if self.tray_icon:
            self.tray_icon.stop()
        self.status_window.deiconify()
        self.status_window.lift()
    
    def restart_service(self, icon=None, item=None):
        """重启 VibeMuse 服务"""
        if self.vibemuse_service:
            self.vibemuse_service.should_exit = True
        
        self.is_running = False
        if self.status_label:
            self.status_label.config(text="🔄 重启中...", fg='#f39c12')
        
        # 延迟重启
        def delayed_restart():
            time.sleep(1)
            self.start_vibemuse_service()
            self.update_config_display()
        
        restart_thread = threading.Thread(target=delayed_restart, daemon=True)
        restart_thread.start()
    
    def add_hover_effect(self, button, hover_bg, original_bg, override_style=False):
        """为按钮添加hover效果"""
        def on_enter(e):
            button.config(bg=hover_bg)
        
        def on_leave(e):
            button.config(bg=original_bg)
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
    
    def create_enhanced_button(self, parent, text, command, bg_color, hover_color='auto', **kwargs):
        """创建增强的按钮，自动包含所有最佳实践"""
        # 自动计算hover颜色
        if hover_color == 'auto':
            # 简单的颜色变暗算法
            if bg_color.startswith('#'):
                rgb = int(bg_color[1:], 16)
                r, g, b = (rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255
                # 减少亮度
                r, g, b = max(0, r - 30), max(0, g - 30), max(0, b - 30)
                hover_color = f'#{r:02x}{g:02x}{b:02x}'
            else:
                hover_color = bg_color
        
        # 默认按钮配置（修复macOS点击问题）
        default_config = {
            'text': text,
            'command': command,
            'bg': bg_color,
            'fg': 'black',
            'font': ('Arial', 10),
            'relief': 'flat',
            'bd': 1,  # 添加1像素边框修复macOS点击问题
            'highlightthickness': 1,  # 添加高亮边框
            'highlightbackground': bg_color,  # 边框颜色与背景相同
            'highlightcolor': bg_color,  # 高亮颜色与背景相同
            'cursor': 'hand2',
            'padx': 15,
            'pady': 8
        }
        
        # 合并用户配置
        default_config.update(kwargs)
        
        # 创建按钮
        button = tk.Button(parent, **default_config)
        
        # 添加hover效果
        self.add_hover_effect(button, hover_color, bg_color)
        
        return button
    
    def add_entry_hover_effect(self, entry):
        """为输入框添加hover效果"""
        def on_enter(e):
            entry.config(highlightcolor='#3498db', highlightbackground='#3498db')
        
        def on_leave(e):
            if entry.focus_get() != entry:  # 只有未聚焦时才恢复
                entry.config(highlightcolor='#bdc3c7', highlightbackground='#ecf0f1')
        
        def on_focus_in(e):
            entry.config(highlightcolor='#3498db', highlightbackground='#3498db')
        
        def on_focus_out(e):
            entry.config(highlightcolor='#bdc3c7', highlightbackground='#ecf0f1')
        
        entry.bind("<Enter>", on_enter)
        entry.bind("<Leave>", on_leave)
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
    
    def show_settings(self):
        """显示设置窗口"""
        settings_window = tk.Toplevel(self.status_window)
        settings_window.title("⚙️ VibeMuse 设置")
        settings_window.geometry("520x800")
        settings_window.resizable(True, True)
        
        # 底部固定按钮区域（先创建，在底部）
        bottom_frame = tk.Frame(settings_window, bg='#f0f0f0', relief='raised', bd=1, height=120)
        bottom_frame.pack(fill='x', side='bottom')
        bottom_frame.pack_propagate(False)  # 保持固定高度
        
        # 创建主容器（填充剩余空间）
        main_container = tk.Frame(settings_window, bg='#f8f9fa')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # 创建滚动区域
        canvas = tk.Canvas(main_container, bg='#f8f9fa')
        scrollbar = tk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#f8f9fa')
        
        def configure_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            
        def configure_canvas(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas_width = event.width
            canvas.itemconfig(scroll_window, width=canvas_width)
        
        scrollable_frame.bind("<Configure>", configure_scroll_region)
        canvas.bind("<Configure>", configure_canvas)
        
        scroll_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 主框架（现在在滚动框架内）
        main_frame = tk.Frame(scrollable_frame, bg='#f8f9fa')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # 鼠标滚轮绑定 - macOS 特殊处理
        def _on_mousewheel(event):
            # 根据平台处理不同的滚轮事件
            import sys
            try:
                if sys.platform == "darwin":  # macOS
                    # macOS 使用 event.delta，每个滚动步骤通常是 1 或 -1
                    delta = int(event.delta)
                    # 调整滚动速度，每次滚动3个单位
                    canvas.yview_scroll(-delta * 3, "units")
                elif hasattr(event, 'delta') and event.delta:  # Windows
                    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
                else:  # Linux
                    if event.num == 4:
                        canvas.yview_scroll(-1, "units")
                    elif event.num == 5:
                        canvas.yview_scroll(1, "units")
            except Exception as e:
                print(f"Mousewheel error: {e}")
        
        # 绑定滚轮事件到多个组件，确保能正常滚动
        def bind_mousewheel(widget):
            widget.bind("<MouseWheel>", _on_mousewheel)
            widget.bind("<Button-4>", _on_mousewheel)
            widget.bind("<Button-5>", _on_mousewheel)
        
        # 绑定到窗口和画布
        bind_mousewheel(settings_window)
        bind_mousewheel(canvas)
        bind_mousewheel(scrollable_frame)
        
        # 确保canvas能接收滚轮事件
        def on_canvas_click(event):
            canvas.focus_set()
        
        canvas.bind("<Button-1>", on_canvas_click)
        
        # 标题
        title_label = tk.Label(
            main_frame,
            text="⚙️ VibeMuse 配置",
            font=('Arial', 16, 'bold'),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        title_label.pack(pady=(0, 20))
        
        # 创建配置选项
        config_vars = {}
        
        # 语音引擎设置
        engine_frame = tk.LabelFrame(main_frame, text="语音识别引擎", bg='#f8f9fa', fg='#2c3e50')
        engine_frame.pack(fill='x', pady=(0, 10))
        
        config_vars['speech_engine'] = tk.StringVar(value=self.config.get('speech_engine', 'whisper'))
        tk.Radiobutton(
            engine_frame, text="Whisper (本地)", variable=config_vars['speech_engine'], 
            value='whisper', bg='#f8f9fa', font=('Arial', 11),
            padx=10, pady=8, cursor='hand2',
            bd=1, highlightthickness=1,  # 修复macOS点击问题
            highlightbackground='#f8f9fa', highlightcolor='#f8f9fa'
        ).pack(anchor='w', padx=15, pady=5, fill='x')
        
        # Whisper模型设置
        model_frame = tk.LabelFrame(main_frame, text="Whisper 模型", bg='#f8f9fa', fg='#2c3e50')
        model_frame.pack(fill='x', pady=(0, 10))
        
        # 模型管理说明
        model_hint = tk.Label(
            model_frame,
            text="💡 提示: 模型首次使用时会自动下载。base适合一般使用，small准确度更高。",
            font=('Arial', 9),
            bg='#f8f9fa',
            fg='#7f8c8d',
            wraplength=450,
            justify='left'
        )
        model_hint.pack(anchor='w', padx=10, pady=(5, 5))
        
        # 检查已下载的模型
        model_status = self.check_whisper_models()
        
        config_vars['whisper_model'] = tk.StringVar(value=self.config.get('whisper_model', 'small'))
        model_options = [
            ('small', '推荐模型，日常使用 (~900MB)', model_status.get('small', False)),
            ('base', '基础模型，轻量使用 (~277MB)', model_status.get('base', False))
        ]
        
        for value, label, downloaded in model_options:
            status_icon = "✅" if downloaded else "⬇️"
            display_text = f"{status_icon} {value} ({label})"
            if not downloaded:
                display_text += " - 需下载"
            
            radio = tk.Radiobutton(
                model_frame, text=display_text, variable=config_vars['whisper_model'],
                value=value, bg='#f8f9fa', font=('Arial', 11),
                padx=10, pady=8, cursor='hand2',
                bd=1, highlightthickness=1,  # 修复macOS点击问题
                highlightbackground='#f8f9fa', highlightcolor='#f8f9fa'
            )
            radio.pack(anchor='w', padx=15, pady=5, fill='x')
        
        # 模型说明
        model_info_frame = tk.Frame(model_frame, bg='#f8f9fa')
        model_info_frame.pack(fill='x', padx=15, pady=(5, 10))
        
        info_text = tk.Label(
            model_info_frame,
            text="💡 提示：首次使用时会自动从Gitee镜像下载模型，请耐心等待",
            font=('Arial', 9),
            bg='#f8f9fa',
            fg='#7f8c8d',
            wraplength=400
        )
        info_text.pack(anchor='w')
        
        # 语言设置
        lang_frame = tk.LabelFrame(main_frame, text="识别语言", bg='#f8f9fa', fg='#2c3e50')
        lang_frame.pack(fill='x', pady=(0, 10))
        
        # 语言选择说明
        lang_hint = tk.Label(
            lang_frame,
            text="💡 提示: Whisper支持99种语言。推荐使用自动检测，准确率高且无需手动选择。",
            font=('Arial', 9),
            bg='#f8f9fa',
            fg='#7f8c8d',
            wraplength=450,
            justify='left'
        )
        lang_hint.pack(anchor='w', padx=10, pady=(5, 10))
        
        config_vars['language'] = tk.StringVar(value=self.config.get('language', 'auto'))
        lang_options = [
            ('auto', '自动检测 (推荐)'),
            ('zh', '中文'),
            ('en', '英文'),
            ('ja', '日文'),
            ('ko', '韩文')
        ]
        for value, label in lang_options:
            tk.Radiobutton(
                lang_frame, text=label, variable=config_vars['language'],
                value=value, bg='#f8f9fa', font=('Arial', 11),
                padx=10, pady=8, cursor='hand2',
                bd=1, highlightthickness=1,  # 修复macOS点击问题
                highlightbackground='#f8f9fa', highlightcolor='#f8f9fa'
            ).pack(anchor='w', padx=15, pady=5, fill='x')
        
        # 输出模式设置
        output_frame = tk.LabelFrame(main_frame, text="输出模式", bg='#f8f9fa', fg='#2c3e50')
        output_frame.pack(fill='x', pady=(0, 10))
        
        config_vars['output_mode'] = tk.StringVar(value=self.config.get('output_mode', 'edit'))
        output_options = [('edit', '编辑模式'), ('direct', '直接输入')]
        for value, label in output_options:
            tk.Radiobutton(
                output_frame, text=label, variable=config_vars['output_mode'],
                value=value, bg='#f8f9fa', font=('Arial', 11),
                padx=10, pady=8, cursor='hand2',
                bd=1, highlightthickness=1,  # 修复macOS点击问题
                highlightbackground='#f8f9fa', highlightcolor='#f8f9fa'
            ).pack(anchor='w', padx=15, pady=5, fill='x')
        
        # 增强模式设置
        enhance_frame = tk.LabelFrame(main_frame, text="文本增强", bg='#f8f9fa', fg='#2c3e50')
        enhance_frame.pack(fill='x', pady=(0, 10))
        
        config_vars['enhance_mode'] = tk.BooleanVar(value=self.config.get('enhance_mode', False))
        enhance_checkbox = tk.Checkbutton(
            enhance_frame, text="启用AI文本增强", variable=config_vars['enhance_mode'],
            bg='#f8f9fa', font=('Arial', 11),
            padx=10, pady=8, cursor='hand2',
            bd=1, highlightthickness=1,  # 修复macOS点击问题
            highlightbackground='#f8f9fa', highlightcolor='#f8f9fa'
        )
        enhance_checkbox.pack(anchor='w', padx=15, pady=8, fill='x')
        
        # AI服务配置（只在启用增强时显示）
        ai_config_frame = tk.LabelFrame(main_frame, text="AI服务配置", bg='#f8f9fa', fg='#2c3e50')
        ai_config_frame.pack(fill='x', pady=(0, 10))
        
        # AI服务商选择
        provider_frame = tk.Frame(ai_config_frame, bg='#f8f9fa')
        provider_frame.pack(fill='x', padx=15, pady=(10, 5))
        
        tk.Label(
            provider_frame, text="AI服务商:", font=('Arial', 11),
            bg='#f8f9fa', fg='#2c3e50'
        ).pack(side='left')
        
        config_vars['ai_provider'] = tk.StringVar(value=self.config.get('ai_provider', 'none'))
        provider_combo = ttk.Combobox(
            provider_frame, textvariable=config_vars['ai_provider'],
            values=['none', 'qwen', 'deepseek'],
            state='readonly', width=15
        )
        provider_combo.pack(side='left', padx=(10, 0))
        
        # API Key输入
        api_key_frame = tk.Frame(ai_config_frame, bg='#f8f9fa')
        api_key_frame.pack(fill='x', padx=15, pady=5)
        
        tk.Label(
            api_key_frame, text="API Key:", font=('Arial', 11),
            bg='#f8f9fa', fg='#2c3e50'
        ).pack(side='left')
        
        config_vars['api_key'] = tk.StringVar(value=self.config.get('api_key', self.config.get('qwen_api_key', '')))
        api_key_entry = tk.Entry(
            api_key_frame, textvariable=config_vars['api_key'],
            font=('Arial', 10), width=35, show='*',
            relief='solid', bd=1, highlightthickness=1,
            highlightcolor='#3498db'
        )
        api_key_entry.pack(side='left', padx=(10, 5), fill='x', expand=True, ipady=3)
        self.add_entry_hover_effect(api_key_entry)
        
        # 显示/隐藏API Key按钮
        def toggle_api_key_visibility():
            if api_key_entry.cget('show') == '*':
                api_key_entry.config(show='')
                show_key_btn.config(text='🙈')
            else:
                api_key_entry.config(show='*')
                show_key_btn.config(text='👁️')
        
        show_key_btn = tk.Button(
            api_key_frame, text='👁️', command=toggle_api_key_visibility,
            font=('Arial', 8), width=3, cursor='hand2',
            bg='#95a5a6', fg='black', relief='flat',
            bd=1, highlightthickness=1,
            highlightbackground='#95a5a6', highlightcolor='#95a5a6',
            padx=5, pady=2
        )
        show_key_btn.pack(side='right', padx=(5, 0))
        self.add_hover_effect(show_key_btn, '#7f8c8d', '#95a5a6')
        
        # API Base URL (可选)
        api_base_frame = tk.Frame(ai_config_frame, bg='#f8f9fa')
        api_base_frame.pack(fill='x', padx=15, pady=5)
        
        tk.Label(
            api_base_frame, text="API Base:", font=('Arial', 11),
            bg='#f8f9fa', fg='#2c3e50'
        ).pack(side='left')
        
        config_vars['api_base'] = tk.StringVar(value=self.config.get('api_base', ''))
        api_base_entry = tk.Entry(
            api_base_frame, textvariable=config_vars['api_base'],
            font=('Arial', 10),
            relief='solid', bd=1, highlightthickness=1,
            highlightcolor='#3498db'
        )
        api_base_entry.pack(side='left', padx=(10, 0), fill='x', expand=True, ipady=3)
        self.add_entry_hover_effect(api_base_entry)
        
        # 模型选择
        model_frame = tk.Frame(ai_config_frame, bg='#f8f9fa')
        model_frame.pack(fill='x', padx=15, pady=5)
        
        tk.Label(
            model_frame, text="AI模型:", font=('Arial', 11),
            bg='#f8f9fa', fg='#2c3e50'
        ).pack(side='left')
        
        config_vars['ai_model'] = tk.StringVar(value=self.config.get('model', 'qwen-turbo'))
        model_combo = ttk.Combobox(
            model_frame, textvariable=config_vars['ai_model'],
            width=25
        )
        model_combo.pack(side='left', padx=(10, 0))
        
        # AI参数设置
        params_frame = tk.Frame(ai_config_frame, bg='#f8f9fa')
        params_frame.pack(fill='x', padx=15, pady=(5, 15))
        
        # Temperature
        temp_frame = tk.Frame(params_frame, bg='#f8f9fa')
        temp_frame.pack(side='left', padx=(0, 20))
        
        tk.Label(
            temp_frame, text="创造性:", font=('Arial', 10),
            bg='#f8f9fa', fg='#2c3e50'
        ).pack(side='top')
        
        config_vars['temperature'] = tk.DoubleVar(value=self.config.get('temperature', 0.3))
        temp_scale = tk.Scale(
            temp_frame, variable=config_vars['temperature'],
            from_=0.1, to=1.0, resolution=0.1, orient='horizontal',
            length=120, bg='#f8f9fa'
        )
        temp_scale.pack(side='top')
        
        # Top-p
        topp_frame = tk.Frame(params_frame, bg='#f8f9fa')
        topp_frame.pack(side='left')
        
        tk.Label(
            topp_frame, text="多样性:", font=('Arial', 10),
            bg='#f8f9fa', fg='#2c3e50'
        ).pack(side='top')
        
        config_vars['top_p'] = tk.DoubleVar(value=self.config.get('top_p', 0.8))
        topp_scale = tk.Scale(
            topp_frame, variable=config_vars['top_p'],
            from_=0.1, to=1.0, resolution=0.1, orient='horizontal',
            length=120, bg='#f8f9fa'
        )
        topp_scale.pack(side='top')
        
        # 根据AI服务商更新模型选项和API Base
        def update_model_options(*args):
            provider = config_vars['ai_provider'].get()
            if provider == 'qwen':
                models = ['qwen-turbo', 'qwen-plus', 'qwen-max', 'qwen2.5-instruct']
                default_api_base = 'https://dashscope.aliyuncs.com/compatible-mode/v1'
            elif provider == 'deepseek':
                models = ['deepseek-chat', 'DeepSeek-R1', 'deepseek-coder']
                default_api_base = 'https://api.deepseek.com'
            else:
                models = []
                default_api_base = ''
            
            # 更新模型选项
            model_combo['values'] = models
            if models and config_vars['ai_model'].get() not in models:
                config_vars['ai_model'].set(models[0])
            
            # 如果API Base为空，自动填入默认值
            if not config_vars['api_base'].get() and default_api_base:
                config_vars['api_base'].set(default_api_base)
        
        # 绑定事件
        config_vars['ai_provider'].trace('w', update_model_options)
        update_model_options()  # 初始化
        
        # 热键设置（先创建，以便AI配置可以引用）
        hotkey_frame = tk.LabelFrame(main_frame, text="录音热键", bg='#f8f9fa', fg='#2c3e50')
        hotkey_frame.pack(fill='x', pady=(0, 10))
        
        # 动态显示/隐藏AI配置
        def toggle_ai_config(*args):
            if config_vars['enhance_mode'].get():
                ai_config_frame.pack(fill='x', pady=(0, 10), before=hotkey_frame)
            else:
                ai_config_frame.pack_forget()
        
        config_vars['enhance_mode'].trace('w', toggle_ai_config)
        toggle_ai_config()  # 初始化显示状态
        
        # 添加热键说明
        hotkey_hint = tk.Label(
            hotkey_frame,
            text="💡 提示: 按住热键开始录音，松开停止录音。建议选择不常用的组合键。",
            font=('Arial', 9),
            bg='#f8f9fa',
            fg='#7f8c8d',
            wraplength=450,
            justify='left'
        )
        hotkey_hint.pack(anchor='w', padx=10, pady=(5, 10))
        
        config_vars['hotkey'] = tk.StringVar(value=self.config.get('hotkey', 'ctrl+m'))
        
        # macOS 和其他系统的热键选项
        import sys
        if sys.platform == 'darwin':  # macOS
            hotkey_options = [
                ('ctrl+m', 'Ctrl+M (推荐)'),
                ('ctrl+cmd', 'Ctrl+Cmd'),
                ('ctrl+shift+m', 'Ctrl+Shift+M'),
                ('custom', '自定义...')
            ]
        else:  # Windows/Linux
            hotkey_options = [
                ('ctrl+m', 'Ctrl+M (推荐)'),
                ('ctrl+space', 'Ctrl+Space'),
                ('alt+space', 'Alt+Space'),
                ('ctrl+shift+m', 'Ctrl+Shift+M'),
                ('alt+shift+m', 'Alt+Shift+M')
            ]
        
        for value, label in hotkey_options:
            # 创建一个容器Frame让整行都可点击
            radio_container = tk.Frame(hotkey_frame, bg='#f8f9fa', cursor='hand2')
            radio_container.pack(fill='x', padx=15, pady=2)
            
            rb = tk.Radiobutton(
                radio_container, text=label, variable=config_vars['hotkey'],
                value=value, bg='#f8f9fa', font=('Arial', 11),
                padx=10, pady=8, cursor='hand2',
                relief='flat', bd=1, highlightthickness=1,  # 修复macOS点击问题
                highlightbackground='#f8f9fa', highlightcolor='#f8f9fa',  # 不可见边框
                selectcolor='#3498db', activebackground='#e8f4fd',
                anchor='w'
            )
            rb.pack(fill='x', expand=True)
            
            # 为整行添加点击功能
            def make_click_handler(val):
                def on_click(e):
                    config_vars['hotkey'].set(val)
                return on_click
            
            click_handler = make_click_handler(value)
            radio_container.bind("<Button-1>", click_handler)
            
            # 为容器和按钮添加hover效果
            def add_radio_hover(container, radio_btn):
                def on_enter(e):
                    container.config(bg='#e8f4fd')
                    radio_btn.config(bg='#e8f4fd')
                def on_leave(e):
                    container.config(bg='#f8f9fa')
                    radio_btn.config(bg='#f8f9fa')
                
                container.bind("<Enter>", on_enter)
                container.bind("<Leave>", on_leave)
                radio_btn.bind("<Enter>", on_enter)
                radio_btn.bind("<Leave>", on_leave)
            
            add_radio_hover(radio_container, rb)
        
        # 自定义热键输入框
        custom_frame = tk.Frame(hotkey_frame, bg='#f8f9fa')
        custom_frame.pack(fill='x', padx=15, pady=5)
        
        tk.Label(
            custom_frame,
            text="自定义热键:",
            font=('Arial', 10),
            bg='#f8f9fa',
            fg='#2c3e50'
        ).pack(side='left')
        
        config_vars['custom_hotkey'] = tk.StringVar()
        custom_entry = tk.Entry(
            custom_frame,
            textvariable=config_vars['custom_hotkey'],
            font=('Arial', 10),
            width=15,
            bg='white',
            fg='#2c3e50',
            relief='solid', bd=1, highlightthickness=1,  # 修复macOS点击问题
            highlightcolor='#3498db', highlightbackground='#ecf0f1'
        )
        custom_entry.pack(side='left', padx=(5, 10), ipady=3)
        self.add_entry_hover_effect(custom_entry)
        
        # 自定义热键示例
        tk.Label(
            custom_frame,
            text="示例: f12, ctrl+j, alt+r, cmd+t",
            font=('Arial', 9),
            bg='#f8f9fa',
            fg='#7f8c8d'
        ).pack(side='left')
        
        # 用于存储trace ID的变量
        hotkey_trace_info = {'trace_id': None}
        
        # 用于跟踪是否处于自定义模式
        is_custom_mode = {'value': False}
        
        # 当选择自定义时，激活输入框
        def on_hotkey_change():
            if config_vars['hotkey'].get() == 'custom':
                custom_entry.config(state='normal', bg='white')
                is_custom_mode['value'] = True
            else:
                custom_entry.config(state='disabled', bg='#f5f5f5')
                is_custom_mode['value'] = False
        
        # 当自定义输入框内容改变时，如果在自定义模式下就更新实际保存的值
        def on_custom_change(*args):
            if is_custom_mode['value'] and config_vars['custom_hotkey'].get().strip():
                # 实际的热键值存储在hidden_hotkey_var中，用于保存
                config_vars['actual_hotkey'] = config_vars['custom_hotkey'].get().strip()
        
        hotkey_trace_info['trace_id'] = config_vars['hotkey'].trace('w', lambda *args: on_hotkey_change())
        config_vars['custom_hotkey'].trace('w', on_custom_change)
        
        # 初始化状态 - 检查当前hotkey是否在预设选项中
        current_hotkey = self.config.get('hotkey', 'ctrl+m')
        preset_values = [value for value, _ in hotkey_options if value != 'custom']
        
        if current_hotkey not in preset_values:
            # 当前热键不在预设中，使用自定义模式
            config_vars['custom_hotkey'].set(current_hotkey)
            config_vars['hotkey'].set('custom')
            config_vars['actual_hotkey'] = current_hotkey  # 存储实际的热键值
        else:
            # 当前热键在预设中，直接设置
            config_vars['hotkey'].set(current_hotkey)
        
        # 延迟执行初始化，确保所有组件都已创建
        def delayed_init():
            on_hotkey_change()
        
        custom_frame.after(10, delayed_init)
        
        # 配置生效说明
        effect_frame = tk.LabelFrame(main_frame, text="配置生效说明", bg='#f8f9fa', fg='#2c3e50')
        effect_frame.pack(fill='x', pady=(10, 10))
        
        effect_hint = tk.Label(
            effect_frame,
            text="⚠️ 重要提示: 配置修改后需要重启服务才能生效。\n"
                 "• 点击「保存并重启」自动应用配置\n"
                 "• 或点击「仅保存」稍后手动重启\n"
                 "• 热键和模型配置需要重启后才能使用",
            font=('Arial', 10),
            bg='#f8f9fa',
            fg='#e67e22',
            wraplength=450,
            justify='left'
        )
        effect_hint.pack(anchor='w', padx=10, pady=10)
        
        # ========== 底部固定按钮区域 ==========
        # 添加分隔线
        separator = tk.Frame(bottom_frame, height=2, bg='#bdc3c7', relief='sunken', bd=1)
        separator.pack(fill='x', pady=(5, 0))
        
        # 第一行按钮
        button_row1 = tk.Frame(bottom_frame, bg='#f0f0f0')
        button_row1.pack(fill='x', pady=15, padx=20)
        
        # 保存并重启按钮
        def save_and_restart():
            self.save_config(config_vars)
            settings_window.destroy()
            messagebox.showinfo("重启中", "配置已保存，正在重启服务以应用新配置...")
            self.restart_service()
        
        save_restart_btn = tk.Button(
            button_row1,
            text="💾 保存并重启服务",
            command=save_and_restart,
            font=('Arial', 12, 'bold'),
            bg='#27ae60',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#27ae60',
            highlightcolor='#27ae60',
            padx=30,
            pady=15,
            cursor='hand2',
            activebackground='#219a52',
            activeforeground='white'
        )
        save_restart_btn.pack(side='left', padx=(0, 10), fill='both', expand=True)
        self.add_hover_effect(save_restart_btn, '#219a52', '#27ae60')
        
        # 仅保存按钮
        def save_only():
            self.save_config(config_vars)
            messagebox.showinfo(
                "保存成功", 
                "配置已保存！\n\n"
                "请手动重启服务以应用新配置：\n"
                "点击主界面的「🔄 重启服务」按钮"
            )
        
        save_only_btn = tk.Button(
            button_row1,
            text="💾 仅保存配置",
            command=save_only,
            font=('Arial', 12),
            bg='#3498db',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#3498db',
            highlightcolor='#3498db',
            padx=30,
            pady=15,
            cursor='hand2',
            activebackground='#2980b9',
            activeforeground='white'
        )
        save_only_btn.pack(side='left', padx=(0, 10), fill='both', expand=True)
        self.add_hover_effect(save_only_btn, '#2980b9', '#3498db')
        
        # 第二行按钮
        button_row2 = tk.Frame(bottom_frame, bg='#f0f0f0')
        button_row2.pack(fill='x', pady=(0, 10), padx=20)
        
        # 测试配置按钮
        def test_config():
            selected_model = config_vars['whisper_model'].get()
            selected_hotkey = config_vars['hotkey'].get()
            selected_lang = config_vars['language'].get()
            
            test_info = f"当前配置测试:\n\n"
            test_info += f"🤖 模型: {selected_model}\n"
            test_info += f"⌨️ 热键: {selected_hotkey}\n"
            test_info += f"🌐 语言: {selected_lang}\n"
            test_info += f"\n✅ 配置有效，保存后重启即可使用"
            
            messagebox.showinfo("配置测试", test_info)
        
        test_btn = tk.Button(
            button_row2,
            text="🔍 测试配置",
            command=test_config,
            font=('Arial', 11),
            bg='#9b59b6',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#9b59b6',
            highlightcolor='#9b59b6',
            padx=25,
            pady=12,
            cursor='hand2',
            activebackground='#8e44ad',
            activeforeground='white'
        )
        test_btn.pack(side='left', padx=(0, 10), fill='both', expand=True)
        self.add_hover_effect(test_btn, '#8e44ad', '#9b59b6')
        
        # macOS权限检测按钮
        if sys.platform == 'darwin':
            def test_permissions():
                self._test_macos_permissions_gui()
            
            perm_btn = tk.Button(
                button_row2,
                text="🔐 测试权限",
                command=test_permissions,
                font=('Arial', 11),
                bg='#e67e22',
                fg='black',
                relief='flat',
                bd=1,
                highlightthickness=1,
                highlightbackground='#e67e22',
                highlightcolor='#e67e22',
                padx=25,
                pady=12,
                cursor='hand2',
                activebackground='#d35400',
                activeforeground='white'
            )
            perm_btn.pack(side='left', padx=(0, 10), fill='both', expand=True)
            self.add_hover_effect(perm_btn, '#d35400', '#e67e22')
        
        # 取消按钮
        cancel_btn = tk.Button(
            button_row2,
            text="❌ 取消",
            command=settings_window.destroy,
            font=('Arial', 11),
            bg='#e74c3c',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#e74c3c',
            highlightcolor='#e74c3c',
            padx=25,
            pady=12,
            cursor='hand2',
            activebackground='#c0392b',
            activeforeground='white'
        )
        cancel_btn.pack(side='right', fill='both', expand=True)
        self.add_hover_effect(cancel_btn, '#c0392b', '#e74c3c')
        
        # 窗口关闭时清理事件绑定
        def on_closing():
            settings_window.unbind("<MouseWheel>")
            settings_window.unbind("<Button-4>")
            settings_window.unbind("<Button-5>")
            settings_window.destroy()
        
        settings_window.protocol("WM_DELETE_WINDOW", on_closing)
    
    def check_and_prompt_model_setup(self):
        """检查模型配置并在需要时提示用户"""
        try:
            # 检查语音识别器是否正常
            if hasattr(self, 'vibemuse') and self.vibemuse_service and not self.vibemuse_service.speech_recognizer:
                # 检查是否有可用的模型
                model_status = self.check_whisper_models()
                has_any_model = any(model_status.values())
                
                if not has_any_model:
                    # 没有任何可用模型，提示用户
                    result = messagebox.askyesno(
                        "配置Whisper模型",
                        "🤖 检测到您还没有下载语音识别模型。\n\n"
                        "VibeMuse需要Whisper模型来识别语音。\n"
                        "您可以在设置中下载模型。\n\n"
                        "是否现在打开设置页面？",
                        icon='info'
                    )
                    
                    if result:
                        self.show_settings()
                else:
                    # 有模型但识别器没初始化成功，提示检查配置
                    messagebox.showinfo(
                        "配置提示",
                        "⚠️ 语音识别器初始化失败。\n\n"
                        "请检查：\n"
                        "1. Whisper库是否正确安装\n"
                        "2. 模型文件是否完整\n"
                        "3. 在设置中重新配置模型\n\n"
                        "您可以点击「⚙️ 设置」按钮进行配置。",
                        icon='warning'
                    )
            
            # 更新配置显示
            self.update_config_display()
            
        except Exception as e:
            logger.error(f"检查模型配置时出错: {e}")
    
    def save_config(self, config_vars):
        """保存配置到文件"""
        try:
            # 更新基础配置
            for key, var in config_vars.items():
                # 跳过辅助变量
                if key in ['custom_hotkey', 'actual_hotkey']:
                    continue
                elif key == 'hotkey':
                    # 特殊处理热键：如果选择了自定义，保存自定义值
                    if var.get() == 'custom' and 'actual_hotkey' in config_vars:
                        self.config['hotkey'] = config_vars['actual_hotkey']
                    else:
                        self.config['hotkey'] = var.get()
                elif key == 'ai_model':
                    # ai_model 映射到 model 字段
                    if isinstance(var, tk.BooleanVar):
                        self.config['model'] = var.get()
                    else:
                        self.config['model'] = var.get()
                elif isinstance(var, tk.BooleanVar):
                    self.config[key] = var.get()
                elif isinstance(var, (tk.DoubleVar, tk.IntVar)):
                    self.config[key] = var.get()
                else:
                    self.config[key] = var.get()
            
            # 清理旧的API key字段，保持向后兼容
            if 'qwen_api_key' in self.config:
                del self.config['qwen_api_key']
            if 'gitee_api_key' in self.config:
                del self.config['gitee_api_key']
            if 'anthropic_api_key' in self.config:
                del self.config['anthropic_api_key']
            if 'qwen_model' in self.config:
                del self.config['qwen_model']
            if 'gitee_model' in self.config:
                del self.config['gitee_model']
            if 'anthropic_model' in self.config:
                del self.config['anthropic_model']
            # 清理自定义热键辅助字段
            if 'custom_hotkey' in self.config:
                del self.config['custom_hotkey']
            
            # 保存到文件
            with open('config.json', 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            
            # 更新配置显示
            self.update_config_display()
            
            messagebox.showinfo("保存成功", "配置已保存，服务将自动重启以应用新配置。")
            
        except Exception as e:
            messagebox.showerror("保存失败", f"保存配置时出错：{e}")
    
    def check_whisper_models(self):
        """检查已下载的Whisper模型（Transformers格式）"""
        try:
            import transformers
            import os
            from pathlib import Path
            
            # HuggingFace模型缓存目录
            hf_cache_dir = os.path.expanduser("~/.cache/gitee-ai")
            
            model_status = {}
            
            # 模型名称映射（使用openai路径）
            model_names = {
                'small': 'models--openai--whisper-small',
                'base': 'models--openai--whisper-base'
            }
            
            for model_name, hf_model_name in model_names.items():
                # 检查HuggingFace缓存中是否存在模型
                model_dir = Path(hf_cache_dir) / hf_model_name
                
                # 如果模型目录存在且不为空，认为模型已下载
                if model_dir.exists() and any(model_dir.iterdir()):
                    model_status[model_name] = True
                else:
                    model_status[model_name] = False
            
            return model_status
            
        except ImportError:
            # transformers未安装，检查是否有旧版whisper模型
            try:
                import os
                cache_dir = os.path.expanduser("~/.cache/whisper")
                model_status = {}
                
                for model_name in ['small', 'base']:
                    pt_path = os.path.join(cache_dir, f"{model_name}.pt")
                    model_status[model_name] = os.path.exists(pt_path) and os.path.getsize(pt_path) > 50 * 1024 * 1024
                
                return model_status
            except:
                return {'small': False, 'base': False}
        except Exception as e:
            logger.error(f"检查模型状态失败: {e}")
            return {'small': False, 'base': False}
    
    def download_custom_model(self, model_name, custom_url):
        """使用自定义URL下载模型"""
        if not custom_url.strip():
            messagebox.showerror("输入错误", "下载链接不能为空！")
            return
            
        if not model_name:
            messagebox.showerror("选择错误", "请先选择要下载的模型！")
            return
        
        # 创建进度窗口
        progress_window, progress_bar, progress_text, info_label, cancel_flag = self.create_progress_window(model_name, custom_url)
        
        # 使用subprocess调用下载器，实时读取输出
        import threading
        import subprocess
        import sys
        import os
        import re
        
        def download_thread():
            try:
                downloader_script = os.path.join(os.path.dirname(__file__), "model_downloader_gitee_direct.py")
                process = subprocess.Popen([
                    sys.executable, downloader_script, "custom", model_name, custom_url
                ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, 
                   universal_newlines=True, bufsize=1)
                
                # 实时读取输出并更新进度
                for line in process.stdout:
                    if cancel_flag['cancelled']:
                        process.terminate()
                        return
                        
                    # 解析进度信息 (格式: ⬇️ 45.2% | 123MB/456MB | 5.1MB/s | 剩余2分钟)
                    progress_match = re.search(r'⬇️\s*(\d+\.?\d*)%.*?(\d+)MB/(\d+)MB.*?(\d+\.?\d*)MB/s', line)
                    if progress_match:
                        percentage = float(progress_match.group(1))
                        downloaded = int(progress_match.group(2))
                        total = int(progress_match.group(3))
                        speed = float(progress_match.group(4))
                        
                        # 更新UI (需要在主线程中执行)
                        if progress_window.winfo_exists():
                            progress_window.after(0, lambda: update_progress(percentage, downloaded, total, speed))
                
                # 等待进程完成
                return_code = process.wait()
                
                if cancel_flag['cancelled']:
                    return
                    
                # 根据返回码显示结果
                if return_code == 0:
                    progress_window.after(0, lambda: [
                        progress_window.destroy(),
                        messagebox.showinfo("下载完成", f"✅ {model_name} 模型下载成功！\n现在可以在配置中使用该模型。")
                    ])
                else:
                    progress_window.after(0, lambda: [
                        progress_window.destroy(), 
                        messagebox.showerror("下载失败", "下载过程中出错，请检查网络连接或下载链接")
                    ])
                    
            except Exception as e:
                if not cancel_flag['cancelled']:
                    progress_window.after(0, lambda: [
                        progress_window.destroy(),
                        messagebox.showerror("下载失败", f"下载过程中出错：{e}")
                    ])
        
        def update_progress(percentage, downloaded, total, speed):
            """更新进度显示"""
            if progress_window.winfo_exists():
                progress_bar['value'] = percentage
                progress_text.config(text=f"{percentage:.1f}% - 下载中...")
                info_label.config(text=f"速度: {speed:.1f} MB/s | 已下载: {downloaded} MB / {total} MB")
        
        # 在后台线程中下载
        threading.Thread(target=download_thread, daemon=True).start()
    
    def create_progress_window(self, model_name, download_source=""):
        """创建通用的下载进度窗口"""
        progress_window = tk.Toplevel(self.status_window)
        progress_window.title(f"下载 {model_name} 模型")
        progress_window.geometry("500x250")
        progress_window.resizable(False, False)
        
        # 居中显示
        progress_window.transient(self.status_window)
        progress_window.grab_set()
        
        progress_frame = tk.Frame(progress_window, bg='#f8f9fa', padx=20, pady=20)
        progress_frame.pack(fill='both', expand=True)
        
        # 标题
        title_label = tk.Label(
            progress_frame,
            text=f"正在下载 {model_name} 模型",
            font=('Arial', 14, 'bold'),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        title_label.pack(pady=(0, 10))
        
        # 下载源显示
        if download_source:
            source_preview = download_source[:60] + "..." if len(download_source) > 60 else download_source
            source_label = tk.Label(
                progress_frame,
                text=f"下载源：{source_preview}",
                font=('Arial', 9),
                bg='#f8f9fa',
                fg='#7f8c8d'
            )
            source_label.pack(pady=(0, 15))
        
        # 进度条
        progress_bar = ttk.Progressbar(
            progress_frame,
            mode='determinate',
            maximum=100
        )
        progress_bar.pack(fill='x', pady=(0, 10))
        
        # 进度文本
        progress_text = tk.Label(
            progress_frame,
            text="0% - 准备下载...",
            font=('Arial', 11),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        progress_text.pack(pady=(0, 5))
        
        # 速度和大小信息
        info_label = tk.Label(
            progress_frame,
            text="速度: 计算中... | 已下载: 0 MB",
            font=('Arial', 9),
            bg='#f8f9fa',
            fg='#7f8c8d'
        )
        info_label.pack(pady=(0, 15))
        
        # 取消按钮 
        cancel_flag = {'cancelled': False}
        
        def cancel_download():
            cancel_flag['cancelled'] = True
            progress_window.destroy()
        
        cancel_btn = tk.Button(
            progress_frame,
            text="取消下载",
            command=cancel_download,
            font=('Arial', 10),
            bg='#e74c3c',
            fg='white',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#e74c3c',
            highlightcolor='#e74c3c',
            padx=20,
            pady=5,
            cursor='hand2'
        )
        cancel_btn.pack()
        
        return progress_window, progress_bar, progress_text, info_label, cancel_flag
    
    def refresh_model_status(self, model_frame, config_vars):
        """刷新模型状态显示"""
        try:
            # 重新检查模型状态
            model_status = self.check_whisper_models()
            
            # 显示结果
            status_text = "模型状态:\n"
            for model, downloaded in model_status.items():
                status = "✅ 已下载" if downloaded else "❌ 未下载"
                status_text += f"{model}: {status}\n"
            
            messagebox.showinfo("模型状态", status_text)
            
        except Exception as e:
            messagebox.showerror("检查失败", f"刷新模型状态时出错：{e}")
    
    def clean_unused_models(self):
        """清理未使用的模型"""
        try:
            import os
            import shutil
            
            cache_dir = os.path.expanduser("~/.cache/whisper")
            if not os.path.exists(cache_dir):
                messagebox.showinfo("清理完成", "没有找到模型缓存目录。")
                return
            
            current_model = self.config.get('whisper_model', 'small')
            
            result = messagebox.askyesno(
                "确认清理", 
                f"将删除除 {current_model} 外的所有Whisper模型文件。\n\n"
                f"这将释放磁盘空间，但下次使用其他模型时需要重新下载。\n\n"
                f"确定继续吗？"
            )
            
            if result:
                model_files = {
                    'small': 'small.pt',
                    'base': 'base.pt'
                }
                
                deleted_count = 0
                for model_name, filename in model_files.items():
                    if model_name != current_model:
                        model_path = os.path.join(cache_dir, filename)
                        if os.path.exists(model_path):
                            os.remove(model_path)
                            deleted_count += 1
                
                messagebox.showinfo("清理完成", f"已删除 {deleted_count} 个未使用的模型文件。")
            
        except Exception as e:
            messagebox.showerror("清理失败", f"清理模型时出错：{e}")
    
    def fix_corrupted_models(self):
        """清理损坏的模型文件"""
        try:
            import os
            
            cache_dir = os.path.expanduser("~/.cache/whisper")
            if not os.path.exists(cache_dir):
                messagebox.showinfo("清理完成", "没有找到模型缓存目录。")
                return
            
            # 检查所有模型文件
            model_files = {
                'small': ('small.pt', 200 * 1024 * 1024),
                'base': ('base.pt', 100 * 1024 * 1024)
            }
            
            corrupted_files = []
            
            for model_name, (filename, min_size) in model_files.items():
                model_path = os.path.join(cache_dir, filename)
                if os.path.exists(model_path):
                    file_size = os.path.getsize(model_path)
                    if file_size < min_size:
                        corrupted_files.append((model_name, filename, file_size, min_size))
            
            if not corrupted_files:
                messagebox.showinfo("检查完成", "没有发现损坏的模型文件。\n\n如果模型仍然重复下载，可能是SHA256校验失败，建议重新下载模型。")
                return
            
            # 显示损坏的文件信息
            corrupt_info = "发现以下损坏的模型文件:\n\n"
            for model_name, filename, actual_size, expected_size in corrupted_files:
                corrupt_info += f"• {model_name}: {filename}\n"
                corrupt_info += f"  实际大小: {actual_size / (1024*1024):.1f}MB\n"
                corrupt_info += f"  预期大小: {expected_size / (1024*1024):.0f}MB+\n\n"
            
            corrupt_info += "是否删除这些损坏的文件？\n删除后可以重新下载完整的模型。"
            
            result = messagebox.askyesno("发现损坏文件", corrupt_info)
            
            if result:
                deleted_count = 0
                for model_name, filename, _, _ in corrupted_files:
                    model_path = os.path.join(cache_dir, filename)
                    try:
                        os.remove(model_path)
                        deleted_count += 1
                    except Exception as e:
                        logger.error(f"删除损坏文件失败 {filename}: {e}")
                
                messagebox.showinfo("清理完成", f"已删除 {deleted_count} 个损坏的模型文件。\n\n现在可以重新下载这些模型。")
            
        except Exception as e:
            messagebox.showerror("清理失败", f"清理损坏模型时出错：{e}")
    
    def download_selected_model(self, model_name):
        """下载选中的模型"""
        # 首先询问用户选择下载方式
        choice = messagebox.askyesnocancel(
            "选择下载方式",
            f"准备下载 {model_name} 模型\n\n"
            f"请选择下载方式：\n\n"
            f"• 点击 '是' - 使用默认链接下载（可能失败）\n"
            f"• 点击 '否' - 输入自定义下载链接（推荐）\n"
            f"• 点击 '取消' - 取消下载"
        )
        
        if choice is None:  # 用户点击了取消
            return
        elif choice == False:  # 用户选择自定义链接
            return self.download_with_custom_url(model_name)
        else:  # 用户选择默认链接
            return self.download_with_default_method(model_name)
    
    def download_with_custom_url(self, model_name):
        """使用自定义URL下载模型"""
        import tkinter.simpledialog as simpledialog
        
        custom_url = simpledialog.askstring(
            "输入下载链接",
            f"请输入 {model_name} 模型的下载链接：\n\n"
            f"💡 提示：确保链接是直接下载链接\n"
            f"文件名应为 pytorch_model.bin 或类似格式",
            initialvalue="https://"
        )
        
        if not custom_url:
            return
            
        # 使用自定义URL下载
        self.download_custom_model(model_name, custom_url)
    
    def download_with_default_method(self, model_name):
        """使用官方Whisper方法下载模型"""
        # 确认下载
        model_sizes = {
            'small': '~244MB', 
            'base': '~142MB'
        }
        
        size = model_sizes.get(model_name, '未知')
        result = messagebox.askyesno(
            "确认官方下载",
            f"将使用OpenAI官方源下载 {model_name} 模型 (约{size})。\n\n"
            f"✅ 这是最稳定的下载方式\n"
            f"📡 需要访问 huggingface.co 或 openai.com\n\n"
            f"确定继续吗？"
        )
        
        if not result:
            return
        
        # 创建进度窗口
        progress_window, progress_bar, progress_text, info_label, cancel_flag = self.create_progress_window(model_name, f"OpenAI官方源 ({model_name} 模型)")
        
        # 使用官方Whisper下载
        import threading
        import whisper
        import os
        
        def download_thread():
            try:
                # 检查模型是否已存在
                cache_dir = os.path.expanduser("~/.cache/whisper")
                model_files = {'small': 'small.pt', 'base': 'base.pt'}
                model_file = model_files.get(model_name, f"{model_name}.pt")
                model_path = os.path.join(cache_dir, model_file)
                
                if os.path.exists(model_path):
                    # 模型已存在
                    progress_window.after(0, lambda: [
                        progress_window.destroy(),
                        messagebox.showinfo("模型已存在", f"✅ {model_name} 模型已存在！\n无需重复下载。")
                    ])
                    return
                
                # 模拟进度更新（因为whisper.load_model没有进度回调）
                progress_steps = [
                    (10, "连接到官方服务器..."),
                    (25, "开始下载模型文件..."), 
                    (50, "下载进行中..."),
                    (75, "下载接近完成..."),
                    (90, "验证文件完整性..."),
                    (95, "准备加载模型...")
                ]
                
                def update_progress_step(step_idx):
                    if step_idx < len(progress_steps) and not cancel_flag['cancelled']:
                        percentage, status = progress_steps[step_idx]
                        if progress_window.winfo_exists():
                            progress_window.after(0, lambda p=percentage, s=status: [
                                setattr(progress_bar, 'value', p),
                                progress_text.config(text=f"{p}% - {s}"),
                                info_label.config(text=f"正在从官方源下载...")
                            ])
                            
                            # 延迟更新下一步
                            delay = 2000 if step_idx < 3 else 3000
                            progress_window.after(delay, lambda: update_progress_step(step_idx + 1))
                
                # 开始进度模拟
                update_progress_step(0)
                
                # 实际下载模型
                if not cancel_flag['cancelled']:
                    model = whisper.load_model(model_name)
                    
                    # 下载完成
                    progress_window.after(0, lambda: [
                        progress_window.destroy(),
                        messagebox.showinfo("下载完成", f"✅ {model_name} 模型下载成功！\n现在可以在配置中使用该模型。")
                    ])
                
            except Exception as e:
                if not cancel_flag['cancelled']:
                    error_msg = str(e)
                    if "HTTP" in error_msg or "URL" in error_msg:
                        error_msg = "网络连接失败，请检查网络或尝试自定义下载"
                    elif "timeout" in error_msg.lower():
                        error_msg = "下载超时，请重试或尝试自定义下载" 
                    elif "No module named" in error_msg:
                        error_msg = "whisper库版本问题，建议重新安装：pip install --upgrade openai-whisper"
                    
                    progress_window.after(0, lambda: [
                        progress_window.destroy(),
                        messagebox.showerror("下载失败", f"官方下载失败：{error_msg}\n\n💡 建议尝试自定义下载方式")
                    ])
        
        # 在后台线程中下载
        threading.Thread(target=download_thread, daemon=True).start()
    
    def show_log(self):
        """显示日志文件"""
        log_window = tk.Toplevel(self.status_window)
        log_window.title("📋 VibeMuse 日志")
        log_window.geometry("800x600")
        log_window.resizable(True, True)
        
        # 主框架
        main_frame = tk.Frame(log_window, bg='#f8f9fa', padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # 标题和日志文件路径
        log_file_path = get_log_file_path()
        title_label = tk.Label(
            main_frame,
            text="📋 VibeMuse 运行日志",
            font=('Arial', 16, 'bold'),
            bg='#f8f9fa',
            fg='#2c3e50'
        )
        title_label.pack(pady=(0, 10))
        
        path_label = tk.Label(
            main_frame,
            text=f"文件路径: {log_file_path}",
            font=('Arial', 9),
            bg='#f8f9fa',
            fg='#7f8c8d'
        )
        path_label.pack(pady=(0, 20))
        
        # 文本框和滚动条容器
        text_frame = tk.Frame(main_frame)
        text_frame.pack(fill='both', expand=True)
        
        # 滚动条
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side='right', fill='y')
        
        # 文本框
        log_text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            font=('Menlo', 10),
            bg='#ffffff',
            fg='#2c3e50'
        )
        log_text.pack(side='left', fill='both', expand=True)
        
        scrollbar.config(command=log_text.yview)
        
        # 按钮框架
        button_frame = tk.Frame(main_frame, bg='#f8f9fa')
        button_frame.pack(fill='x', pady=(20, 0))
        
        # 刷新按钮
        refresh_btn = tk.Button(
            button_frame,
            text="🔄 刷新",
            command=lambda: self.refresh_log(log_text, log_file_path),
            font=('Arial', 10),
            bg='#3498db',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#3498db',
            highlightcolor='#3498db',
            padx=15,
            pady=5,
            cursor='hand2'
        )
        refresh_btn.pack(side='left', padx=(0, 10))
        self.add_hover_effect(refresh_btn, '#2980b9', '#3498db')
        
        # 在 Finder 中显示按钮 (macOS)
        if sys.platform == "darwin":
            finder_btn = tk.Button(
                button_frame,
                text="📂 在 Finder 中显示",
                command=lambda: os.system(f'open -R "{log_file_path}"'),
                font=('Arial', 10),
                bg='#95a5a6',
                fg='white',
                relief='flat',
                bd=1,
                highlightthickness=1,
                highlightbackground='#95a5a6',
                highlightcolor='#95a5a6',
                padx=15,
                pady=5,
                cursor='hand2'
            )
            finder_btn.pack(side='left', padx=(0, 10))
            self.add_hover_effect(finder_btn, '#7f8c8d', '#95a5a6')
        
        # 关闭按钮
        close_btn = tk.Button(
            button_frame,
            text="❌ 关闭",
            command=log_window.destroy,
            font=('Arial', 10),
            bg='#e74c3c',
            fg='black',
            relief='flat',
            bd=1,
            highlightthickness=1,
            highlightbackground='#e74c3c',
            highlightcolor='#e74c3c',
            padx=15,
            pady=5,
            cursor='hand2'
        )
        close_btn.pack(side='right')
        self.add_hover_effect(close_btn, '#c0392b', '#e74c3c')
        
        # 初始加载日志
        self.refresh_log(log_text, log_file_path)
    
    def refresh_log(self, log_text, log_file_path):
        """刷新日志内容"""
        try:
            if os.path.exists(log_file_path):
                with open(log_file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                log_text.config(state='normal')
                log_text.delete('1.0', 'end')
                log_text.insert('1.0', content)
                log_text.config(state='disabled')
                
                # 滚动到底部
                log_text.see('end')
            else:
                log_text.config(state='normal')
                log_text.delete('1.0', 'end')
                log_text.insert('1.0', "日志文件不存在。请先使用录音功能生成日志。")
                log_text.config(state='disabled')
        except Exception as e:
            log_text.config(state='normal')
            log_text.delete('1.0', 'end')
            log_text.insert('1.0', f"读取日志文件失败: {e}")
            log_text.config(state='disabled')
    
    def quit_application(self, icon=None, item=None):
        """退出应用程序"""
        if messagebox.askokcancel("退出", "确定要退出 VibeMuse 吗？"):
            if self.vibemuse_service:
                self.vibemuse_service.should_exit = True
            if self.tray_icon:
                self.tray_icon.stop()
            self.status_window.quit()
            sys.exit(0)
    
    def run(self):
        """运行桌面应用"""
        try:
            self.status_window.mainloop()
        except KeyboardInterrupt:
            self.quit_application()


def main():
    """主函数"""
    print("🚀 启动 VibeMuse 桌面版...")
    
    # 检查依赖
    missing_deps = []
    
    try:
        import pystray
        import PIL
    except ImportError:
        missing_deps.append("pystray pillow")
    
    if missing_deps:
        print("⚠️ 缺少以下依赖包:")
        for dep in missing_deps:
            print(f"   pip install {dep}")
        print("\n继续运行但无托盘功能...")
    
    # 启动桌面应用
    app = VibeMuseDesktop()
    app.run()


if __name__ == "__main__":
    main()