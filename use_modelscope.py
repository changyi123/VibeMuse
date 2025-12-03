#!/usr/bin/env python3
"""
使用ModelScope下载Whisper模型的替代方案
适用于HuggingFace和Gitee都无法访问的情况
"""

import os
import sys

def setup_modelscope():
    """配置使用ModelScope镜像"""
    print("🚀 配置使用ModelScope (阿里云)镜像...")
    
    # 安装modelscope
    print("📦 安装modelscope...")
    os.system("pip install modelscope -i https://pypi.tuna.tsinghua.edu.cn/simple")
    
    print("\n✅ ModelScope配置完成！")
    print("\n📖 使用说明:")
    print("1. 修改 config.json，将 whisper_model 设置为 'modelscope'")
    print("2. 重新运行 ./start.sh")
    print("\n或者直接运行：")
    print("python3 vibemuse_desktop.py --use-modelscope")

def download_whisper_from_modelscope():
    """从ModelScope下载Whisper模型"""
    try:
        from modelscope import snapshot_download
        
        print("🔄 从ModelScope下载Whisper模型...")
        
        # 下载whisper-base模型
        model_dir = snapshot_download(
            'damo/speech_whisper-base_asr_16k',
            cache_dir=os.path.expanduser('~/.cache/modelscope')
        )
        
        print(f"✅ 模型下载成功: {model_dir}")
        return model_dir
        
    except Exception as e:
        print(f"❌ 下载失败: {e}")
        return None

if __name__ == "__main__":
    if "--download" in sys.argv:
        download_whisper_from_modelscope()
    else:
        setup_modelscope()