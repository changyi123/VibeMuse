#!/usr/bin/env python3
"""
Whisper模型下载器 - 解决网络问题
支持多种下载方式和镜像源
"""

import os
import sys
import requests
import hashlib
from pathlib import Path
import tempfile
import shutil
from urllib.parse import urlparse
import time


class WhisperModelDownloader:
    """Whisper模型下载器"""
    
    # 官方模型信息
    MODELS = {
        "tiny": {
            "url": "https://openaipublic.azureedge.net/main/whisper/models/39ecf51c32ac6fd3c85b2c2feff23d6b49b1b50d0d7e5f8088b30ba1e19a0f7f/tiny.pt",
            "size": "39 MB",
            "sha256": "39ecf51c32ac6fd3c85b2c2feff23d6b49b1b50d0d7e5f8088b30ba1e19a0f7f"
        },
        "base": {
            "url": "https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt",
            "size": "74 MB", 
            "sha256": "ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e"
        },
        "small": {
            "url": "https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17411a391d/small.pt",
            "size": "244 MB",
            "sha256": "9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17411a391d"
        },
        "medium": {
            "url": "https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt",
            "size": "769 MB",
            "sha256": "345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1"
        },
        "large": {
            "url": "https://openaipublic.azureedge.net/main/whisper/models/81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524/large-v2.pt",
            "size": "1550 MB",
            "sha256": "81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524"
        }
    }
    
    # 镜像源列表
    MIRRORS = [
        # 官方源
        "https://openaipublic.azureedge.net/main/whisper/models/",
        # GitHub镜像
        "https://github.com/openai/whisper/releases/download/v20230314/",
        # 其他可能的镜像源
        "https://huggingface.co/openai/whisper-{model}/resolve/main/pytorch_model.bin"
    ]
    
    def __init__(self):
        # Whisper缓存目录
        self.cache_dir = Path.home() / ".cache" / "whisper"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
    def get_model_path(self, model_name):
        """获取模型本地路径"""
        return self.cache_dir / f"{model_name}.pt"
    
    def is_model_downloaded(self, model_name):
        """检查模型是否已下载"""
        model_path = self.get_model_path(model_name)
        if not model_path.exists():
            return False
            
        # 验证文件完整性
        if model_name in self.MODELS:
            expected_hash = self.MODELS[model_name]["sha256"]
            actual_hash = self.calculate_file_hash(model_path)
            return actual_hash == expected_hash
        
        return True
    
    def calculate_file_hash(self, file_path):
        """计算文件SHA256哈希值"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    
    def download_with_progress(self, url, file_path, expected_size=None):
        """带进度条的下载"""
        try:
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            if expected_size:
                print(f"📦 模型大小: {expected_size}")
            
            downloaded = 0
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            print(f"\r⬇️ 下载进度: {percent:.1f}% ({downloaded//1024//1024}MB/{total_size//1024//1024}MB)", end='', flush=True)
            
            print("\n✅ 下载完成")
            return True
            
        except Exception as e:
            print(f"\n❌ 下载失败: {e}")
            return False
    
    def download_model(self, model_name, force=False):
        """下载指定模型"""
        if model_name not in self.MODELS:
            print(f"❌ 不支持的模型: {model_name}")
            return False
        
        model_path = self.get_model_path(model_name)
        
        # 检查是否已存在
        if not force and self.is_model_downloaded(model_name):
            print(f"✅ 模型 {model_name} 已存在: {model_path}")
            return True
        
        model_info = self.MODELS[model_name]
        print(f"\n🔽 下载 Whisper {model_name} 模型...")
        print(f"📁 保存位置: {model_path}")
        
        # 尝试多个下载源
        temp_path = model_path.with_suffix('.tmp')
        
        success = False
        for i, base_url in enumerate(self.MIRRORS):
            print(f"\n🔗 尝试下载源 {i+1}/{len(self.MIRRORS)}")
            
            # 构建完整URL
            if "{model}" in base_url:
                url = base_url.format(model=model_name)
            else:
                filename = f"{model_name}.pt"
                if "github.com" in base_url:
                    filename = f"{model_name}.pt"
                url = base_url + filename
            
            print(f"🌐 URL: {url}")
            
            try:
                if self.download_with_progress(url, temp_path, model_info["size"]):
                    # 验证文件
                    actual_hash = self.calculate_file_hash(temp_path)
                    expected_hash = model_info["sha256"]
                    
                    if actual_hash == expected_hash:
                        # 移动到最终位置
                        shutil.move(temp_path, model_path)
                        print(f"✅ 模型验证成功并保存到: {model_path}")
                        success = True
                        break
                    else:
                        print(f"❌ 文件校验失败")
                        temp_path.unlink(missing_ok=True)
                
            except Exception as e:
                print(f"❌ 下载源 {i+1} 失败: {e}")
                temp_path.unlink(missing_ok=True)
                continue
        
        if not success:
            print(f"\n❌ 所有下载源都失败了")
            return False
        
        return True
    
    def list_models(self):
        """列出所有可用模型"""
        print("\n📋 Whisper 模型列表:")
        print("=" * 50)
        
        for name, info in self.MODELS.items():
            status = "✅ 已下载" if self.is_model_downloaded(name) else "⬇️ 需下载"
            print(f"{name:10} | {info['size']:>8} | {status}")
        
        print("=" * 50)
    
    def download_recommended(self):
        """下载推荐模型组合"""
        print("🎯 下载推荐模型组合...")
        
        # 下载 tiny (快速测试) 和 small (日常使用)
        models_to_download = ["tiny", "small"]
        
        success_count = 0
        for model in models_to_download:
            print(f"\n📦 下载模型: {model}")
            if self.download_model(model):
                success_count += 1
        
        print(f"\n🎉 下载完成! 成功: {success_count}/{len(models_to_download)}")
        return success_count == len(models_to_download)


def create_offline_setup():
    """创建离线安装包"""
    print("📦 创建离线安装包...")
    
    downloader = WhisperModelDownloader()
    
    # 创建离线包目录
    offline_dir = Path("whisper_offline_models")
    offline_dir.mkdir(exist_ok=True)
    
    # 下载核心模型
    models = ["tiny", "small"]
    for model in models:
        if downloader.download_model(model):
            # 复制到离线目录
            src = downloader.get_model_path(model)
            dst = offline_dir / f"{model}.pt"
            shutil.copy2(src, dst)
            print(f"✅ 已添加到离线包: {model}")
    
    # 创建安装脚本
    install_script = offline_dir / "install_models.py"
    install_script.write_text("""#!/usr/bin/env python3
import shutil
from pathlib import Path

def install_models():
    cache_dir = Path.home() / ".cache" / "whisper"
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    current_dir = Path(__file__).parent
    for model_file in current_dir.glob("*.pt"):
        dst = cache_dir / model_file.name
        shutil.copy2(model_file, dst)
        print(f"✅ 已安装: {model_file.name}")

if __name__ == "__main__":
    install_models()
    print("🎉 离线模型安装完成!")
""")
    
    print(f"✅ 离线安装包创建完成: {offline_dir}")
    print("使用方法: python whisper_offline_models/install_models.py")


def main():
    """主函数"""
    print("🎙️ VibeMuse Whisper 模型管理器")
    print("=" * 40)
    
    downloader = WhisperModelDownloader()
    
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python model_downloader.py list              # 列出模型")
        print("  python model_downloader.py download <model>  # 下载指定模型")
        print("  python model_downloader.py recommended       # 下载推荐模型")
        print("  python model_downloader.py offline           # 创建离线包")
        return
    
    command = sys.argv[1]
    
    if command == "list":
        downloader.list_models()
        
    elif command == "download":
        if len(sys.argv) < 3:
            print("❌ 请指定模型名称")
            return
        model_name = sys.argv[2]
        downloader.download_model(model_name)
        
    elif command == "recommended":
        downloader.download_recommended()
        
    elif command == "offline":
        create_offline_setup()
        
    else:
        print(f"❌ 未知命令: {command}")


if __name__ == "__main__":
    main()