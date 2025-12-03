#!/usr/bin/env python3

"""
VibeMuse 安全启动器
专为 macOS 设计，处理权限、依赖和环境问题
"""

import subprocess
import sys
import os
import time
import signal
from pathlib import Path

class VibeMuseLauncher:
    def __init__(self):
        self.script_dir = Path(__file__).parent.absolute()
        self.app_process = None
        self.setup_signal_handlers()
    
    def setup_signal_handlers(self):
        """设置信号处理器，确保安全退出"""
        def signal_handler(signum, frame):
            print(f"\n🛑 收到信号 {signum}，正在安全退出...")
            self.cleanup()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def cleanup(self):
        """清理资源"""
        if self.app_process and self.app_process.poll() is None:
            print("🔄 正在停止 VibeMuse...")
            try:
                self.app_process.terminate()
                self.app_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                print("⚠️ 强制停止应用...")
                self.app_process.kill()
            except Exception as e:
                print(f"⚠️ 停止应用时发生错误: {e}")
    
    def check_environment(self):
        """检查运行环境"""
        print("🔍 检查运行环境...")
        
        # 检查 Python 版本
        if sys.version_info < (3, 7):
            print("❌ 需要 Python 3.7 或更高版本")
            return False
        
        print(f"✅ Python {sys.version.split()[0]}")
        
        # 检查 macOS 版本
        try:
            result = subprocess.run(['sw_vers', '-productVersion'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                macos_version = result.stdout.strip()
                print(f"✅ macOS {macos_version}")
                
                # 检查是否为支持的版本（macOS 10.14+）
                version_parts = macos_version.split('.')
                major = int(version_parts[0])
                minor = int(version_parts[1]) if len(version_parts) > 1 else 0
                
                if major == 10 and minor < 14:
                    print("⚠️ 建议使用 macOS 10.14 或更高版本")
                
        except Exception as e:
            print(f"⚠️ 无法检查 macOS 版本: {e}")
        
        return True
    
    def check_dependencies(self):
        """检查和安装依赖"""
        print("📦 检查依赖包...")
        
        required_packages = [
            'sounddevice',
            'whisper',
            'tkinter',
            'pynput',
            'numpy'
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                if package == 'tkinter':
                    import tkinter
                else:
                    __import__(package)
                print(f"✅ {package}")
            except ImportError:
                missing_packages.append(package)
                print(f"❌ {package}")
        
        if missing_packages:
            print(f"⚠️ 发现 {len(missing_packages)} 个缺失的依赖包")
            print("🔧 正在尝试安装...")
            
            for package in missing_packages:
                if package == 'tkinter':
                    print("❌ tkinter 是 Python 标准库，请重新安装 Python")
                    return False
                
                try:
                    subprocess.run([
                        sys.executable, '-m', 'pip', 'install', package
                    ], check=True, capture_output=True)
                    print(f"✅ 成功安装 {package}")
                except subprocess.CalledProcessError as e:
                    print(f"❌ 安装 {package} 失败: {e}")
                    return False
        
        return True
    
    def check_permissions_quick(self):
        """快速权限检查"""
        print("🔐 检查关键权限...")
        
        # 检查文件权限
        main_script = self.script_dir / "vibemuse_desktop.py"
        if not main_script.exists():
            print("❌ 找不到主程序文件")
            return False
        
        if not os.access(main_script, os.R_OK):
            print("❌ 无法读取主程序文件")
            return False
        
        # 检查目录权限
        if not os.access(self.script_dir, os.W_OK):
            print("⚠️ 应用目录没有写权限，某些功能可能受限")
        
        print("✅ 基础权限检查通过")
        return True
    
    def create_log_directory(self):
        """创建日志目录"""
        log_dir = Path.home() / "Library" / "Logs" / "VibeMuse"
        try:
            log_dir.mkdir(parents=True, exist_ok=True)
            print(f"📝 日志目录: {log_dir}")
            return log_dir
        except Exception as e:
            print(f"⚠️ 创建日志目录失败: {e}")
            return None
    
    def launch_app(self):
        """启动主应用"""
        main_script = self.script_dir / "vibemuse_desktop.py"
        
        print("🚀 启动 VibeMuse...")
        print("💡 提示:")
        print("   - 首次运行可能需要授权权限")
        print("   - 按 Ctrl+C 安全退出")
        print("   - 如遇问题请查看日志文件")
        print("-" * 40)
        
        try:
            # 切换到脚本目录
            os.chdir(self.script_dir)
            
            # 启动主应用
            self.app_process = subprocess.Popen([
                sys.executable, str(main_script)
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, 
               text=True, bufsize=1, universal_newlines=True)
            
            # 实时输出日志
            try:
                while True:
                    output = self.app_process.stdout.readline()
                    if output == '' and self.app_process.poll() is not None:
                        break
                    if output:
                        print(output.strip())
                
                # 等待进程结束
                return_code = self.app_process.wait()
                
                if return_code == 0:
                    print("✅ VibeMuse 正常退出")
                else:
                    print(f"⚠️ VibeMuse 异常退出 (返回码: {return_code})")
                    self.suggest_solutions(return_code)
                
                return return_code
                
            except KeyboardInterrupt:
                print("\n🛑 用户中断，正在安全退出...")
                self.cleanup()
                return 0
            
        except FileNotFoundError:
            print("❌ 无法找到 Python 解释器")
            return 1
        except PermissionError as e:
            print(f"❌ 权限错误: {e}")
            print("\n🔧 建议解决方案:")
            print("1. 检查文件权限: chmod +x vibemuse_desktop.py")
            print("2. 运行权限诊断: python3 macos_permission_helper.py")
            return 1
        except Exception as e:
            print(f"❌ 启动失败: {e}")
            return 1
    
    def suggest_solutions(self, return_code):
        """根据返回码建议解决方案"""
        print("\n🔧 可能的解决方案:")
        
        if return_code == 1:
            print("1. 运行权限检查: python3 macos_permission_helper.py")
            print("2. 检查依赖安装: pip3 install -r requirements.txt")
            print("3. 检查配置文件: config.json")
        
        elif return_code == 126:
            print("1. 权限问题，运行: chmod +x vibemuse_desktop.py")
            print("2. 检查系统权限设置")
        
        elif return_code == 127:
            print("1. 文件不存在或路径错误")
            print("2. 检查 Python 环境")
        
        else:
            print("1. 查看详细日志了解具体错误")
            print("2. 尝试重新安装依赖")
            print("3. 检查系统兼容性")
    
    def run(self):
        """主运行流程"""
        print("🍎 VibeMuse 启动器 v1.0")
        print("=" * 40)
        
        try:
            # 环境检查
            if not self.check_environment():
                return 1
            
            # 依赖检查
            if not self.check_dependencies():
                print("❌ 依赖检查失败")
                return 1
            
            # 权限检查
            if not self.check_permissions_quick():
                print("❌ 权限检查失败")
                return 1
            
            # 创建日志目录
            self.create_log_directory()
            
            print("=" * 40)
            
            # 启动应用
            return self.launch_app()
            
        except KeyboardInterrupt:
            print("\n👋 启动被用户取消")
            return 0
        except Exception as e:
            print(f"❌ 启动器发生错误: {e}")
            return 1
        finally:
            self.cleanup()

def main():
    """主函数"""
    launcher = VibeMuseLauncher()
    return launcher.run()

if __name__ == "__main__":
    sys.exit(main())