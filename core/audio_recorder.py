import sounddevice as sd
import numpy as np
import queue
import threading
import platform
import subprocess
from utils.logger import setup_logger

logger = setup_logger(__name__)

class AudioRecorder:
    def __init__(self, sample_rate=16000, channels=1, chunk_size=1024):
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.audio_queue = queue.Queue()
        self.is_recording = False
        self.recording_thread = None
        self.audio_data = []
        
        # 初始化时检查麦克风权限和设备
        self.check_microphone_permission()
        self.check_audio_devices()
        
    def check_microphone_permission(self):
        """检查麦克风权限"""
        system = platform.system()
        
        if system == "Darwin":  # macOS
            try:
                # 使用 system_profiler 检查麦克风权限
                result = subprocess.run([
                    'system_profiler', 'SPAudioDataType'
                ], capture_output=True, text=True, encoding='utf-8', timeout=5)
                
                if result.returncode == 0:
                    logger.info("✅ macOS 音频系统可访问")
                else:
                    logger.warning("⚠️ 无法访问 macOS 音频系统信息")
                    
                # 尝试列出音频设备来检测权限
                devices = sd.query_devices()
                input_devices = [d for d in devices if d['max_input_channels'] > 0]
                
                if input_devices:
                    logger.info(f"🎤 找到 {len(input_devices)} 个输入设备")
                    default_input = sd.query_devices(kind='input')
                    logger.info(f"🎯 默认输入设备: {default_input['name']}")
                else:
                    logger.error("❌ 没有找到可用的输入设备！")
                    
            except Exception as e:
                logger.error(f"❌ 麦克风权限检查失败: {e}")
                logger.warning("⚠️ 可能需要在 系统偏好设置 → 安全性与隐私 → 麦克风 中授权")
                
        elif system == "Windows":
            logger.info("🪟 Windows 系统 - 请确保已授权麦克风权限")
        elif system == "Linux":
            logger.info("🐧 Linux 系统 - 请确保音频设备可访问")
    
    def check_audio_devices(self):
        """检查音频设备状态"""
        try:
            logger.info("🔍 检查可用音频设备...")
            devices = sd.query_devices()
            
            # 检查默认设备
            try:
                default_input = sd.query_devices(kind='input')
                logger.info(f"📥 默认输入设备: {default_input['name']}")
                logger.info(f"   采样率: {default_input['default_samplerate']}Hz")
                logger.info(f"   输入声道: {default_input['max_input_channels']}")
            except Exception as e:
                logger.error(f"❌ 无法获取默认输入设备: {e}")
            
            # 列出所有输入设备
            input_devices = []
            for i, device in enumerate(devices):
                if device['max_input_channels'] > 0:
                    input_devices.append((i, device))
                    
            if input_devices:
                logger.info(f"🎤 可用输入设备 ({len(input_devices)} 个):")
                for idx, device in input_devices[:3]:  # 只显示前3个
                    logger.info(f"   {idx}: {device['name']} ({device['max_input_channels']} 声道)")
            else:
                logger.error("❌ 没有找到可用的输入设备")
                
        except Exception as e:
            logger.error(f"❌ 检查音频设备失败: {e}")

    def audio_callback(self, indata, frames, time, status):
        """音频数据回调函数"""
        if status:
            logger.warning(f"🔊 音频回调状态: {status}")
        if self.is_recording:
            # 检查输入数据质量
            max_level = np.max(np.abs(indata))
            if max_level > 0.001:  # 有明显音频信号
                logger.debug(f"🎵 收到音频数据: {indata.shape}, 最大值: {max_level:.3f}")
            self.audio_queue.put(indata.copy())
    
    def start_recording(self):
        if self.is_recording:
            return
            
        logger.info("Starting audio recording...")
        self.is_recording = True
        self.audio_data = []
        
        # 清空队列
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
        self.audio_queue = queue.Queue()
        
        self.stream = sd.InputStream(
            callback=self.audio_callback,
            channels=self.channels,
            samplerate=self.sample_rate,
            blocksize=self.chunk_size,
            dtype='float32'  # 使用float32格式，更兼容
        )
        self.stream.start()
        
        self.recording_thread = threading.Thread(target=self._recording_worker)
        self.recording_thread.start()
    
    def _recording_worker(self):
        while self.is_recording:
            try:
                data = self.audio_queue.get(timeout=0.1)
                self.audio_data.append(data)
            except queue.Empty:
                continue
    
    def stop_recording(self):
        if not self.is_recording:
            return None
            
        logger.info("Stopping audio recording...")
        self.is_recording = False
        
        if self.stream:
            self.stream.stop()
            self.stream.close()
        
        if self.recording_thread:
            self.recording_thread.join(timeout=1)
        
        if self.audio_data:
            # 合并所有音频数据
            audio_array = np.concatenate(self.audio_data, axis=0)
            
            # 确保是单声道
            if len(audio_array.shape) > 1 and audio_array.shape[1] > 1:
                logger.debug("🔄 转换多声道音频为单声道")
                audio_array = np.mean(audio_array, axis=1)
            
            # 如果是多维数组，降维处理
            if len(audio_array.shape) > 1:
                audio_array = audio_array.flatten()
            
            logger.info(f"📊 录音完成: {len(audio_array)/self.sample_rate:.1f}秒, {len(audio_array)}采样点")
            logger.info(f"🎵 音频格式: {audio_array.dtype}, shape: {audio_array.shape}")
            
            # 详细的音频质量诊断
            max_amplitude = np.max(np.abs(audio_array))
            mean_amplitude = np.mean(np.abs(audio_array))
            rms_amplitude = np.sqrt(np.mean(audio_array**2))
            
            logger.info(f"🔊 音频质量分析:")
            logger.info(f"   最大振幅: {max_amplitude:.6f}")
            logger.info(f"   平均振幅: {mean_amplitude:.6f}")
            logger.info(f"   RMS振幅: {rms_amplitude:.6f}")
            
            if max_amplitude == 0:
                logger.error("❌ 录音数据全为零 - 麦克风可能没有权限或被其他应用占用")
            elif max_amplitude < 0.001:
                logger.warning(f"⚠️ 录音信号很弱 (最大: {max_amplitude:.6f}) - 请检查麦克风音量或权限")
            elif max_amplitude < 0.01:
                logger.warning(f"⚠️ 录音信号较弱 (最大: {max_amplitude:.6f}) - 建议说话大声一些")
            else:
                logger.info(f"✅ 录音信号良好 (最大: {max_amplitude:.6f})")
            
            return audio_array  # 直接返回numpy数组，不转换为bytes
        else:
            logger.error("❌ 没有录制到任何音频数据")
            return None