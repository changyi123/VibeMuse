#!/usr/bin/env python3

"""
VibeScribe 自动更新检查器
定期检查更新并提供自动更新功能
"""

import os
import sys
import json
import time
import threading
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
import hashlib

class VibeScribeUpdater:
    def __init__(self):
        self.config_dir = Path.home() / ".vibescribe"
        self.config_file = self.config_dir / "updater.json"
        self.current_version = "1.0.0"
        
        # 更新服务器配置（可以是GitHub、自建服务器等）
        self.update_config = {
            'check_interval': 86400,  # 24小时检查一次
            'auto_download': True,
            'auto_install': False,    # 需要用户确认
            'beta_updates': False
        }
        
        self.load_config()
    
    def load_config(self):
        """加载更新配置"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    saved_config = json.load(f)
                    self.update_config.update(saved_config)
        except Exception as e:
            print(f"加载配置失败: {e}")
    
    def save_config(self):
        """保存更新配置"""
        self.config_dir.mkdir(exist_ok=True)
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.update_config, f, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")
    
    def get_current_version(self):
        """获取当前安装的版本"""
        try:
            # 检查已安装的App版本
            from vibescribe_installer import VibeScribeInstaller
            installer = VibeScribeInstaller()
            location, version = installer.check_installation()
            if version:
                return version
        except:
            pass
        return self.current_version
    
    def check_for_updates(self):
        """检查是否有更新"""
        print("🔍 检查更新...")
        
        current = self.get_current_version()
        
        # 模拟版本检查（实际应该从服务器获取）
        # 这里可以连接到GitHub Releases API或自建更新服务器
        latest_version = self.get_latest_version()
        
        if self.compare_versions(latest_version, current) > 0:
            print(f"🆕 发现新版本: {latest_version} (当前: {current})")
            return {
                'has_update': True,
                'current_version': current,
                'latest_version': latest_version,
                'download_url': f"https://github.com/user/vibescribe/releases/download/v{latest_version}/VibeScribe.app.zip",
                'changelog': "修复热键功能，优化语音识别"
            }
        else:
            print(f"✅ 已是最新版本: {current}")
            return {'has_update': False, 'current_version': current}
    
    def get_latest_version(self):
        """获取最新版本号（模拟）"""
        # 实际实现中，这里应该从GitHub API或其他源获取
        # 示例：https://api.github.com/repos/user/vibescribe/releases/latest
        
        try:
            # 模拟网络请求
            import random
            versions = ["1.0.1", "1.1.0", "1.0.0"]
            return max(versions, key=lambda x: [int(i) for i in x.split('.')])
        except:
            return self.current_version
    
    def compare_versions(self, v1, v2):
        """比较版本号"""
        try:
            v1_parts = [int(x) for x in v1.split('.')]
            v2_parts = [int(x) for x in v2.split('.')]
            
            # 补齐版本号长度
            max_len = max(len(v1_parts), len(v2_parts))
            v1_parts.extend([0] * (max_len - len(v1_parts)))
            v2_parts.extend([0] * (max_len - len(v2_parts)))
            
            for i in range(max_len):
                if v1_parts[i] > v2_parts[i]:
                    return 1
                elif v1_parts[i] < v2_parts[i]:
                    return -1
            return 0
        except:
            return 0
    
    def download_update(self, download_url):
        """下载更新"""
        print(f"📥 正在下载更新...")
        
        try:
            import urllib.request
            import tempfile
            
            # 下载到临时目录
            with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as tmp_file:
                urllib.request.urlretrieve(download_url, tmp_file.name)
                print(f"✅ 下载完成: {tmp_file.name}")
                return tmp_file.name
                
        except Exception as e:
            print(f"❌ 下载失败: {e}")
            return None
    
    def install_update(self, update_file):
        """安装更新"""
        print("🔄 正在安装更新...")
        
        try:
            # 解压更新包
            import zipfile
            import tempfile
            
            with tempfile.TemporaryDirectory() as tmp_dir:
                with zipfile.ZipFile(update_file, 'r') as zip_ref:
                    zip_ref.extractall(tmp_dir)
                
                # 查找App文件
                app_files = list(Path(tmp_dir).glob("**/*.app"))
                if not app_files:
                    raise Exception("更新包中未找到App文件")
                
                new_app = app_files[0]
                
                # 使用安装器安装
                from vibescribe_installer import VibeScribeInstaller
                installer = VibeScribeInstaller()
                installer.source_app = new_app
                installer.install_app()
                
                print("✅ 更新安装完成")
                return True
                
        except Exception as e:
            print(f"❌ 安装更新失败: {e}")
            return False
    
    def start_auto_update_check(self):
        """启动自动更新检查（后台线程）"""
        def check_loop():
            while True:
                try:
                    update_info = self.check_for_updates()
                    
                    if update_info['has_update']:
                        self.handle_update_available(update_info)
                    
                    # 等待下次检查
                    time.sleep(self.update_config['check_interval'])
                    
                except Exception as e:
                    print(f"自动更新检查失败: {e}")
                    time.sleep(3600)  # 出错后1小时重试
        
        # 启动后台线程
        update_thread = threading.Thread(target=check_loop, daemon=True)
        update_thread.start()
        print("🔄 自动更新检查已启动")
    
    def handle_update_available(self, update_info):
        """处理发现更新的情况"""
        print(f"\n🆕 发现新版本: {update_info['latest_version']}")
        print(f"更新内容: {update_info.get('changelog', '无')}")
        
        if self.update_config['auto_download']:
            download_file = self.download_update(update_info['download_url'])
            
            if download_file and self.update_config['auto_install']:
                self.install_update(download_file)
            elif download_file:
                print(f"📦 更新已下载到: {download_file}")
                print("运行以下命令安装更新:")
                print(f"python3 auto_updater.py install {download_file}")
        else:
            print("🔔 有新版本可用，请手动下载安装")
    
    def show_update_settings(self):
        """显示更新设置"""
        print("⚙️ 自动更新设置")
        print("=" * 25)
        print(f"检查间隔: {self.update_config['check_interval']/3600:.1f} 小时")
        print(f"自动下载: {'开启' if self.update_config['auto_download'] else '关闭'}")
        print(f"自动安装: {'开启' if self.update_config['auto_install'] else '关闭'}")
        print(f"Beta更新: {'开启' if self.update_config['beta_updates'] else '关闭'}")
    
    def configure_updates(self, **kwargs):
        """配置更新设置"""
        self.update_config.update(kwargs)
        self.save_config()
        print("✅ 更新设置已保存")

def main():
    """主函数"""
    updater = VibeScribeUpdater()
    
    if len(sys.argv) < 2:
        print("🔄 VibeScribe 自动更新器")
        print("=" * 30)
        print("使用方法:")
        print("  python3 auto_updater.py check          # 检查更新")
        print("  python3 auto_updater.py install <file> # 安装更新文件")
        print("  python3 auto_updater.py start          # 启动后台更新检查")
        print("  python3 auto_updater.py settings       # 显示更新设置")
        print("  python3 auto_updater.py config         # 配置更新选项")
        return
    
    command = sys.argv[1].lower()
    
    try:
        if command == "check":
            update_info = updater.check_for_updates()
            if update_info['has_update']:
                print(f"\n💡 运行以下命令下载更新:")
                print(f"python3 auto_updater.py download")
        
        elif command == "install" and len(sys.argv) > 2:
            update_file = sys.argv[2]
            if Path(update_file).exists():
                updater.install_update(update_file)
            else:
                print(f"❌ 文件不存在: {update_file}")
        
        elif command == "start":
            print("🚀 启动后台自动更新检查...")
            updater.start_auto_update_check()
            # 保持运行
            try:
                while True:
                    time.sleep(60)
            except KeyboardInterrupt:
                print("\n👋 自动更新检查已停止")
        
        elif command == "settings":
            updater.show_update_settings()
        
        elif command == "config":
            print("⚙️ 配置自动更新")
            print("1. 自动下载: y/n")
            print("2. 自动安装: y/n")
            # 这里可以添加交互式配置
            
        else:
            print(f"❌ 未知命令: {command}")
    
    except Exception as e:
        print(f"❌ 操作失败: {e}")

if __name__ == "__main__":
    main()