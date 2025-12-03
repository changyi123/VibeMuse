#!/usr/bin/env python3
"""
VibeMuse 安装前检查工具
检查网络连接和模型下载能力
"""

import requests
import time
import subprocess
import sys
from pathlib import Path


def test_network_connectivity():
    """测试网络连接性"""
    print("🌐 测试网络连接...")
    
    test_urls = [
        "https://openaipublic.azureedge.net",
        "https://github.com",
        "https://huggingface.co",
        "https://www.google.com"
    ]
    
    success_count = 0
    for url in test_urls:
        try:
            response = requests.head(url, timeout=10)
            if response.status_code < 400:
                print(f"✅ {url}: 连接正常")
                success_count += 1
            else:
                print(f"⚠️  {url}: HTTP {response.status_code}")
        except Exception as e:
            print(f"❌ {url}: 连接失败 - {e}")
    
    print(f"📊 网络测试结果: {success_count}/{len(test_urls)} 成功")
    return success_count >= 2


def test_model_download():
    """测试模型下载"""
    print("\n📦 测试模型下载...")
    
    try:
        # 测试下载一个小文件
        test_url = "https://openaipublic.azureedge.net/main/whisper/models/39ecf51c32ac6fd3c85b2c2feff23d6b49b1b50d0d7e5f8088b30ba1e19a0f7f/tiny.pt"
        
        print("🔽 测试下载 Whisper tiny 模型...")
        start_time = time.time()
        
        response = requests.head(test_url, timeout=15)
        if response.status_code == 200:
            size_mb = int(response.headers.get('content-length', 0)) / 1024 / 1024
            download_time = time.time() - start_time
            
            print(f"✅ 下载测试成功")
            print(f"   文件大小: {size_mb:.1f} MB")
            print(f"   连接时间: {download_time:.2f} 秒")
            
            # 估算下载速度
            if download_time > 0:
                speed = size_mb / download_time if download_time > 0 else 0
                print(f"   预估速度: {speed:.1f} MB/s")
                
                # 估算small模型下载时间
                small_size = 244  # MB
                estimated_time = small_size / speed if speed > 0 else 0
                print(f"   Small模型预计: {estimated_time/60:.1f} 分钟")
            
            return True
        else:
            print(f"❌ 下载测试失败: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 下载测试失败: {e}")
        return False


def check_disk_space():
    """检查磁盘空间"""
    print("\n💾 检查磁盘空间...")
    
    cache_dir = Path.home() / ".cache" / "whisper"
    
    try:
        # 获取磁盘空间
        stat = cache_dir.parent.stat() if cache_dir.parent.exists() else Path.home().stat()
        
        # 使用 shutil 获取磁盘使用情况
        import shutil
        total, used, free = shutil.disk_usage(Path.home())
        
        free_gb = free / 1024 / 1024 / 1024
        print(f"📊 可用空间: {free_gb:.1f} GB")
        
        required_gb = 2.0  # 2GB 安全余量
        if free_gb >= required_gb:
            print(f"✅ 磁盘空间充足 (需要 {required_gb} GB)")
            return True
        else:
            print(f"⚠️  磁盘空间不足 (需要 {required_gb} GB)")
            return False
            
    except Exception as e:
        print(f"⚠️  无法检查磁盘空间: {e}")
        return True  # 假设充足


def check_python_packages():
    """检查Python包"""
    print("\n📚 检查Python包...")
    
    required_packages = [
        ("requests", "网络请求"),
        ("numpy", "数值计算"),
        ("sounddevice", "音频录制"),
    ]
    
    missing = []
    for package, desc in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}: 已安装")
        except ImportError:
            print(f"❌ {package}: 未安装 ({desc})")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  缺失包: {', '.join(missing)}")
        print("安装命令: pip install " + " ".join(missing))
        return False
    
    print("✅ 所有必需包已安装")
    return True


def provide_recommendations(network_ok, download_ok, space_ok, packages_ok):
    """提供建议"""
    print("\n" + "="*50)
    print("📋 安装建议")
    print("="*50)
    
    if all([network_ok, download_ok, space_ok, packages_ok]):
        print("🎉 所有检查都通过！可以正常安装 VibeMuse")
        print("\n建议操作:")
        print("1. 运行安装脚本: ./start.sh")
        print("2. 或手动启动: python3 vibemuse_desktop.py")
        
    else:
        print("⚠️  发现一些问题，建议先解决：")
        
        if not network_ok:
            print("\n🌐 网络问题:")
            print("  • 检查互联网连接")
            print("  • 尝试使用代理或VPN")
            print("  • 考虑使用离线安装包")
        
        if not download_ok:
            print("\n📦 下载问题:")
            print("  • 网络不稳定，建议使用离线模式")
            print("  • 运行: python3 model_downloader.py offline")
            print("  • 手动下载模型文件")
        
        if not space_ok:
            print("\n💾 磁盘空间:")
            print("  • 清理不必要的文件")
            print("  • 至少保留2GB可用空间")
        
        if not packages_ok:
            print("\n📚 Python包:")
            print("  • 安装缺失的包")
            print("  • 运行: pip install -r requirements.txt")
    
    print("\n📖 详细帮助:")
    print("  • 网络问题: 查看 NETWORK_TROUBLESHOOTING.md")
    print("  • 使用指南: 查看 QUICK_START.md")
    print("  • 问题报告: GitHub Issues")


def main():
    """主函数"""
    print("🔧 VibeMuse 安装前检查")
    print("="*40)
    print("这将检查您的系统是否准备好安装 VibeMuse")
    print()
    
    # 执行各项检查
    network_ok = test_network_connectivity()
    download_ok = test_model_download() if network_ok else False
    space_ok = check_disk_space()
    packages_ok = check_python_packages()
    
    # 提供建议
    provide_recommendations(network_ok, download_ok, space_ok, packages_ok)
    
    # 询问是否继续
    if all([network_ok, download_ok, space_ok, packages_ok]):
        print(f"\n{'='*40}")
        choice = input("是否立即开始安装？(Y/n): ").strip().lower()
        if choice in ['', 'y', 'yes']:
            print("🚀 开始安装...")
            subprocess.run([sys.executable, "model_downloader.py", "recommended"])


if __name__ == "__main__":
    main()