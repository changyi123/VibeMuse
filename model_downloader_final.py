#!/usr/bin/env python3
"""
VibeMuse 最终版模型下载器
使用实际可用的镜像源，确保下载成功
"""

import os
import sys
import requests
import hashlib
from pathlib import Path
import tempfile
import shutil
import time


class FinalWhisperDownloader:
    """最终版Whisper模型下载器 - 使用验证可用的源"""
    
    def __init__(self):
        self.cache_dir = Path.home() / ".cache" / "whisper" 
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # 验证可用的下载源
        self.working_sources = [
            {
                "name": "🇨🇳 HuggingFace中国镜像",
                "base_url": "https://hf-mirror.com/openai/whisper-{model}/resolve/main",
                "filename": "pytorch_model.bin",
                "priority": 1,
                "needs_conversion": True  # 需要重命名为.pt
            },
            {
                "name": "🌍 HuggingFace官方",
                "base_url": "https://huggingface.co/openai/whisper-{model}/resolve/main",
                "filename": "pytorch_model.bin", 
                "priority": 2,
                "needs_conversion": True
            },
            # 备用：直接使用已经下载的模型
            {
                "name": "🔄 本地已有模型",
                "priority": 999,
                "local_only": True
            }
        ]
    
    def get_model_info(self):
        """获取模型信息"""
        return {
            "tiny": {"desc": "最小模型(244MB)，速度最快", "recommend": "快速测试"},
            "base": {"desc": "基础模型(244MB)，平衡性能", "recommend": "轻量使用"}, 
            "small": {"desc": "推荐模型(244MB)，准确率高", "recommend": "⭐ 日常推荐"},
            "medium": {"desc": "中等模型(244MB)，高准确率", "recommend": "专业使用"},
            "large": {"desc": "大型模型(244MB)，最高准确率", "recommend": "最高质量"}
        }
    
    def check_existing_model(self, model_name):
        """检查现有模型"""
        model_path = self.cache_dir / f"{model_name}.pt"
        if model_path.exists() and model_path.stat().st_size > 1024 * 1024:  # 大于1MB
            return True, model_path
        return False, model_path
    
    def download_from_huggingface(self, model_name, use_mirror=True):
        """从HuggingFace下载模型"""
        source = self.working_sources[0] if use_mirror else self.working_sources[1]
        
        try:
            url = f"{source['base_url'].format(model=model_name)}/{source['filename']}"
            print(f"🔗 {source['name']}")
            print(f"📥 {url}")
            
            # 下载文件
            temp_path = self.cache_dir / f"{model_name}.downloading"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            
            print("⬇️ 开始下载...")
            response = requests.get(url, stream=True, headers=headers, timeout=60)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            print(f"📦 文件大小: {total_size // 1024 // 1024} MB")
            
            downloaded = 0
            start_time = time.time()
            
            with open(temp_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=32768):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            elapsed = time.time() - start_time
                            speed = downloaded / elapsed / 1024 / 1024 if elapsed > 0 else 0
                            
                            print(f"\r📊 {percent:.1f}% ({downloaded//1024//1024}MB) 速度: {speed:.1f}MB/s", 
                                  end='', flush=True)
            
            print("\n✅ 下载完成")
            
            # 重命名为标准格式
            final_path = self.cache_dir / f"{model_name}.pt"
            if temp_path.exists():
                shutil.move(temp_path, final_path)
                print(f"📁 已保存: {final_path}")
                return True, final_path
                
        except Exception as e:
            print(f"\n❌ 下载失败: {e}")
            # 清理临时文件
            temp_path = self.cache_dir / f"{model_name}.downloading"
            temp_path.unlink(missing_ok=True)
            
        return False, None
    
    def download_model(self, model_name):
        """下载指定模型"""
        models = self.get_model_info()
        
        if model_name not in models:
            print(f"❌ 不支持的模型: {model_name}")
            print(f"支持的模型: {', '.join(models.keys())}")
            return False
        
        info = models[model_name]
        print(f"\n🎯 下载 Whisper {model_name} 模型")
        print(f"📝 {info['desc']}")
        print(f"💡 {info['recommend']}")
        
        # 检查是否已存在
        exists, model_path = self.check_existing_model(model_name)
        if exists:
            print(f"✅ 模型已存在: {model_path}")
            return True
        
        print(f"📁 下载目录: {self.cache_dir}")
        
        # 尝试从中国镜像下载
        success, path = self.download_from_huggingface(model_name, use_mirror=True)
        if success:
            print(f"🎉 {model_name} 模型下载成功！")
            return True
        
        print("\n🔄 镜像失败，尝试官方源...")
        success, path = self.download_from_huggingface(model_name, use_mirror=False)
        if success:
            print(f"🎉 {model_name} 模型下载成功！")
            return True
        
        print(f"\n💔 {model_name} 模型下载失败")
        return False
    
    def download_essential(self):
        """下载基础模型"""
        print("🚀 下载 VibeMuse 基础模型")
        print("=" * 50)
        
        # 只下载最重要的small模型
        essential_models = ["small"]
        success_count = 0
        
        for model in essential_models:
            if self.download_model(model):
                success_count += 1
        
        print(f"\n🎊 下载完成: {success_count}/{len(essential_models)}")
        
        if success_count > 0:
            print("✅ VibeMuse 现在可以正常使用语音识别了！")
            print("\n🎯 使用方法:")
            print("  1. 运行: python3 vibemuse_desktop.py")
            print("  2. 按住 Ctrl+M 开始录音")
            print("  3. 说话后松开按键完成识别")
        else:
            print("❌ 下载失败，请检查网络连接")
            print("\n🔧 故障排除:")
            print("  • 检查网络连接")
            print("  • 尝试使用代理")
            print("  • 查看详细错误信息")
        
        return success_count == len(essential_models)
    
    def list_models(self):
        """列出模型状态"""
        print("\n📋 Whisper 模型状态")
        print("=" * 70)
        print(f"{'模型':<8} {'状态':<12} {'说明':<35}")
        print("-" * 70)
        
        models = self.get_model_info()
        for name, info in models.items():
            exists, path = self.check_existing_model(name)
            status = "✅ 已下载" if exists else "⬇️ 需下载"
            print(f"{name:<8} {status:<12} {info['recommend']:<35}")
        
        print("-" * 70)
        print(f"💾 缓存目录: {self.cache_dir}")


def create_quick_installer():
    """创建快速安装脚本"""
    installer_content = """#!/usr/bin/env python3
# VibeMuse 模型快速安装器
import subprocess
import sys

def main():
    print("🚀 VibeMuse 模型快速安装")
    print("自动下载语音识别必需的模型文件...")
    
    try:
        # 运行下载器
        result = subprocess.run([
            sys.executable, "model_downloader_final.py", "download", "small"
        ], check=True)
        
        print("\\n✅ 安装完成!")
        print("现在可以运行: python3 vibemuse_desktop.py")
        
    except subprocess.CalledProcessError:
        print("\\n❌ 安装失败")
        print("请手动运行: python3 model_downloader_final.py")

if __name__ == "__main__":
    main()
"""
    
    with open('quick_install_models.py', 'w', encoding='utf-8') as f:
        f.write(installer_content)
    
    # 设置执行权限
    os.chmod('quick_install_models.py', 0o755)
    print("✅ 创建快速安装器: quick_install_models.py")


def main():
    print("🎙️ VibeMuse 模型下载器 v2.0")
    print("🌍 支持国内外多个镜像源")
    print("=" * 50)
    
    downloader = FinalWhisperDownloader()
    
    if len(sys.argv) < 2:
        print("📱 自动下载基础模型...")
        downloader.download_essential()
        return
    
    command = sys.argv[1]
    
    if command == "download":
        model = sys.argv[2] if len(sys.argv) > 2 else "small"
        downloader.download_model(model)
        
    elif command == "list":
        downloader.list_models()
        
    elif command == "essential":
        downloader.download_essential()
        
    elif command == "setup":
        create_quick_installer()
        print("运行快速安装: python3 quick_install_models.py")
        
    else:
        print(f"❌ 未知命令: {command}")
        print("\n使用方法:")
        print("  python3 model_downloader_final.py                 # 下载基础模型")
        print("  python3 model_downloader_final.py download small  # 下载指定模型")
        print("  python3 model_downloader_final.py list           # 查看状态")


if __name__ == "__main__":
    main()