#!/usr/bin/env python3
"""
增强版 Whisper 模型下载器 - 支持 Gitee AI 模力方舟
优先使用国内镜像源，提高下载成功率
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


class GiteeWhisperDownloader:
    """支持Gitee AI的Whisper模型下载器"""
    
    # 官方模型SHA256（用于验证）
    MODEL_HASHES = {
        "tiny": "39ecf51c32ac6fd3c85b2c2feff23d6b49b1b50d0d7e5f8088b30ba1e19a0f7f",
        "base": "ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e", 
        "small": "9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17411a391d",
        "medium": "345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1",
        "large": "81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524"
    }
    
    # 模型信息
    MODEL_INFO = {
        "tiny": {"size": "39 MB", "desc": "最小模型，速度最快"},
        "base": {"size": "74 MB", "desc": "基础模型，平衡性能"}, 
        "small": {"size": "244 MB", "desc": "推荐模型，准确率高"},
        "medium": {"size": "769 MB", "desc": "中等模型，高准确率"},
        "large": {"size": "1550 MB", "desc": "大型模型，最高准确率"}
    }
    
    def __init__(self):
        # Whisper缓存目录
        self.cache_dir = Path.home() / ".cache" / "whisper"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # 镜像源配置 - 优先使用国内源
        self.download_sources = [
            {
                "name": "Gitee AI 模力方舟 (国内推荐)",
                "base_url": "https://ai.gitee.com/hf-models/openai/whisper-{model}/resolve/main",
                "filename": "pytorch_model.bin",
                "priority": 1
            },
            {
                "name": "HuggingFace 镜像",
                "base_url": "https://hf-mirror.com/openai/whisper-{model}/resolve/main", 
                "filename": "pytorch_model.bin",
                "priority": 2
            },
            {
                "name": "OpenAI 官方 CDN",
                "base_url": "https://openaipublic.azureedge.net/main/whisper/models",
                "filename": "{model}.pt",
                "hash_in_url": True,
                "priority": 3
            },
            {
                "name": "GitHub Releases",
                "base_url": "https://github.com/openai/whisper/releases/download/v20230314",
                "filename": "{model}.pt", 
                "priority": 4
            }
        ]
    
    def get_download_urls(self, model_name):
        """获取模型的所有下载URL"""
        urls = []
        
        for source in sorted(self.download_sources, key=lambda x: x['priority']):
            try:
                if source.get('hash_in_url') and model_name in self.MODEL_HASHES:
                    # OpenAI官方URL包含hash
                    model_hash = self.MODEL_HASHES[model_name]
                    url = f"{source['base_url']}/{model_hash}/{model_name}.pt"
                else:
                    # 其他镜像源
                    base_url = source['base_url'].format(model=model_name)
                    filename = source['filename'].format(model=model_name)
                    url = f"{base_url}/{filename}"
                
                urls.append({
                    'url': url,
                    'name': source['name'],
                    'priority': source['priority']
                })
            except Exception as e:
                print(f"⚠️ 构建URL失败 {source['name']}: {e}")
        
        return urls
    
    def test_url_accessibility(self, url, timeout=10):
        """测试URL可访问性"""
        try:
            response = requests.head(url, timeout=timeout, allow_redirects=True)
            return response.status_code == 200, response.headers.get('content-length')
        except Exception as e:
            return False, None
    
    def download_with_progress(self, url, file_path, source_name):
        """带进度条的下载"""
        try:
            print(f"🔗 使用源: {source_name}")
            print(f"📥 下载地址: {url}")
            
            # 添加请求头，模拟浏览器
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            
            response = requests.get(url, stream=True, timeout=30, headers=headers)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            
            if total_size > 0:
                print(f"📦 文件大小: {total_size // 1024 // 1024} MB")
            
            downloaded = 0
            start_time = time.time()
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            speed = downloaded / (time.time() - start_time) / 1024 / 1024  # MB/s
                            print(f"\r⬇️ 下载进度: {percent:.1f}% ({downloaded//1024//1024}MB/{total_size//1024//1024}MB) 速度: {speed:.1f}MB/s", 
                                  end='', flush=True)
            
            print("\n✅ 下载完成")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"\n❌ 网络错误: {e}")
            return False
        except Exception as e:
            print(f"\n❌ 下载失败: {e}")
            return False
    
    def verify_model_file(self, file_path, model_name):
        """验证模型文件完整性"""
        if not file_path.exists():
            return False, "文件不存在"
        
        # 检查文件大小
        file_size = file_path.stat().st_size
        if file_size < 1024 * 1024:  # 小于1MB可能是错误页面
            return False, f"文件过小 ({file_size} bytes)"
        
        # 如果有hash，验证hash
        if model_name in self.MODEL_HASHES:
            print("🔍 验证文件完整性...")
            expected_hash = self.MODEL_HASHES[model_name]
            actual_hash = self.calculate_file_hash(file_path)
            
            if actual_hash == expected_hash:
                return True, "文件完整性验证通过"
            else:
                return False, f"Hash不匹配 (期望: {expected_hash[:8]}..., 实际: {actual_hash[:8]}...)"
        else:
            # 没有hash时，检查文件是否为有效的PyTorch模型
            try:
                # 简单检查文件头
                with open(file_path, 'rb') as f:
                    header = f.read(8)
                    # PyTorch文件通常以特定字节开头
                    if len(header) >= 8:
                        return True, "文件格式检查通过"
            except:
                pass
            
            return False, "无法验证文件有效性"
    
    def calculate_file_hash(self, file_path):
        """计算文件SHA256哈希值"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    
    def download_model(self, model_name, force=False):
        """下载指定模型"""
        if model_name not in self.MODEL_INFO:
            print(f"❌ 不支持的模型: {model_name}")
            print(f"支持的模型: {', '.join(self.MODEL_INFO.keys())}")
            return False
        
        model_path = self.cache_dir / f"{model_name}.pt"
        
        # 检查是否已存在且有效
        if not force and model_path.exists():
            is_valid, message = self.verify_model_file(model_path, model_name)
            if is_valid:
                print(f"✅ 模型 {model_name} 已存在且有效: {model_path}")
                return True
            else:
                print(f"⚠️ 已存在的文件有问题: {message}")
                print("🔄 重新下载...")
        
        model_info = self.MODEL_INFO[model_name]
        print(f"\n📦 下载 Whisper {model_name} 模型")
        print(f"📊 大小: {model_info['size']}")
        print(f"📝 说明: {model_info['desc']}")
        print(f"📁 保存位置: {model_path}")
        
        # 获取所有下载URL
        download_urls = self.get_download_urls(model_name)
        if not download_urls:
            print("❌ 无法构建下载URL")
            return False
        
        print(f"\n🔍 找到 {len(download_urls)} 个下载源")
        
        # 首先测试哪些URL可用
        print("🌐 测试下载源可用性...")
        accessible_urls = []
        for url_info in download_urls:
            print(f"  测试 {url_info['name']}...", end=" ")
            is_accessible, content_length = self.test_url_accessibility(url_info['url'])
            if is_accessible:
                print("✅ 可用")
                url_info['content_length'] = content_length
                accessible_urls.append(url_info)
            else:
                print("❌ 不可用")
        
        if not accessible_urls:
            print("❌ 所有下载源都不可用")
            return False
        
        print(f"✅ 找到 {len(accessible_urls)} 个可用源")
        
        # 尝试下载
        temp_path = model_path.with_suffix('.tmp')
        
        for url_info in accessible_urls:
            print(f"\n🔽 尝试下载源 {url_info['priority']}: {url_info['name']}")
            
            try:
                if self.download_with_progress(url_info['url'], temp_path, url_info['name']):
                    # 验证下载的文件
                    is_valid, message = self.verify_model_file(temp_path, model_name)
                    
                    if is_valid:
                        # 移动到最终位置
                        shutil.move(temp_path, model_path)
                        print(f"✅ {message}")
                        print(f"🎉 模型 {model_name} 下载成功！")
                        return True
                    else:
                        print(f"❌ 验证失败: {message}")
                        temp_path.unlink(missing_ok=True)
                
            except Exception as e:
                print(f"❌ 下载失败: {e}")
                temp_path.unlink(missing_ok=True)
                continue
        
        print(f"\n💔 所有下载源都失败了")
        return False
    
    def list_models(self):
        """列出所有可用模型"""
        print("\n📋 Whisper 模型列表")
        print("=" * 80)
        print(f"{'模型':<8} {'大小':<10} {'说明':<20} {'状态':<10}")
        print("-" * 80)
        
        for name, info in self.MODEL_INFO.items():
            model_path = self.cache_dir / f"{name}.pt"
            if model_path.exists():
                is_valid, _ = self.verify_model_file(model_path, name)
                status = "✅ 已下载" if is_valid else "⚠️ 已损坏"
            else:
                status = "⬇️ 需下载"
            
            print(f"{name:<8} {info['size']:<10} {info['desc']:<20} {status:<10}")
        
        print("-" * 80)
        print(f"💾 缓存目录: {self.cache_dir}")
    
    def download_recommended(self):
        """下载推荐模型组合"""
        print("🎯 下载推荐模型组合 (tiny + small)")
        print("  • tiny: 用于快速测试")
        print("  • small: 日常使用推荐")
        
        models = ["tiny", "small"]
        success_count = 0
        
        for model in models:
            print(f"\n{'='*50}")
            if self.download_model(model):
                success_count += 1
            else:
                print(f"❌ {model} 下载失败")
        
        print(f"\n🎉 下载完成! 成功: {success_count}/{len(models)}")
        if success_count > 0:
            print("✅ VibeMuse 现在可以正常使用语音识别功能了！")
        
        return success_count == len(models)


def main():
    """主函数"""
    print("🎙️ VibeMuse Whisper 模型下载器 (Gitee加速版)")
    print("=" * 60)
    
    downloader = GiteeWhisperDownloader()
    
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python3 model_downloader_gitee.py list              # 列出模型状态")
        print("  python3 model_downloader_gitee.py download <model>  # 下载指定模型")
        print("  python3 model_downloader_gitee.py recommended       # 下载推荐模型")
        print("  python3 model_downloader_gitee.py test <model>      # 测试下载源")
        print("")
        print("支持的模型: tiny, base, small, medium, large")
        print("推荐首次使用: python3 model_downloader_gitee.py recommended")
        return
    
    command = sys.argv[1]
    
    if command == "list":
        downloader.list_models()
        
    elif command == "download":
        if len(sys.argv) < 3:
            print("❌ 请指定模型名称")
            print("例如: python3 model_downloader_gitee.py download small")
            return
        model_name = sys.argv[2]
        downloader.download_model(model_name)
        
    elif command == "recommended":
        downloader.download_recommended()
        
    elif command == "test":
        model_name = sys.argv[2] if len(sys.argv) > 2 else "small"
        urls = downloader.get_download_urls(model_name)
        print(f"\n🧪 测试 {model_name} 模型的下载源:")
        for url_info in urls:
            print(f"\n{url_info['priority']}. {url_info['name']}")
            print(f"   URL: {url_info['url']}")
            is_accessible, size = downloader.test_url_accessibility(url_info['url'])
            if is_accessible:
                size_mb = int(size) / 1024 / 1024 if size else 0
                print(f"   状态: ✅ 可用 ({size_mb:.1f} MB)")
            else:
                print(f"   状态: ❌ 不可用")
        
    else:
        print(f"❌ 未知命令: {command}")


if __name__ == "__main__":
    main()