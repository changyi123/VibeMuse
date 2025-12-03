#!/usr/bin/env python3
"""
VibeMuse 国内优化版模型下载器
专门优化中国大陆网络环境的Whisper模型下载
"""

import os
import sys
import requests
import hashlib
from pathlib import Path
import tempfile
import shutil
import time


class ChinaWhisperDownloader:
    """针对中国大陆网络优化的Whisper模型下载器"""
    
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
        self.cache_dir = Path.home() / ".cache" / "whisper"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # 国内优化的下载源 - 按优先级排序
        self.china_sources = [
            {
                "name": "🇨🇳 HuggingFace 镜像 (推荐)",
                "url_template": "https://hf-mirror.com/openai/whisper-{model}/resolve/main/pytorch_model.bin",
                "priority": 1,
                "timeout": 30
            },
            {
                "name": "🇨🇳 阿里云镜像",
                "url_template": "https://modelscope.oss-cn-beijing.aliyuncs.com/openai/whisper-{model}/pytorch_model.bin",
                "priority": 2,
                "timeout": 30
            },
            {
                "name": "🇨🇳 腾讯云镜像",
                "url_template": "https://cos.ap-beijing.myqcloud.com/whisper-models/openai/whisper-{model}/pytorch_model.bin",
                "priority": 3,
                "timeout": 25
            },
            {
                "name": "🇺🇸 OpenAI 官方 CDN",
                "url_template": "https://openaipublic.azureedge.net/main/whisper/models/{hash}/{model}.pt",
                "use_hash": True,
                "priority": 4,
                "timeout": 20
            },
            {
                "name": "🇺🇸 GitHub Releases", 
                "url_template": "https://github.com/openai/whisper/releases/download/v20230314/{model}.pt",
                "priority": 5,
                "timeout": 15
            }
        ]
    
    def get_model_urls(self, model_name):
        """获取模型的所有下载URL"""
        urls = []
        model_hash = self.MODEL_HASHES.get(model_name)
        
        for source in self.china_sources:
            try:
                if source.get('use_hash') and model_hash:
                    url = source['url_template'].format(hash=model_hash, model=model_name)
                else:
                    url = source['url_template'].format(model=model_name)
                
                urls.append({
                    'url': url,
                    'name': source['name'],
                    'priority': source['priority'],
                    'timeout': source['timeout']
                })
            except Exception as e:
                print(f"⚠️ 构建URL失败 {source['name']}: {e}")
        
        return sorted(urls, key=lambda x: x['priority'])
    
    def test_download_speed(self, url, timeout=10):
        """测试下载速度"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                'Range': 'bytes=0-1048575'  # 下载前1MB测试速度
            }
            
            start_time = time.time()
            response = requests.get(url, headers=headers, timeout=timeout, stream=True)
            
            if response.status_code in [200, 206]:  # 200或206(partial content)都可以
                downloaded = 0
                for chunk in response.iter_content(chunk_size=8192):
                    downloaded += len(chunk)
                    if downloaded >= 1024 * 1024:  # 下载1MB后停止
                        break
                
                elapsed = time.time() - start_time
                speed = downloaded / elapsed / 1024 / 1024 if elapsed > 0 else 0  # MB/s
                
                return True, speed, response.headers.get('content-length')
            
        except Exception:
            pass
        
        return False, 0, None
    
    def smart_source_selection(self, model_name):
        """智能选择最佳下载源"""
        print("🧠 智能检测最佳下载源...")
        
        urls = self.get_model_urls(model_name)
        if not urls:
            return []
        
        tested_sources = []
        
        for url_info in urls[:3]:  # 只测试前3个源，节省时间
            print(f"  测试 {url_info['name']}...", end=" ")
            
            is_available, speed, content_length = self.test_download_speed(
                url_info['url'], url_info['timeout']
            )
            
            if is_available:
                print(f"✅ 速度: {speed:.1f} MB/s")
                url_info['speed'] = speed
                url_info['content_length'] = content_length
                tested_sources.append(url_info)
            else:
                print("❌ 不可用")
        
        if tested_sources:
            # 按速度排序，速度快的优先
            tested_sources.sort(key=lambda x: x['speed'], reverse=True)
            print(f"🏆 最佳源: {tested_sources[0]['name']} ({tested_sources[0]['speed']:.1f} MB/s)")
        
        # 添加未测试的源作为备份
        backup_sources = [url for url in urls if url not in tested_sources]
        
        return tested_sources + backup_sources
    
    def download_with_smart_retry(self, url, file_path, source_name, timeout=30):
        """智能重试下载"""
        max_retries = 3
        base_delay = 2
        
        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    delay = base_delay * (2 ** (attempt - 1))
                    print(f"⏳ 等待 {delay} 秒后重试...")
                    time.sleep(delay)
                
                print(f"🔗 [{attempt + 1}/{max_retries}] {source_name}")
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                
                response = requests.get(url, stream=True, timeout=timeout, headers=headers)
                response.raise_for_status()
                
                total_size = int(response.headers.get('content-length', 0))
                
                if total_size > 0:
                    print(f"📦 文件大小: {total_size // 1024 // 1024} MB")
                
                downloaded = 0
                start_time = time.time()
                last_update = start_time
                
                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=32768):  # 32KB chunks
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            
                            current_time = time.time()
                            if current_time - last_update > 1.0:  # 每秒更新一次
                                if total_size > 0:
                                    percent = (downloaded / total_size) * 100
                                    elapsed = current_time - start_time
                                    speed = downloaded / elapsed / 1024 / 1024 if elapsed > 0 else 0
                                    eta = (total_size - downloaded) / (downloaded / elapsed) if elapsed > 0 and downloaded > 0 else 0
                                    
                                    print(f"\r⬇️ {percent:.1f}% ({downloaded//1024//1024}MB/{total_size//1024//1024}MB) "
                                          f"速度: {speed:.1f}MB/s ETA: {eta/60:.1f}min", end='', flush=True)
                                
                                last_update = current_time
                
                print("\n✅ 下载完成")
                return True
                
            except requests.exceptions.Timeout:
                print(f"\n⏰ 下载超时 (尝试 {attempt + 1}/{max_retries})")
            except requests.exceptions.RequestException as e:
                print(f"\n🌐 网络错误: {e}")
            except Exception as e:
                print(f"\n❌ 下载失败: {e}")
            
            if attempt < max_retries - 1:
                print("🔄 准备重试...")
        
        return False
    
    def verify_model_integrity(self, file_path, model_name):
        """验证模型完整性"""
        if not file_path.exists():
            return False, "文件不存在"
        
        file_size = file_path.stat().st_size
        
        # 基本大小检查
        expected_sizes = {
            "tiny": (35 * 1024 * 1024, 45 * 1024 * 1024),    # 35-45MB
            "base": (70 * 1024 * 1024, 80 * 1024 * 1024),    # 70-80MB 
            "small": (240 * 1024 * 1024, 250 * 1024 * 1024), # 240-250MB
            "medium": (760 * 1024 * 1024, 780 * 1024 * 1024), # 760-780MB
            "large": (1540 * 1024 * 1024, 1560 * 1024 * 1024) # 1540-1560MB
        }
        
        if model_name in expected_sizes:
            min_size, max_size = expected_sizes[model_name]
            if not (min_size <= file_size <= max_size):
                return False, f"文件大小异常: {file_size//1024//1024}MB (期望: {min_size//1024//1024}-{max_size//1024//1024}MB)"
        
        # SHA256验证（如果有）
        if model_name in self.MODEL_HASHES:
            print("🔍 验证文件完整性...")
            expected_hash = self.MODEL_HASHES[model_name]
            actual_hash = self.calculate_file_hash(file_path)
            
            if actual_hash == expected_hash:
                return True, "文件完整性验证通过"
            else:
                return False, f"Hash验证失败"
        
        return True, "基本验证通过"
    
    def calculate_file_hash(self, file_path):
        """计算文件SHA256"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):  # 64KB chunks
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    
    def download_model(self, model_name, force=False):
        """下载指定模型"""
        if model_name not in self.MODEL_INFO:
            print(f"❌ 不支持的模型: {model_name}")
            return False
        
        model_path = self.cache_dir / f"{model_name}.pt"
        
        # 检查现有文件
        if not force and model_path.exists():
            is_valid, message = self.verify_model_integrity(model_path, model_name)
            if is_valid:
                print(f"✅ 模型 {model_name} 已存在: {model_path}")
                return True
            else:
                print(f"⚠️ 现有文件有问题: {message}")
        
        info = self.MODEL_INFO[model_name]
        print(f"\n🎯 下载 Whisper {model_name} 模型")
        print(f"📊 {info['size']} - {info['desc']}")
        
        # 智能选择下载源
        download_sources = self.smart_source_selection(model_name)
        
        if not download_sources:
            print("❌ 没有可用的下载源")
            return False
        
        temp_path = model_path.with_suffix('.downloading')
        
        # 依次尝试下载源
        for i, source in enumerate(download_sources):
            print(f"\n🔽 尝试源 {i+1}: {source['name']}")
            
            if self.download_with_smart_retry(source['url'], temp_path, source['name'], source.get('timeout', 30)):
                # 验证文件
                is_valid, message = self.verify_model_integrity(temp_path, model_name)
                
                if is_valid:
                    shutil.move(temp_path, model_path)
                    print(f"🎉 模型 {model_name} 下载成功！")
                    print(f"📁 位置: {model_path}")
                    return True
                else:
                    print(f"❌ 验证失败: {message}")
                    temp_path.unlink(missing_ok=True)
            else:
                temp_path.unlink(missing_ok=True)
        
        print("💔 所有下载源都失败了")
        return False
    
    def download_recommended(self):
        """下载推荐模型"""
        print("🎯 下载推荐模型组合")
        print("  📱 tiny: 快速测试 (39MB)")
        print("  💪 small: 日常使用 (244MB)")
        print("  📊 总计约 283MB")
        
        models = ["tiny", "small"]
        success_count = 0
        
        for model in models:
            print(f"\n{'='*60}")
            if self.download_model(model):
                success_count += 1
        
        print(f"\n🎊 完成! 成功下载: {success_count}/{len(models)}")
        return success_count == len(models)


def main():
    print("🇨🇳 VibeMuse 中国大陆专用模型下载器")
    print("=" * 50)
    
    downloader = ChinaWhisperDownloader()
    
    if len(sys.argv) < 2:
        downloader.download_recommended()
        return
    
    command = sys.argv[1]
    
    if command == "download":
        model = sys.argv[2] if len(sys.argv) > 2 else "small"
        downloader.download_model(model)
    elif command == "recommended":
        downloader.download_recommended()
    else:
        print(f"未知命令: {command}")


if __name__ == "__main__":
    main()