import json
import os
import tempfile
import numpy as np
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SpeechRecognizer:
    
    def _check_and_download_model(self, model_name):
        """检查并下载Whisper模型"""
        from pathlib import Path
        import subprocess
        import sys
        
        # Whisper缓存目录
        cache_dir = Path.home() / ".cache" / "whisper"
        model_path = cache_dir / f"{model_name}.pt"
        
        if model_path.exists():
            logger.info(f"✅ 模型已存在: {model_path}")
            return True
        
        logger.warning(f"⚠️  模型 {model_name} 未找到，尝试下载...")
        
        try:
            # 尝试使用我们的下载器
            downloader_script = Path(__file__).parent.parent / "model_downloader.py"
            if downloader_script.exists():
                logger.info("🔽 使用增强下载器...")
                result = subprocess.run([
                    sys.executable, str(downloader_script), "download", model_name
                ], capture_output=True, text=True, timeout=300)
                
                if result.returncode == 0:
                    logger.info("✅ 模型下载成功")
                    return True
                else:
                    logger.warning(f"⚠️  增强下载器失败: {result.stderr}")
            
            # 回退到官方下载
            logger.info("🔄 尝试官方下载...")
            import whisper
            whisper.load_model(model_name)  # 这会触发下载
            return True
            
        except Exception as e:
            logger.error(f"❌ 模型下载失败: {e}")
            return False

    def __init__(self, config):
        """
        初始化语音识别器
        支持多种引擎：Vosk (离线) 和 Whisper (离线)
        """
        self.config = config
        self.engine = config.get('speech_engine', 'whisper')
        self.sample_rate = config.get('sample_rate', 16000)
        self.language = config.get('language', 'zh')
        
        logger.info(f"🎤 初始化语音识别引擎: {self.engine}")
        
        if self.engine == 'whisper':
            self._init_whisper()
        elif self.engine == 'vosk':
            self._init_vosk()
        else:
            logger.error(f"不支持的语音引擎: {self.engine}")
            raise ValueError(f"Unsupported speech engine: {self.engine}")
    
    def _init_whisper(self):
        """初始化 Whisper 引擎 - 延迟加载模式"""
        try:
            import whisper
            
            # 获取模型大小
            self.model_size = self.config.get('whisper_model', 'small')
            self.whisper_model = None  # 延迟加载
            
            logger.info(f"🎤 Whisper 引擎已初始化")
            logger.info(f"📦 配置模型: {self.model_size}")
            logger.info(f"🌍 识别语言: {'中文' if self.language == 'zh' else '英文' if self.language == 'en' else '自动检测'}")
            logger.info(f"⏰ 模型将在首次使用时加载")
            
        except ImportError:
            logger.error("❌ openai-whisper 未安装")
            logger.info("请运行: pip install openai-whisper")
            raise ImportError("openai-whisper package not found")
    
    def _load_whisper_model_if_needed(self):
        """按需加载 Whisper 模型"""
        if self.whisper_model is None:
            try:
                import whisper
                
                logger.info(f"🔄 首次使用，正在加载 Whisper 模型: {self.model_size}")
                logger.info("📥 如果模型未下载，将自动下载...")
                
                self.whisper_model = whisper.load_model(self.model_size)
                
                logger.info(f"✅ Whisper 模型加载成功")
                logger.info(f"📦 模型详情: whisper-{self.model_size}")
                logger.info(f"🏢 模型来源: OpenAI")
                logger.info(f"📊 模型规模: {self._get_model_size_desc(self.model_size)}")
                
            except Exception as e:
                logger.error(f"❌ Whisper 模型加载失败: {e}")
                raise
    
    def _init_vosk(self):
        """初始化 Vosk 引擎（保留兼容）"""
        try:
            import vosk
            
            model_path = self.config.get('vosk_model_path', './models/vosk-model-small-cn-0.22')
            
            if not os.path.exists(model_path):
                logger.error(f"❌ Vosk 模型未找到: {model_path}")
                logger.info("请运行安装脚本下载模型")
                raise FileNotFoundError(f"Vosk model not found: {model_path}")
            
            logger.info(f"🔄 加载 Vosk 模型: {model_path}")
            
            self.vosk_model = vosk.Model(model_path)
            self.vosk_recognizer = vosk.KaldiRecognizer(self.vosk_model, self.sample_rate)
            
            model_name = os.path.basename(model_path)
            language = "中文" if "cn" in model_name else "英文" if "en" in model_name else "未知"
            model_size = "小型" if "small" in model_name else "大型" if "large" in model_name else "中型"
            
            logger.info(f"✅ Vosk 模型加载成功")
            logger.info(f"📦 模型详情: {model_name}")
            logger.info(f"🌍 识别语言: {language}")
            logger.info(f"🏢 模型来源: Alpha Cephei")
            logger.info(f"📊 模型规模: {model_size}")
            
        except ImportError:
            logger.error("❌ vosk 未安装")
            logger.info("请运行: pip install vosk")
            raise ImportError("vosk package not found")
        except Exception as e:
            logger.error(f"❌ Vosk 模型加载失败: {e}")
            raise
    
    def _get_model_size_desc(self, model_size):
        """获取模型规模描述"""
        size_map = {
            'base': '基础型 (平衡速度和准确率)',
            'small': '小型 (推荐，速度快准确率高)'
        }
        return size_map.get(model_size, f"{model_size} (自定义)")
    
    def recognize(self, audio_data):
        """识别音频"""
        if audio_data is None or len(audio_data) == 0:
            logger.warning("❌ 音频数据为空")
            return ""
        
        try:
            if self.engine == 'whisper':
                return self._recognize_whisper(audio_data)
            elif self.engine == 'vosk':
                return self._recognize_vosk(audio_data)
            else:
                logger.error(f"❌ 不支持的引擎: {self.engine}")
                return ""
        except Exception as e:
            logger.error(f"❌ 语音识别失败: {e}")
            return ""
    
    def _recognize_whisper(self, audio_data):
        """使用 Whisper 识别"""
        # 创建临时文件保存音频
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            try:
                # 转换音频格式
                logger.debug(f"🔍 原始音频数据: {type(audio_data)}, dtype={getattr(audio_data, 'dtype', 'N/A')}")
                
                # 确保是numpy数组
                if not isinstance(audio_data, np.ndarray):
                    logger.error(f"❌ 期望numpy数组，获得: {type(audio_data)}")
                    return ""
                
                # 确保是float32格式，已经是[-1,1]范围
                if audio_data.dtype != np.float32:
                    logger.debug(f"🔄 转换数据格式从 {audio_data.dtype} 到 float32")
                    if audio_data.dtype == np.int16:
                        audio_data = audio_data.astype(np.float32) / 32768.0
                    elif audio_data.dtype == np.int32:
                        audio_data = audio_data.astype(np.float32) / 2147483648.0
                    else:
                        audio_data = audio_data.astype(np.float32)
                
                # 确保是单声道
                if len(audio_data.shape) > 1:
                    logger.debug("🔄 转换为单声道")
                    audio_data = np.mean(audio_data, axis=1)
                
                # 检查音频范围和质量
                max_val = np.max(np.abs(audio_data))
                mean_val = np.mean(np.abs(audio_data))
                duration = len(audio_data) / self.sample_rate
                
                logger.info(f"🎵 音频统计: 时长={duration:.1f}s, 最大值={max_val:.3f}, 均值={mean_val:.3f}")
                
                if max_val == 0:
                    logger.warning("⚠️ 音频数据全为零，没有录到声音")
                    return ""
                
                if mean_val < 0.001:
                    logger.warning(f"⚠️ 音频信号太弱 (均值: {mean_val:.6f})，可能声音太小或麦克风有问题")
                    
                if duration < 0.5:
                    logger.warning(f"⚠️ 录音时间太短 ({duration:.1f}s)，可能影响识别效果")
                
                # 轻微归一化（如果超出范围）
                if max_val > 1.0:
                    logger.debug(f"🔄 归一化音频数据 (原最大值: {max_val:.3f})")
                    audio_data = audio_data / max_val
                
                # 保存为wav文件
                import scipy.io.wavfile as wavfile
                # 转回int16格式保存
                audio_int16 = (audio_data * 32767).astype(np.int16)
                wavfile.write(temp_file.name, self.sample_rate, audio_int16)
                
                # 使用 Whisper 识别 - 直接传入音频数组，避免依赖 FFmpeg
                logger.info(f"🔍 使用 Whisper 直接识别音频数组 (避免FFmpeg依赖)")
                
                # 设置识别语言
                language_code = 'chinese' if self.language == 'zh' else 'english' if self.language == 'en' else None
                logger.info(f"🌍 识别语言: {language_code}")
                
                # 确保模型已加载
                self._load_whisper_model_if_needed()
                
                # 直接使用音频数组，不依赖外部文件和 FFmpeg
                result = self.whisper_model.transcribe(
                    audio_data,  # 直接使用音频数组而不是文件
                    language=language_code,
                    fp16=False,  # 兼容性更好
                    verbose=False,
                    no_speech_threshold=0.6,  # 降低无语音阈值
                    logprob_threshold=-1.0    # 降低概率阈值
                )
                
                text = result["text"].strip()
                
                # 获取更多识别信息
                no_speech_prob = result.get("no_speech_prob", 0.0)
                language_prob = result.get("language_prob", 0.0)
                
                logger.info(f"📝 Whisper 原始结果: '{text}'")
                logger.info(f"🎯 无语音概率: {no_speech_prob:.3f}, 语言概率: {language_prob:.3f}")
                
                # 检查segments获取更详细信息
                if 'segments' in result and result['segments']:
                    total_duration = sum(seg.get('end', 0) - seg.get('start', 0) for seg in result['segments'])
                    logger.info(f"⏱️ 识别片段数: {len(result['segments'])}, 总时长: {total_duration:.1f}s")
                    
                    for i, seg in enumerate(result['segments'][:3]):  # 只显示前3个片段
                        logger.debug(f"   片段{i+1}: '{seg.get('text', '')}' [{seg.get('start', 0):.1f}s-{seg.get('end', 0):.1f}s]")
                
                if text:
                    logger.info(f"✅ Whisper 识别成功: '{text}'")
                else:
                    logger.warning(f"⚠️ Whisper 未识别到内容 (无语音概率: {no_speech_prob:.3f})")
                
                return text
                
            except Exception as e:
                logger.error(f"❌ Whisper 识别错误: {e}")
                return ""
            finally:
                # 清理临时文件
                try:
                    os.unlink(temp_file.name)
                except:
                    pass
    
    def _recognize_vosk(self, audio_data):
        """使用 Vosk 识别（兼容保留）"""
        try:
            # 转换音频数据格式
            if isinstance(audio_data, np.ndarray):
                audio_bytes = (audio_data * 32767).astype(np.int16).tobytes()
            else:
                audio_bytes = audio_data
            
            logger.debug(f"🔍 使用 Vosk 识别音频...")
            
            if self.vosk_recognizer.AcceptWaveform(audio_bytes):
                result = json.loads(self.vosk_recognizer.Result())
                text = result.get('text', '')
            else:
                partial = json.loads(self.vosk_recognizer.PartialResult())
                text = partial.get('partial', '')
            
            final_result = json.loads(self.vosk_recognizer.FinalResult())
            final_text = final_result.get('text', '')
            
            result_text = final_text if final_text else text
            
            if result_text:
                logger.debug(f"✅ Vosk 识别成功: {result_text}")
            else:
                logger.warning("⚠️ Vosk 未识别到内容")
            
            return result_text
            
        except Exception as e:
            logger.error(f"❌ Vosk 识别错误: {e}")
            return ""
    
    def get_engine_info(self):
        """获取当前引擎信息"""
        if self.engine == 'whisper':
            model_size = self.config.get('whisper_model', 'small')
            return {
                'engine': 'Whisper',
                'model': f'whisper-{model_size}',
                'source': 'OpenAI',
                'type': '离线神经网络'
            }
        elif self.engine == 'vosk':
            model_path = self.config.get('vosk_model_path', '')
            model_name = os.path.basename(model_path)
            return {
                'engine': 'Vosk', 
                'model': model_name,
                'source': 'Alpha Cephei',
                'type': '离线传统模型'
            }
        else:
            return {
                'engine': 'Unknown',
                'model': 'Unknown',
                'source': 'Unknown', 
                'type': 'Unknown'
            }