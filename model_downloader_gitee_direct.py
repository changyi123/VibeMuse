#!/usr/bin/env python3
"""
VibeMuse Gitee 直连下载器
只使用提供的 Gitee LFS 链接，简单可靠
"""

import os
import sys
import requests
from pathlib import Path
import shutil
import time


class GiteeDirectDownloader:
    """Gitee 直连下载器 - 只使用指定的两个模型"""
    
    def __init__(self):
        self.cache_dir = Path.home() / ".cache" / "whisper"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # 只使用提供的两个 Gitee 直连链接
        self.models = {
            "small": {
                "url": "https://lfs.gitee.com/api/lfs/storage/projects/31645672/ea40d8f6c99cada3695b9ddec20d5ee228a58292650b79c94d8600f567bf9b37?Expires=1764749151&Signature=YEn5Qkz8JVOyycCAanPmz%2BPYJu0a09p8Sy9iNe0Re1M%3D&FileName=pytorch_model.bin",
                "desc": "推荐模型，日常使用",
                "size": "约900MB"
            },
            "base": {
                "url": "https://lfs.gitee.com/api/lfs/storage/projects/31692209/c37f294c9563a49217d108687fbd3cda5bdf0441a451512d87bf66343ab31a87?Expires=1764749398&Signature=BHCH3SK1TulK5o1YGBdzRE4ryyveCxvw4gPulj0HvZY%3D&FileName=pytorch_model.bin",
                "desc": "基础模型，轻量使用", 
                "size": "约277MB"
            }
        }
    
    def check_model_exists(self, model_name):
        """检查模型是否已存在（支持.pt和.bin格式）"""
        model_path_pt = self.cache_dir / f"{model_name}.pt"
        model_path_bin = self.cache_dir / f"{model_name}.bin"
        
        # 优先检查.pt格式
        if model_path_pt.exists():
            size_mb = model_path_pt.stat().st_size / 1024 / 1024
            if size_mb > 100:  # 大于100MB认为有效
                return True, model_path_pt, f"{size_mb:.0f}MB"
        
        # 检查.bin格式
        if model_path_bin.exists():
            size_mb = model_path_bin.stat().st_size / 1024 / 1024
            if size_mb > 100:  # 大于100MB认为有效
                return True, model_path_bin, f"{size_mb:.0f}MB (.bin)"
                
        return False, model_path_pt, "0MB"
    
    def download_with_progress(self, url, file_path, model_name):
        """带进度条的下载"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        
        try:
            print(f"🔗 开始下载: {model_name}")
            print(f"⬇️ 0.0% | 0MB/0MB | 0.0MB/s | 剩余计算中", flush=True)
            response = requests.get(url, stream=True, headers=headers, timeout=60)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            if total_size > 0:
                print(f"📦 文件大小: {total_size / 1024 / 1024:.0f} MB")
            
            downloaded = 0
            start_time = time.time()
            last_update = start_time
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=65536):  # 64KB
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        current_time = time.time()
                        if current_time - last_update >= 1.0:  # 每秒更新
                            if total_size > 0:
                                percent = (downloaded / total_size) * 100
                                speed = downloaded / (current_time - start_time) / 1024 / 1024
                                
                                # 剩余时间
                                if speed > 0:
                                    remaining_sec = (total_size - downloaded) / (speed * 1024 * 1024)
                                    if remaining_sec > 60:
                                        eta = f"{remaining_sec/60:.1f}分钟"
                                    else:
                                        eta = f"{remaining_sec:.0f}秒"
                                else:
                                    eta = "计算中"
                                
                                # 为了GUI能实时读取，每次进度更新都输出新行
                                print(f"⬇️ {percent:5.1f}% | {downloaded/1024/1024:6.0f}MB/{total_size/1024/1024:.0f}MB | {speed:5.1f}MB/s | 剩余{eta}", 
                                      flush=True)
                            last_update = current_time
            
            print("\n✅ 下载完成!")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"\n❌ 网络错误: {e}")
            return False
        except Exception as e:
            print(f"\n❌ 下载失败: {e}")
            return False
    
    def download_model(self, model_name, custom_url=None):
        """下载指定模型"""
        if custom_url:
            # 使用自定义URL下载
            return self.download_from_custom_url(model_name, custom_url)
        
        if model_name not in self.models:
            print(f"❌ 只支持这些模型: {', '.join(self.models.keys())}")
            return False
        
        # 检查是否已存在
        exists, model_path, current_size = self.check_model_exists(model_name)
        if exists:
            print(f"✅ 模型 {model_name} 已存在 ({current_size})")
            print(f"📁 位置: {model_path}")
            return True
        
        model_info = self.models[model_name]
        print(f"\n🎯 下载 Whisper {model_name} 模型")
        print(f"📝 {model_info['desc']}")
        print(f"📊 {model_info['size']}")
        print(f"📁 保存到: {model_path}")
        
        # 下载到临时文件
        temp_path = model_path.with_suffix('.downloading')
        
        success = self.download_with_progress(model_info['url'], temp_path, model_name)
        
        if success and temp_path.exists():
            file_size = temp_path.stat().st_size
            if file_size > 50 * 1024 * 1024:  # 大于50MB
                shutil.move(temp_path, model_path)
                print(f"🎉 模型 {model_name} 下载成功!")
                print(f"💾 文件大小: {file_size / 1024 / 1024:.0f} MB")
                return True
            else:
                print(f"❌ 文件过小 ({file_size/1024/1024:.1f}MB)，可能下载不完整")
                temp_path.unlink(missing_ok=True)
        
        return False
    
    def download_from_custom_url(self, model_name, custom_url):
        """从自定义URL下载模型"""
        # 检查是否已存在
        exists, model_path, current_size = self.check_model_exists(model_name)
        if exists:
            print(f"✅ 模型 {model_name} 已存在 ({current_size})")
            print(f"📁 位置: {model_path}")
            return True
        
        print(f"\n🎯 使用自定义链接下载 {model_name} 模型")
        print(f"🔗 下载链接: {custom_url}")
        
        # 先下载到临时文件
        temp_path = self.cache_dir / f"{model_name}.downloading"
        
        success = self.download_with_progress(custom_url, temp_path, model_name)
        
        if success and temp_path.exists():
            file_size = temp_path.stat().st_size
            if file_size > 10 * 1024 * 1024:  # 大于10MB
                # 检查下载的文件格式，根据实际内容判断
                final_path = self._detect_and_rename_file(temp_path, model_name)
                
                print(f"🎉 模型 {model_name} 下载成功!")
                print(f"💾 文件大小: {file_size / 1024 / 1024:.0f} MB")
                print(f"📝 格式: {final_path.suffix}")
                print(f"📁 保存到: {final_path}")
                return True
            else:
                print(f"❌ 文件过小 ({file_size/1024/1024:.1f}MB)，可能下载不完整")
                temp_path.unlink(missing_ok=True)
        
        return False
    
    def _detect_and_rename_file(self, temp_path, model_name):
        """检测文件格式并重命名"""
        import torch
        
        try:
            # 尝试加载文件检测格式
            content = torch.load(temp_path, map_location="cpu")
            
            # 检查是否是完整的whisper模型（包含dims）
            if isinstance(content, dict) and "dims" in content and "model_state_dict" in content:
                # 这是.pt格式（完整模型）
                final_path = self.cache_dir / f"{model_name}.pt"
                print(f"🔍 检测到.pt格式（完整模型）")
            else:
                # 这是.bin格式（仅权重）
                final_path = self.cache_dir / f"{model_name}.bin"
                print(f"🔍 检测到.bin格式（权重文件）")
                
        except Exception as e:
            # 无法检测，默认为.pt格式
            print(f"⚠️ 无法检测文件格式，默认为.pt: {e}")
            final_path = self.cache_dir / f"{model_name}.pt"
        
        # 移动文件到最终位置
        shutil.move(temp_path, final_path)
        return final_path
    
    def download_recommended(self):
        """下载推荐模型"""
        print("🚀 VibeMuse 推荐模型下载")
        print("=" * 40)
        print("下载 small 模型（推荐日常使用）")
        
        success = self.download_model("small")
        
        if success:
            print("\n🎊 下载完成!")
            print("✅ VibeMuse 可以正常使用了")
            print("\n🎯 启动方法:")
            print("  python3 vibemuse_desktop.py")
            print("  按住 Ctrl+M 录音测试")
        else:
            print("\n💔 下载失败")
            print("🔧 请检查网络连接后重试")
        
        return success
    
    def download_both(self):
        """下载两个模型"""
        print("🚀 下载全部可用模型")
        print("=" * 40)
        
        success_count = 0
        for model_name in ["base", "small"]:
            print(f"\n📦 下载 {model_name} 模型...")
            if self.download_model(model_name):
                success_count += 1
        
        print(f"\n🎊 完成! 成功: {success_count}/2")
        if success_count > 0:
            print("✅ VibeMuse 可以正常使用了")
        
        return success_count > 0
    
    def list_models(self):
        """列出模型状态"""
        print("\n📋 可用模型状态")
        print("=" * 60)
        print(f"{'模型':<8} {'状态':<15} {'本地大小':<12} {'说明':<20}")
        print("-" * 60)
        
        for name, info in self.models.items():
            exists, path, size = self.check_model_exists(name)
            status = "✅ 已下载" if exists else "⬇️ 需下载"
            desc = info['desc']
            
            print(f"{name:<8} {status:<15} {size:<12} {desc:<20}")
        
        print("-" * 60)
        print(f"💾 缓存目录: {self.cache_dir}")


def main():
    print("🎙️ VibeMuse Gitee 模型下载器")
    print("🇨🇳 使用 Gitee 国内源，下载更稳定")
    print("=" * 50)
    
    downloader = GiteeDirectDownloader()
    
    if len(sys.argv) == 1:
        # 默认下载推荐模型
        downloader.download_recommended()
        return
    
    command = sys.argv[1]
    
    if command == "download":
        if len(sys.argv) >= 3:
            model = sys.argv[2]
            downloader.download_model(model)
        else:
            downloader.download_recommended()
            
    elif command == "list":
        downloader.list_models()
        
    elif command == "both":
        downloader.download_both()
        
    elif command == "small":
        downloader.download_model("small")
        
    elif command == "base":
        downloader.download_model("base")
        
    elif command == "custom":
        if len(sys.argv) >= 4:
            model_name = sys.argv[2]
            custom_url = sys.argv[3]
            downloader.download_model(model_name, custom_url)
        else:
            print("❌ 自定义下载需要模型名和URL")
            print("使用方法: python3 model_downloader_gitee_direct.py custom <模型名> <下载链接>")
            
    elif command == "interactive":
        # 交互式输入自定义链接
        print("🔗 交互式自定义下载")
        print("=" * 40)
        model_name = input("请输入模型名 (small/base): ").strip()
        if model_name not in ['small', 'base']:
            print("❌ 模型名只能是 small 或 base")
            return
        
        custom_url = input("请输入下载链接: ").strip()
        if not custom_url:
            print("❌ 下载链接不能为空")
            return
            
        downloader.download_model(model_name, custom_url)
        
    else:
        print(f"❌ 未知命令: {command}")
        print("\n使用方法:")
        print("  python3 model_downloader_gitee_direct.py                    # 下载推荐模型(small)")
        print("  python3 model_downloader_gitee_direct.py small              # 下载small模型")  
        print("  python3 model_downloader_gitee_direct.py base               # 下载base模型")
        print("  python3 model_downloader_gitee_direct.py both               # 下载两个模型")
        print("  python3 model_downloader_gitee_direct.py list               # 查看状态")
        print("  python3 model_downloader_gitee_direct.py interactive        # 交互式自定义下载")
        print("  python3 model_downloader_gitee_direct.py custom <模型名> <链接>  # 直接自定义下载")


if __name__ == "__main__":
    main()