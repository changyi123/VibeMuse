#!/usr/bin/env python3

import os
import sys
import time
import signal
from pynput import keyboard
from pynput.keyboard import Key

from core.audio_recorder import AudioRecorder
from core.speech_recognizer import SpeechRecognizer
from core.text_enhancer import TextEnhancer
from core.keyboard_controller import KeyboardManager
from core.config_manager import ConfigManager
from core.custom_editor import show_custom_editor
from core.recording_indicator import show_recording_indicator, hide_recording_indicator, switch_recording_to_processing
from core.unified_recording_editor import show_unified_recording_editor
from utils.logger import setup_logger

logger = setup_logger(__name__)

class VibeScribe:
    def __init__(self, quick_start=False, engine_args=None):
        # 设置信号处理器用于优雅退出
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        # 使用配置管理器处理配置
        self.config_manager = ConfigManager()
        self.config = self.config_manager.config
        
        # 退出标志
        self.should_exit = False
        self.pending_auto_input = False
        
        # 启动时配置 - 使用智能默认值减少用户选择
        if quick_start and engine_args:
            self._quick_configure_engine(engine_args)
        else:
            self._configure_smart_defaults()
        
        self.setup_components()
        self.is_hotkey_pressed = False
        
        # 组合键状态跟踪
        self.modifier_keys_pressed = set()
        self.target_key_pressed = False
    
    def _signal_handler(self, signum, frame):
        """处理退出信号"""
        logger.info(f"\n接收到信号 {signum}，正在优雅退出...")
        self.should_exit = True
        # 强制退出
        try:
            if hasattr(self, 'keyboard_listener'):
                self.keyboard_listener.stop()
        except:
            pass
        sys.exit(0)
    
    def _quick_configure_engine(self, args):
        """快速配置引擎（跳过交互）"""
        if args.engine:
            engine = args.engine
        else:
            # 自动检测可用引擎
            try:
                import whisper
                engine = 'whisper'
                print("🔍 自动检测到 Whisper，使用 Whisper 引擎")
            except ImportError:
                try:
                    import vosk
                    engine = 'vosk'
                    print("🔍 自动检测到 Vosk，使用 Vosk 引擎")
                except ImportError:
                    print("❌ 未找到可用的语音引擎")
                    sys.exit(1)
        
        self.config['speech_engine'] = engine
        
        if engine == 'whisper':
            self.config['whisper_model'] = args.whisper_model
            self.config['language'] = args.language
            print(f"✅ Whisper {args.whisper_model} ({args.language})")
        elif engine == 'vosk':
            if args.language == 'zh' and os.path.exists("./models/vosk-model-small-cn-0.22"):
                self.config['vosk_model_path'] = "./models/vosk-model-small-cn-0.22"
            elif args.language == 'en' and os.path.exists("./models/vosk-model-small-en-us-0.15"):
                self.config['vosk_model_path'] = "./models/vosk-model-small-en-us-0.15"
            else:
                # 使用第一个找到的模型
                if os.path.exists("./models/vosk-model-small-cn-0.22"):
                    self.config['vosk_model_path'] = "./models/vosk-model-small-cn-0.22"
                    self.config['language'] = 'zh'
                elif os.path.exists("./models/vosk-model-small-en-us-0.15"):
                    self.config['vosk_model_path'] = "./models/vosk-model-small-en-us-0.15"
                    self.config['language'] = 'en'
                else:
                    print("❌ 未找到 Vosk 模型文件")
                    sys.exit(1)
            self.config['language'] = args.language
            print(f"✅ Vosk ({args.language})")
        
        # 配置输出模式
        if hasattr(args, 'output_mode') and args.output_mode:
            self.config['output_mode'] = args.output_mode
            mode_desc = "编辑模式" if args.output_mode == 'edit' else "直接粘贴"
            print(f"✅ 输出模式: {mode_desc}")
        else:
            self.config['output_mode'] = 'direct'  # 默认
        
        # 配置热键
        if hasattr(args, 'hotkey') and args.hotkey:
            self.config['hotkey'] = args.hotkey
            print(f"✅ 热键: {args.hotkey.upper()}")
        else:
            self.config['hotkey'] = 'ctrl+m'  # 默认组合键
            print(f"✅ 热键: CTRL+M (默认)")
        
        print("")  # 空行分隔
    
    def _configure_smart_defaults(self):
        """智能默认配置 - 减少用户选择，使用最佳实践"""
        print("\n" + "="*50)
        print("🚀 智能启动配置")
        print("="*50)
        
        # 自动选择最佳语音引擎
        try:
            import whisper
            self.config['speech_engine'] = 'whisper'
            self.config['whisper_model'] = 'small'  # 推荐的默认大小
            self.config['language'] = 'zh'  # 默认中文
            print("✅ 语音引擎: Whisper Small (推荐配置)")
            print("   📦 模型: Small (244MB, 准确率高，速度适中)")
            print("   🌍 语言: 中文")
        except ImportError:
            try:
                import vosk
                self.config['speech_engine'] = 'vosk'
                # 寻找中文模型
                if os.path.exists("./models/vosk-model-small-cn-0.22"):
                    self.config['vosk_model_path'] = "./models/vosk-model-small-cn-0.22"
                    self.config['language'] = 'zh'
                    print("✅ 语音引擎: Vosk (中文模型)")
                elif os.path.exists("./models/vosk-model-small-en-us-0.15"):
                    self.config['vosk_model_path'] = "./models/vosk-model-small-en-us-0.15"
                    self.config['language'] = 'en'
                    print("✅ 语音引擎: Vosk (英文模型)")
                else:
                    print("❌ 未找到 Vosk 模型文件")
                    sys.exit(1)
            except ImportError:
                print("❌ 未找到任何可用的语音引擎")
                print("请安装: pip install openai-whisper")
                sys.exit(1)
        
        # 默认配置
        self.config['output_mode'] = 'edit'  # 默认编辑模式，更友好
        self.config['hotkey'] = 'ctrl+m'     # 默认热键组合
        
        print("✅ 输出模式: 编辑模式 (可修改结果)")
        print("✅ 录音热键: Ctrl+M (推荐组合)")
        
        print("\n💡 使用说明:")
        print("   • 同时按住 [CTRL + M] 开始录音")
        print("   • 松开任意按键停止录音")
        print("   • 录音结束后会弹出编辑框")
        print("   • 可在编辑框中修改文本后复制或自动输入")
        print("\n🔧 如需自定义配置，请使用: python main.py --help")
        print("")
    
    def select_speech_engine(self):
        """启动时选择语音识别引擎"""
        print("\n" + "="*50)
        print("🎤 选择语音识别引擎")
        print("="*50)
        
        # 检测可用的语音引擎
        available_engines = []
        
        # 检查 Whisper
        try:
            import whisper
            available_engines.append("whisper")
            print("✅ Whisper (OpenAI) 可用")
        except ImportError:
            print("❌ Whisper 未安装 (pip install openai-whisper)")
        
        # 检查 Vosk
        try:
            import vosk
            # 检查是否有 Vosk 模型
            vosk_models = []
            if os.path.exists("./models/vosk-model-small-cn-0.22"):
                vosk_models.append("中文模型")
            if os.path.exists("./models/vosk-model-small-en-us-0.15"):
                vosk_models.append("英文模型")
            
            if vosk_models:
                available_engines.append("vosk")
                print(f"✅ Vosk 可用 ({', '.join(vosk_models)})")
            else:
                print("⚠️ Vosk 已安装但无模型文件")
        except ImportError:
            print("❌ Vosk 未安装 (pip install vosk)")
        
        if not available_engines:
            print("\n❌ 没有可用的语音识别引擎")
            print("请安装至少一个：")
            print("- pip install openai-whisper  (推荐)")
            print("- pip install vosk && ./vibescribe.sh --install")
            sys.exit(1)
        
        print(f"\n🎯 可用引擎: {len(available_engines)} 个")
        print("\n选择语音识别引擎:")
        
        options = []
        if "whisper" in available_engines:
            options.append("1. Whisper (OpenAI开源，离线，推荐，准确率更高)")
        
        if "vosk" in available_engines:
            options.append(f"{len(options)+1}. Vosk (传统引擎，也是离线)")
        
        for option in options:
            print(option)
        
        # 获取用户选择
        while True:
            choice = input(f"\n请选择 (1-{len(options)}) [默认: 1]: ").strip() or "1"
            try:
                choice_idx = int(choice) - 1
                if 0 <= choice_idx < len(available_engines):
                    break
            except ValueError:
                pass
            print(f"❌ 无效选择，请输入 1-{len(options)}")
        
        selected_engine = available_engines[choice_idx]
        
        if selected_engine == "whisper":
            self._configure_whisper()
        elif selected_engine == "vosk":
            self._configure_vosk()
        
        print(f"\n✅ 已选择: {selected_engine}")
    
    def select_output_mode(self):
        """启动时选择输出模式"""
        print("\n" + "="*50)
        print("📤 选择输出模式")
        print("="*50)
        
        print("\n请选择识别结果的输出方式：")
        print("1. 📋 直接粘贴模式 - 识别后立即粘贴到当前光标位置")
        print("2. 📝 编辑模式 - 弹出编辑框，可修改后复制到剪贴板")
        
        # 获取用户选择
        while True:
            choice = input("\n请选择 (1-2) [默认: 1-直接粘贴]: ").strip() or "1"
            try:
                choice_num = int(choice)
                if choice_num in [1, 2]:
                    break
            except ValueError:
                pass
            print("❌ 无效选择，请输入 1 或 2")
        
        if choice_num == 2:
            self.config['output_mode'] = 'edit'
            print("✅ 已选择: 编辑模式")
            print("   • 录音后弹出编辑框")
            print("   • 可修改识别结果")
            print("   • 编辑完成复制到剪贴板")
        else:
            self.config['output_mode'] = 'direct'
            print("✅ 已选择: 直接粘贴模式")
            print("   • 录音后立即粘贴到当前位置")
        
        print("")  # 空行分隔
    
    def _configure_whisper(self):
        """配置 Whisper 引擎"""
        self.config['speech_engine'] = 'whisper'
        
        print("\n选择 Whisper 模型大小:")
        print("1. tiny (39MB, 最快)")
        print("2. base (74MB, 平衡)")
        print("3. small (244MB, 推荐)")
        print("4. medium (769MB, 更准确)")
        print("5. large (1550MB, 最准确)")
        
        model_choice = input("\n请选择 (1-5) [默认: 3]: ").strip() or "3"
        model_map = {
            '1': 'tiny',
            '2': 'base',
            '3': 'small', 
            '4': 'medium',
            '5': 'large'
        }
        
        self.config['whisper_model'] = model_map.get(model_choice, 'small')
        
        print("\n选择主要识别语言:")
        print("1. 中文")
        print("2. 英文") 
        print("3. 自动检测")
        
        lang_choice = input("\n请选择 (1-3) [默认: 1]: ").strip() or "1"
        if lang_choice == '2':
            self.config['language'] = 'en'
        elif lang_choice == '3':
            self.config['language'] = 'auto'
        else:
            self.config['language'] = 'zh'
        
        print(f"已配置: Whisper {self.config['whisper_model']} - {self.config['language']}")
    
    def _configure_vosk(self):
        """配置 Vosk 引擎"""
        self.config['speech_engine'] = 'vosk'
        
        # 检测可用的 Vosk 模型
        models = []
        if os.path.exists("./models/vosk-model-small-cn-0.22"):
            models.append(("1. 中文模型", "./models/vosk-model-small-cn-0.22", "zh"))
        if os.path.exists("./models/vosk-model-small-en-us-0.15"):
            models.append((f"{len(models)+1}. 英文模型", "./models/vosk-model-small-en-us-0.15", "en"))
        
        if len(models) == 1:
            # 只有一个模型，直接使用
            self.config['vosk_model_path'] = models[0][1]
            self.config['language'] = models[0][2]
            print(f"使用: {models[0][0]}")
        else:
            # 让用户选择
            print("\n选择 Vosk 模型:")
            for model in models:
                print(model[0])
            
            while True:
                choice = input(f"\n请选择 (1-{len(models)}): ").strip()
                try:
                    choice_idx = int(choice) - 1
                    if 0 <= choice_idx < len(models):
                        self.config['vosk_model_path'] = models[choice_idx][1]
                        self.config['language'] = models[choice_idx][2]
                        print(f"已选择: {models[choice_idx][0]}")
                        break
                except ValueError:
                    pass
                print(f"❌ 无效选择，请输入 1-{len(models)}")
    
    def select_hotkey(self):
        """选择热键配置"""
        print("\\n" + "="*50)
        print("🔥 选择录音热键")
        print("="*50)
        
        print("\\n🎯 推荐的热键组合 (避免误触发):")
        print("1. 🎯 Ctrl+M (推荐，M代表麦克风)")
        print("2. 🎯 Ctrl+E (E代表录音 - rEcord)")
        print("3. 🎯 Alt+M (Alt+M组合)")
        print("4. ⚙️  自定义组合键")
        print("5. ⚠️  使用单键 (可能误触发)")
        
        # 获取用户选择
        while True:
            choice = input("\\n请选择 (1-5) [默认: 1-Ctrl+M]: ").strip() or "1"
            try:
                choice_num = int(choice)
                if 1 <= choice_num <= 5:
                    break
            except ValueError:
                pass
            print("❌ 无效选择，请输入 1-5")
        
        if choice_num == 1:
            self.config['hotkey'] = 'ctrl+m'
            print("✅ 已选择: Ctrl+M (推荐)")
        elif choice_num == 2:
            self.config['hotkey'] = 'ctrl+e'
            print("✅ 已选择: Ctrl+E")
        elif choice_num == 3:
            self.config['hotkey'] = 'alt+m'
            print("✅ 已选择: Alt+M")
        elif choice_num == 4:
            self._configure_custom_hotkey()
        elif choice_num == 5:
            self._configure_single_key()
        
        print("\\n💡 使用说明:")
        hotkey_display = self.config['hotkey']
        if '+' in hotkey_display:
            print(f"   • 同时按住 [{hotkey_display.replace('+', ' + ').upper()}] 开始录音")
            print(f"   • 松开任意一个按键停止录音")
        else:
            print(f"   • 按住 [{hotkey_display.upper()}] 开始录音")
            print(f"   • 松开按键停止录音")
        print("   • ⚠️  避免在打字时使用热键组合")
        print("")
    
    def _configure_custom_hotkey(self):
        """配置自定义热键"""
        print("\\n⚙️  自定义热键配置")
        print("格式: 修饰键+目标键 (如: ctrl+j, alt+space, cmd+1)")
        print("支持修饰键: ctrl, alt, cmd, shift")
        print("目标键: a-z, 0-9, space, tab 等")
        
        while True:
            custom_hotkey = input("\\n请输入自定义热键 (例: ctrl+j): ").strip().lower()
            
            if not custom_hotkey:
                print("❌ 不能为空")
                continue
            
            # 验证格式
            if '+' not in custom_hotkey:
                print("❌ 格式错误，需要包含 + 号")
                continue
            
            parts = custom_hotkey.split('+')
            if len(parts) != 2:
                print("❌ 格式错误，只支持一个修饰键 + 一个目标键")
                continue
            
            modifier, target = parts[0].strip(), parts[1].strip()
            
            if modifier not in ['ctrl', 'alt', 'cmd', 'shift']:
                print(f"❌ 不支持的修饰键: {modifier}")
                continue
            
            if not target:
                print("❌ 目标键不能为空")
                continue
            
            # 检查危险组合
            dangerous_combinations = [
                'ctrl+c', 'ctrl+v', 'ctrl+x', 'ctrl+z', 'ctrl+s', 'ctrl+a', 'ctrl+w', 'ctrl+n',
                'alt+tab', 'cmd+c', 'cmd+v', 'cmd+x', 'cmd+z', 'cmd+s', 'cmd+a', 'cmd+w', 'cmd+n'
            ]
            
            if custom_hotkey in dangerous_combinations:
                print(f"⚠️  警告: {custom_hotkey.upper()} 是系统常用快捷键，可能冲突！")
                confirm = input("确定要使用吗？(y/N): ").strip().lower()
                if confirm != 'y':
                    continue
            
            self.config['hotkey'] = custom_hotkey
            print(f"✅ 已设置自定义热键: {custom_hotkey.upper()}")
            break
    
    def _configure_single_key(self):
        """配置单键热键（不推荐）"""
        print("\\n⚠️  单键热键配置 (容易误触发)")
        print("1. 右Command键 (cmd_r)")
        print("2. F12键 (f12)")
        print("3. F11键 (f11)")
        print("4. 其他单键")
        
        while True:
            choice = input("\\n请选择 (1-4): ").strip()
            
            if choice == '1':
                self.config['hotkey'] = 'cmd_r'
                print("✅ 已设置: 右Command键")
                break
            elif choice == '2':
                self.config['hotkey'] = 'f12'
                print("✅ 已设置: F12键")
                break
            elif choice == '3':
                self.config['hotkey'] = 'f11'
                print("✅ 已设置: F11键")
                break
            elif choice == '4':
                custom_key = input("请输入单键名称 (如: f1, f10, 等): ").strip().lower()
                if custom_key:
                    self.config['hotkey'] = custom_key
                    print(f"✅ 已设置: {custom_key.upper()}")
                    break
                else:
                    print("❌ 不能为空")
            else:
                print("❌ 无效选择")
        
    def setup_components(self):
        logger.info("初始化 VibeScribe 组件...")
        
        # 音频录制器
        self.audio_recorder = AudioRecorder(
            sample_rate=self.config['sample_rate'],
            channels=self.config['channels'],
            chunk_size=self.config['chunk_size']
        )
        
        # 语音识别器
        try:
            self.speech_recognizer = SpeechRecognizer(self.config)
        except Exception as e:
            logger.error(f"语音识别器初始化失败: {e}")
            engine = self.config.get('speech_engine', 'whisper')
            if engine == 'whisper':
                logger.info("请安装 Whisper: pip install openai-whisper")
            elif engine == 'vosk':
                logger.info("请运行 ./vibescribe.sh --install 下载 Vosk 模型")
            sys.exit(1)
        
        # 文本增强器（支持禁用）
        self.text_enhancer = TextEnhancer(self.config)
        self.enhance_mode = self.config.get('enhance_mode', True)
        
        # 键盘控制器
        self.keyboard_manager = KeyboardManager()
        
        logger.info("所有组件初始化成功")
        
        # 显示详细的当前配置
        logger.info("=" * 60)
        logger.info("📊 当前配置信息:")
        
        # 语音识别详细信息
        engine_info = self.speech_recognizer.get_engine_info()
        engine = self.config.get('speech_engine', 'whisper')
        language_map = {'zh': '中文', 'en': '英文', 'auto': '自动检测'}
        language = language_map.get(self.config.get('language', 'zh'), '未知')
        
        logger.info(f"🎤 语音识别引擎: {engine_info['engine']} ({engine_info['type']})")
        logger.info(f"📦 语音模型: {engine_info['model']}")
        logger.info(f"🏢 模型来源: {engine_info['source']}")
        logger.info(f"🌍 识别语言: {language}")
        logger.info(f"🎵 采样率: {self.config['sample_rate']}Hz")
        logger.info(f"⌨️ 录音热键: {self.config['hotkey']}")
        logger.info(f"✨ 文本增强: {'启用' if self.enhance_mode else '禁用'}")
        
        # 显示输出模式
        output_mode = self.config.get('output_mode', 'direct')
        output_mode_display = "编辑模式 (弹窗编辑)" if output_mode == 'edit' else "直接粘贴模式"
        logger.info(f"📤 输出模式: {output_mode_display}")
        
        if self.enhance_mode:
            provider = self.config.get('ai_provider', 'none')
            model = self.config.get('model', 'unknown')
            logger.info(f"🤖 AI服务商: {provider}")
            logger.info(f"🧠 AI模型: {model}")
            
            # 显示增强器的提示词信息
            if hasattr(self.text_enhancer, 'system_prompt'):
                prompt_preview = self.text_enhancer.system_prompt[:100] + "..." if len(self.text_enhancer.system_prompt) > 100 else self.text_enhancer.system_prompt
                logger.info(f"💬 增强提示词: {prompt_preview}")
        
        logger.info("=" * 60)
    
    def on_press(self, key):
        try:
            hotkey = self.config['hotkey']
            
            # 追踪修饰键
            if key in [Key.ctrl, Key.ctrl_l, Key.ctrl_r]:
                self.modifier_keys_pressed.add('ctrl')
            elif key in [Key.cmd, Key.cmd_l, Key.cmd_r]:
                self.modifier_keys_pressed.add('cmd')
            elif key in [Key.alt, Key.alt_l, Key.alt_r]:
                self.modifier_keys_pressed.add('alt')
            elif key == Key.shift:
                self.modifier_keys_pressed.add('shift')
            
            # 检查组合键
            if self._check_hotkey_combination(key, hotkey):
                if not self.is_hotkey_pressed:
                    self.is_hotkey_pressed = True
                    self.target_key_pressed = True
                    self.start_recording()
                    
        except AttributeError:
            pass
    
    def _check_hotkey_combination(self, key, hotkey):
        """检查是否匹配热键组合"""
        # 组合键格式: "ctrl+m", "cmd+e", "alt+r" 等
        if '+' in hotkey:
            parts = hotkey.split('+')
            modifier = parts[0].strip()
            target_key = parts[1].strip()
            
            # 检查修饰键是否按下
            modifier_pressed = modifier in self.modifier_keys_pressed
            
            # 检查目标键是否匹配
            target_key_match = False
            if hasattr(key, 'char') and key.char:
                target_key_match = key.char.lower() == target_key.lower()
            elif hasattr(key, 'name'):
                target_key_match = key.name.lower() == target_key.lower()
            
            return modifier_pressed and target_key_match
        else:
            # 单键热键（保持向后兼容）
            if hotkey in ['cmd', 'ctrl', 'alt']:
                return hotkey in self.modifier_keys_pressed
            elif hasattr(key, 'char') and key.char:
                return key.char.lower() == hotkey.lower()
        
        return False
    
    def on_release(self, key):
        try:
            hotkey = self.config['hotkey']
            
            # 移除释放的修饰键
            if key in [Key.ctrl, Key.ctrl_l, Key.ctrl_r]:
                self.modifier_keys_pressed.discard('ctrl')
            elif key in [Key.cmd, Key.cmd_l, Key.cmd_r]:
                self.modifier_keys_pressed.discard('cmd')
            elif key in [Key.alt, Key.alt_l, Key.alt_r]:
                self.modifier_keys_pressed.discard('alt')
            elif key == Key.shift:
                self.modifier_keys_pressed.discard('shift')
            
            # 检查是否应该停止录音
            should_stop_recording = False
            
            if '+' in hotkey:
                # 组合键：释放任何一个组合键的组成部分都停止录音
                parts = hotkey.split('+')
                modifier = parts[0].strip()
                target_key = parts[1].strip()
                
                # 修饰键释放
                if key in [Key.ctrl, Key.ctrl_l, Key.ctrl_r] and modifier == 'ctrl':
                    should_stop_recording = True
                elif key in [Key.cmd, Key.cmd_l, Key.cmd_r] and modifier == 'cmd':
                    should_stop_recording = True
                elif key in [Key.alt, Key.alt_l, Key.alt_r] and modifier == 'alt':
                    should_stop_recording = True
                    
                # 目标键释放
                if hasattr(key, 'char') and key.char and key.char.lower() == target_key.lower():
                    should_stop_recording = True
                elif hasattr(key, 'name') and key.name.lower() == target_key.lower():
                    should_stop_recording = True
            else:
                # 单键热键（向后兼容）
                if hotkey in ['cmd', 'ctrl', 'alt']:
                    if (key in [Key.ctrl, Key.ctrl_l, Key.ctrl_r] and hotkey == 'ctrl') or \
                       (key in [Key.cmd, Key.cmd_l, Key.cmd_r] and hotkey == 'cmd') or \
                       (key in [Key.alt, Key.alt_l, Key.alt_r] and hotkey == 'alt'):
                        should_stop_recording = True
                elif hasattr(key, 'char') and key.char and key.char.lower() == hotkey.lower():
                    should_stop_recording = True
            
            # 执行停止录音
            if should_stop_recording and self.is_hotkey_pressed:
                self.is_hotkey_pressed = False
                self.target_key_pressed = False
                self.stop_recording_and_process()
            
            # ESC键退出
            if key == Key.esc:
                logger.info("ESC键按下，退出程序...")
                self.should_exit = True
                return False
            
            # Q键退出（备选，只在不是录音热键时）
            if hasattr(key, 'char') and key.char and key.char.lower() == 'q' and 'q' not in hotkey.lower():
                logger.info("Q键按下，退出程序...")
                self.should_exit = True
                return False
                
        except AttributeError:
            pass
    
    def start_recording(self):
        logger.info("🎤 开始录音...")
        
        output_mode = self.config.get('output_mode', 'direct')
        hotkey_display = self.config.get('hotkey', '热键')
        
        if output_mode == 'edit':
            # 编辑模式：启动统一录音编辑器
            self.unified_editor_process = None
            self._start_unified_editor()
            # 开始录音
            self.audio_recorder.start_recording()
        else:
            # 直接粘贴模式：使用简单录音指示器
            self.audio_recorder.start_recording()
            show_recording_indicator(hotkey_display)
    
    def _start_unified_editor(self):
        """启动统一录音编辑器子进程"""
        try:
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
                text=True
            )
            
            logger.info("🎨 统一录音编辑器已启动")
            
        except Exception as e:
            logger.error(f"启动统一编辑器失败: {e}")
            self.unified_editor_process = None
    
    def _start_unified_recording(self):
        """启动统一录音编辑器模式"""
        logger.info("🎨 启动统一录音编辑器...")
        
        # 停止键盘监听避免冲突
        logger.info("⏸️ 停止键盘监听")
        if hasattr(self, 'keyboard_listener'):
            self.keyboard_listener.stop()
            import time
            time.sleep(0.1)
        
        try:
            # 启动统一编辑器
            hotkey_display = self.config.get('hotkey', '热键')
            
            # 在独立线程中处理录音和识别
            import threading
            recognition_thread = threading.Thread(
                target=self._handle_recording_in_background,
                daemon=True
            )
            recognition_thread.start()
            
            # 运行统一录音编辑器（阻塞直到用户完成）
            result = show_unified_recording_editor(hotkey_display)
            
            # 处理结果
            self._handle_unified_result(result)
            
        except Exception as e:
            logger.error(f"❌ 统一录音编辑器错误: {e}")
        finally:
            # 重新启动键盘监听
            logger.info("▶️ 重新启动键盘监听")
            time.sleep(0.2)
            self._restart_keyboard_listener()
    
    def stop_recording_and_process(self):
        logger.info("🛑 停止录音，处理中...")
        
        output_mode = self.config.get('output_mode', 'direct')
        
        if output_mode == 'edit' and hasattr(self, 'unified_editor_process') and self.unified_editor_process:
            # 编辑模式：更新统一编辑器状态
            self._update_unified_editor_status('processing')
            
            # 停止录音并处理
            audio_data = self.audio_recorder.stop_recording()
            if audio_data is None or len(audio_data) == 0:
                logger.warning("没有录音数据")
                self._update_unified_editor_status('complete', '')
                return
            
            # 语音识别
            recognized_text = self.speech_recognizer.recognize(audio_data)
            if not recognized_text:
                logger.warning("未识别到文本")
                self._update_unified_editor_status('complete', '')
                return
            
            # 文本增强
            if self.enhance_mode:
                final_text = self.text_enhancer.enhance(recognized_text)
                if final_text != recognized_text:
                    logger.info(f"增强结果: {final_text}")
            else:
                final_text = recognized_text
            
            # 更新统一编辑器为编辑状态
            self._update_unified_editor_status('complete', final_text)
            
            # 等待用户操作
            self._wait_for_unified_editor_result()
            
            # 重新启动键盘监听
            logger.info("▶️ 重新启动键盘监听")
            import time
            time.sleep(0.2)
            self._restart_keyboard_listener()
            
            # 处理自动输入
            if hasattr(self, 'pending_auto_input') and self.pending_auto_input:
                self.pending_auto_input = False
                time.sleep(0.5)  # 给用户时间切换到目标窗口
                
                # 从临时文件读取文本
                try:
                    text_file = '/tmp/vibescribe_text.txt'
                    if os.path.exists(text_file):
                        with open(text_file, 'r', encoding='utf-8') as f:
                            text = f.read()
                        
                        if text:
                            logger.info(f"📝 执行自动输入: {text[:50]}...")
                            # 确保文本在剪贴板中
                            import pyperclip
                            pyperclip.copy(text)
                            # 执行粘贴
                            self.keyboard_manager.paste_text(text)
                        else:
                            logger.warning("文本为空，无法自动输入")
                        
                        # 清理临时文件
                        try:
                            os.remove(text_file)
                        except:
                            pass
                    else:
                        logger.warning("找不到临时文本文件")
                except Exception as e:
                    logger.error(f"自动输入失败: {e}")
        else:
            # 原有流程
            return self._process_recording_for_direct_mode()
    
    def _process_recording_for_direct_mode(self):
        """处理直接粘贴模式的录音"""
        # 切换录音指示器到文字处理状态
        switch_recording_to_processing()
        
        # 获取录音数据
        audio_data = self.audio_recorder.stop_recording()
        if audio_data is None or len(audio_data) == 0:
            logger.warning("没有录音数据")
            hide_recording_indicator()
            return
        
        # 语音识别
        recognized_text = self.speech_recognizer.recognize(audio_data)
        if not recognized_text:
            logger.warning("未识别到文本")
            hide_recording_indicator()
            return
        
        # 显示语音识别详情
        engine = self.config.get('speech_engine', 'whisper')
        if engine == 'whisper':
            model_size = self.config.get('whisper_model', 'small')
            logger.info(f"🎤 Whisper-{model_size} 识别结果: {recognized_text}")
        else:
            model_path = self.config.get('vosk_model_path', '')
            model_name = os.path.basename(model_path)
            logger.info(f"🎤 Vosk [{model_name}] 识别结果: {recognized_text}")
        
        # 文本处理（可能启用或禁用增强）
        if self.enhance_mode:
            final_text = self.text_enhancer.enhance(recognized_text)
            if final_text != recognized_text:
                logger.info(f"增强结果: {final_text}")
        else:
            final_text = recognized_text
        
        # 根据输出模式处理文本
        output_mode = self.config.get('output_mode', 'direct')
        
        if output_mode == 'edit':
            # 编辑模式：显示编辑对话框
            logger.info("🖊️ 打开编辑对话框...")
            
            # 立即隐藏录音指示器，避免两个窗口同时显示
            hide_recording_indicator()
            
            # 完全停止键盘监听，避免与tkinter冲突
            logger.info("⏸️ 完全停止键盘监听")
            if hasattr(self, 'keyboard_listener'):
                self.keyboard_listener.stop()
                # 等待监听器完全停止和录音指示器关闭
                import time
                time.sleep(0.3)  # 增加延迟确保录音指示器完全关闭
            
            try:
                # 运行统一录音编辑器（编辑模式）
                logger.info("🎨 启动统一编辑器...")
                hotkey = self.config.get('hotkey', '热键')
                result = show_unified_recording_editor(hotkey, final_text)
                logger.info(f"🎨 编辑器返回: {result}")
                
                if result == 'confirm_copy':
                    logger.info("✅ 文本已复制到剪贴板")
                elif result == 'confirm_input':
                    logger.info("⌨️ 文本已复制并将自动输入")
                    # 执行自动输入（直接粘贴）
                    self.keyboard_manager.paste_text(final_text)
                elif result == 'cancel':
                    logger.info("❌ 用户取消了编辑")
                else:
                    logger.warning("⚠️ 编辑器异常")
                    
            except Exception as e:
                logger.error(f"❌ 自定义编辑器错误: {e}")
                import traceback
                logger.error(f"详细错误信息: {traceback.format_exc()}")
                # 如果编辑模式失败，回退到直接粘贴
                logger.info("📋 回退到直接粘贴模式")
                self.keyboard_manager.paste_text(final_text)
            finally:
                # 重新启动键盘监听
                logger.info("▶️ 重新启动键盘监听")
                time.sleep(0.2)  # 确保tkinter完全退出
                self._restart_keyboard_listener()
        else:
            # 直接粘贴模式
            self.keyboard_manager.paste_text(final_text)
            # 隐藏录音指示器
            hide_recording_indicator()
    
    def _process_recording_for_unified_editor(self):
        """处理统一编辑器模式的录音"""
        # 获取录音数据
        audio_data = self.audio_recorder.stop_recording()
        if audio_data is None or len(audio_data) == 0:
            logger.warning("没有录音数据")
            return ""
        
        # 语音识别
        recognized_text = self.speech_recognizer.recognize(audio_data)
        if not recognized_text:
            logger.warning("未识别到文本")
            return ""
        
        # 显示语音识别详情
        engine = self.config.get('speech_engine', 'whisper')
        if engine == 'whisper':
            model_size = self.config.get('whisper_model', 'small')
            logger.info(f"🎤 Whisper-{model_size} 识别结果: {recognized_text}")
        else:
            model_path = self.config.get('vosk_model_path', '')
            model_name = os.path.basename(model_path)
            logger.info(f"🎤 Vosk [{model_name}] 识别结果: {recognized_text}")
        
        # 文本增强处理
        if self.enhance_mode:
            final_text = self.text_enhancer.enhance(recognized_text)
            if final_text != recognized_text:
                logger.info(f"增强结果: {final_text}")
        else:
            final_text = recognized_text
        
        return final_text
    
    def _handle_unified_result(self, result):
        """处理统一编辑器的结果"""
        if result == 'confirm_copy':
            logger.info("✅ 文本已复制到剪贴板")
        elif result == 'confirm_input':
            logger.info("⌨️ 文本已复制并将自动输入")
            # 从剪贴板获取文本并自动输入
            try:
                import pyperclip
                text = pyperclip.paste()
                self.keyboard_manager.paste_text(text)
            except:
                logger.warning("无法获取剪贴板内容进行自动输入")
        elif result == 'cancel':
            logger.info("❌ 用户取消了操作")
        else:
            logger.warning("⚠️ 统一编辑器返回未知结果")
    
    def _handle_recording_in_background(self):
        """在后台处理录音和识别"""
        try:
            # 开始录音
            self.audio_recorder.start_recording()
            
            # 等待录音结束 (需要在主程序中通过热键控制)
            # 这里需要等待录音停止的信号
            # TODO: 实现更好的录音控制机制
            
        except Exception as e:
            logger.error(f"后台录音处理错误: {e}")
    
    def _update_unified_editor_status(self, status, text=''):
        """更新统一编辑器的状态"""
        try:
            import json
            status_data = {
                'status': status,
                'text': text
            }
            with open('/tmp/vibescribe_status.txt', 'w', encoding='utf-8') as f:
                json.dump(status_data, f)
        except Exception as e:
            logger.error(f"更新编辑器状态失败: {e}")
    
    def _wait_for_unified_editor_result(self):
        """等待统一编辑器的结果"""
        if not hasattr(self, 'unified_editor_process') or not self.unified_editor_process:
            return
        
        try:
            # 等待子进程结束
            stdout, stderr = self.unified_editor_process.communicate()
            
            # 解析结果
            for line in stdout.split('\n'):
                if line.startswith('RESULT:'):
                    result = line.replace('RESULT:', '').strip()
                    logger.info(f"🎨 编辑器结果: {result}")
                    
                    if result == 'confirm_copy':
                        logger.info("✅ 文本已复制到剪贴板")
                        # 从临时文件读取并确保文本在剪贴板中
                        try:
                            text_file = '/tmp/vibescribe_text.txt'
                            if os.path.exists(text_file):
                                with open(text_file, 'r', encoding='utf-8') as f:
                                    text = f.read()
                                if text:
                                    import pyperclip
                                    pyperclip.copy(text)
                                    logger.info(f"📋 文本已复制: {text[:50]}...")
                                # 清理临时文件
                                try:
                                    os.remove(text_file)
                                except:
                                    pass
                        except Exception as e:
                            logger.error(f"读取文本失败: {e}")
                    elif result == 'confirm_input':
                        logger.info("⌨️ 文本已复制并将自动输入")
                        # 存储要输入的文本
                        self.pending_auto_input = True
                        # 文本已在剪贴板中，稍后在键盘监听重启后输入
                    elif result == 'cancel':
                        logger.info("❌ 用户取消了操作")
                    
                    break
            
            self.unified_editor_process = None
            
        except Exception as e:
            logger.error(f"等待编辑器结果失败: {e}")
    
    def _restart_keyboard_listener(self):
        """重新启动键盘监听"""
        try:
            if hasattr(self, 'keyboard_listener') and self.keyboard_listener:
                self.keyboard_listener.stop()
            
            self.keyboard_listener = keyboard.Listener(
                on_press=self.on_press,
                on_release=self.on_release
            )
            self.keyboard_listener.start()
            logger.info("✅ 键盘监听已重新启动")
        except Exception as e:
            logger.error(f"重启键盘监听失败: {e}")
    
    def run(self):
        print("\n" + "="*50)
        print("🎙️ VibeScribe 正在运行")
        print("="*50)
        
        # 显示使用说明
        hotkey_display = {
            'cmd': 'Command键',
            'cmd_r': '右Command键',
            'ctrl': 'Control键'
        }.get(self.config['hotkey'], self.config['hotkey'].upper())
        
        print(f"\n📌 使用方法:")
        print(f"  • 按住 [{hotkey_display}] 录音")
        print(f"  • 松开按键自动处理并输入")
        print(f"  • 按 [ESC]、[Q] 或 [Ctrl+C] 退出程序")
        
        print(f"\n⚙️ 当前设置:")
        print(f"  • 文本增强: {'✅ 启用' if self.enhance_mode else '❌ 禁用'}")
        if self.enhance_mode:
            provider_display = {
                'anthropic': 'Claude (Anthropic)',
                'qwen': '通义千问',
                'gitee': f"Gitee AI ({self.config.get('model', '')})"
            }.get(self.config.get('ai_provider', ''), self.config.get('ai_provider', ''))
            print(f"  • AI服务: {provider_display}")
        
        # 显示输出模式
        output_mode = self.config.get('output_mode', 'direct')
        output_mode_display = "📝 编辑模式 (弹窗编辑)" if output_mode == 'edit' else "📋 直接粘贴"
        print(f"  • 输出模式: {output_mode_display}")
        
        # 显示语言设置
        language = self.config.get('language', 'zh')
        language_display = {'zh': '中文', 'en': '英文', 'auto': '自动检测'}.get(language, '未知')
        print(f"  • 识别语言: {language_display}")
        
        print("\n💡 提示: 如需修改配置，请删除 config.json 后重新运行")
        print("💡 提示: 按 Ctrl+C 或 ESC 键退出程序")
        print("="*50 + "\n")
        
        # 启动键盘监听
        try:
            self.keyboard_listener = keyboard.Listener(
                on_press=self.on_press,
                on_release=self.on_release
            )
            self.keyboard_listener.start()
            
            # 主循环，检查退出条件
            while not self.should_exit:
                try:
                    time.sleep(0.1)  # 避免CPU占用过高
                except KeyboardInterrupt:
                    logger.info("\n检测到 Ctrl+C，正在退出...")
                    break
                    
        except KeyboardInterrupt:
            logger.info("\n正在退出 VibeScribe...")
        finally:
            if hasattr(self, 'keyboard_listener'):
                self.keyboard_listener.stop()

def main():
    try:
        # 检查命令行参数
        import argparse
        parser = argparse.ArgumentParser(description='VibeScribe 语音转文字工具')
        parser.add_argument('--engine', choices=['whisper', 'vosk'], help='直接指定语音引擎，跳过选择')
        parser.add_argument('--whisper-model', choices=['tiny', 'base', 'small', 'medium', 'large'], 
                          default='small', help='Whisper模型大小 (默认: small)')
        parser.add_argument('--language', choices=['zh', 'en', 'auto'], default='zh', help='识别语言 (默认: zh)')
        parser.add_argument('--output-mode', choices=['direct', 'edit'], help='输出模式: direct=直接粘贴, edit=编辑模式')
        parser.add_argument('--hotkey', type=str, help='热键配置: ctrl+m, ctrl+e, alt+m, f12等')
        parser.add_argument('--quick', action='store_true', help='快速启动，使用默认设置')
        
        args = parser.parse_args()
        
        # 创建应用实例
        if args.quick or args.engine or args.output_mode or args.hotkey:
            # 快速启动模式
            print("🚀 快速启动模式")
            app = VibeScribe(quick_start=True, engine_args=args)
        else:
            app = VibeScribe()
        
        app.run()
    except KeyboardInterrupt:
        logger.info("\n正在退出 VibeScribe...")
    except Exception as e:
        logger.error(f"程序错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()