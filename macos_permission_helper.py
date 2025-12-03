#!/usr/bin/env python3

"""
macOS Permission Helper for VibeMuse
Diagnoses and fixes common permission issues on macOS
"""

import subprocess
import os
import sys
import time
import json
from pathlib import Path

class MacOSPermissionHelper:
    def __init__(self):
        self.script_dir = Path(__file__).parent.absolute()
        self.app_name = "VibeMuse"
        
    def check_file_permissions(self):
        """Check file permissions for the main script"""
        script_path = self.script_dir / "vibemuse_desktop.py"
        
        print("📁 检查文件权限...")
        
        if not script_path.exists():
            print(f"❌ 找不到主脚本: {script_path}")
            return False
            
        # Check if file is executable
        if not os.access(script_path, os.X_OK):
            print(f"⚠️ 脚本没有执行权限，正在修复...")
            try:
                os.chmod(script_path, 0o755)
                print("✅ 执行权限已修复")
            except PermissionError:
                print("❌ 无法修复执行权限，请运行: chmod +x vibemuse_desktop.py")
                return False
        else:
            print("✅ 文件权限正常")
            
        return True
    
    def check_accessibility_permission(self):
        """检查辅助功能权限"""
        print("🔐 检查辅助功能权限...")
        
        try:
            # 使用 AppleScript 测试权限
            script = '''
            tell application "System Events"
                try
                    set frontApp to name of first application process whose frontmost is true
                    return "granted"
                on error
                    return "denied"
                end try
            end tell
            '''
            
            result = subprocess.run([
                'osascript', '-e', script
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and "granted" in result.stdout:
                print("✅ 辅助功能权限已授权")
                return True
            else:
                print("❌ 辅助功能权限未授权")
                return False
                
        except subprocess.TimeoutExpired:
            print("⚠️ 权限检查超时")
            return False
        except Exception as e:
            print(f"⚠️ 权限检查失败: {e}")
            return False
    
    def check_microphone_permission(self):
        """检查麦克风权限"""
        print("🎤 检查麦克风权限...")
        
        try:
            import sounddevice as sd
            # 尝试获取默认输入设备
            default_device = sd.default.device[0]
            if default_device is not None:
                print("✅ 麦克风权限正常")
                return True
            else:
                print("❌ 无法访问麦克风")
                return False
        except Exception as e:
            print(f"❌ 麦克风权限检查失败: {e}")
            return False
    
    def open_accessibility_settings(self):
        """打开辅助功能设置"""
        print("🔧 打开系统偏好设置...")
        
        try:
            subprocess.run([
                'open', 'x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility'
            ], check=True)
            
            print("\n📋 请按以下步骤操作:")
            print("1. 在左侧选择 '辅助功能'")
            print("2. 点击🔒解锁（输入管理员密码）")
            print("3. 找到并勾选以下应用之一:")
            print("   - Terminal (如果通过终端运行)")
            print("   - Python (如果直接运行Python脚本)")
            print("   - PyCharm/VSCode (如果通过IDE运行)")
            print("4. 如果没有看到相关应用，点击 '+' 手动添加")
            print("5. 确保勾选框已选中")
            print("\n⚠️ 设置完成后需要重启应用程序")
            
            return True
            
        except subprocess.CalledProcessError:
            print("❌ 无法打开系统设置")
            return False
    
    def open_microphone_settings(self):
        """打开麦克风权限设置"""
        print("🎤 打开麦克风权限设置...")
        
        try:
            subprocess.run([
                'open', 'x-apple.systempreferences:com.apple.preference.security?Privacy_Microphone'
            ], check=True)
            
            print("\n📋 请在麦克风设置中:")
            print("1. 确保勾选了相关应用")
            print("2. 如果没有看到应用，尝试运行一次程序触发权限请求")
            
            return True
            
        except subprocess.CalledProcessError:
            print("❌ 无法打开麦克风设置")
            return False
    
    def check_gatekeeper_status(self):
        """检查Gatekeeper状态"""
        print("🛡️ 检查Gatekeeper状态...")
        
        try:
            result = subprocess.run([
                'spctl', '--status'
            ], capture_output=True, text=True)
            
            if "disabled" in result.stdout:
                print("✅ Gatekeeper已禁用（权限限制较少）")
            else:
                print("⚠️ Gatekeeper已启用（可能影响某些功能）")
                print("如需禁用Gatekeeper（仅用于开发测试）:")
                print("sudo spctl --master-disable")
                print("⚠️ 注意：这会降低系统安全性")
                
        except subprocess.CalledProcessError:
            print("⚠️ 无法检查Gatekeeper状态")
    
    def create_launcher_script(self):
        """创建启动脚本"""
        launcher_content = f'''#!/bin/bash

# VibeMuse macOS 启动脚本
# 自动处理权限和环境设置

echo "🍎 VibeMuse macOS 启动器"
echo "========================="

# 切换到脚本目录
cd "{self.script_dir}"

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 python3，请安装 Python 3"
    exit 1
fi

echo "✅ Python 3 已安装"

# 检查依赖
echo "🔍 检查依赖..."
python3 -c "import sounddevice, whisper, tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️ 缺少依赖，正在安装..."
    pip3 install -r requirements.txt
fi

echo "✅ 依赖检查完成"

# 检查权限
echo "🔐 检查权限..."
python3 macos_permission_helper.py --check-only

if [ $? -ne 0 ]; then
    echo "⚠️ 权限检查失败，请手动配置权限后重试"
    read -p "按回车键继续..."
fi

# 启动应用
echo "🚀 启动 VibeMuse..."
python3 vibemuse_desktop.py

echo "✅ VibeMuse 已退出"
'''
        
        launcher_path = self.script_dir / "start_vibemuse.sh"
        
        with open(launcher_path, 'w', encoding='utf-8') as f:
            f.write(launcher_content)
        
        # 设置执行权限
        os.chmod(launcher_path, 0o755)
        
        print(f"✅ 启动脚本已创建: {launcher_path}")
        return launcher_path
    
    def run_full_diagnosis(self):
        """运行完整诊断"""
        print("🔍 VibeMuse macOS 权限诊断工具")
        print("=" * 50)
        
        issues_found = []
        
        # 检查文件权限
        if not self.check_file_permissions():
            issues_found.append("文件权限")
        
        # 检查辅助功能权限
        if not self.check_accessibility_permission():
            issues_found.append("辅助功能权限")
        
        # 检查麦克风权限
        if not self.check_microphone_permission():
            issues_found.append("麦克风权限")
        
        # 检查Gatekeeper
        self.check_gatekeeper_status()
        
        print("\n" + "=" * 50)
        
        if not issues_found:
            print("✅ 所有权限检查通过！")
            print("🚀 现在可以正常运行 VibeMuse")
        else:
            print("❌ 发现以下问题:")
            for issue in issues_found:
                print(f"   - {issue}")
            
            print("\n🔧 修复建议:")
            
            if "辅助功能权限" in issues_found:
                print("1. 配置辅助功能权限:")
                print("   python3 macos_permission_helper.py --fix-accessibility")
            
            if "麦克风权限" in issues_found:
                print("2. 配置麦克风权限:")
                print("   python3 macos_permission_helper.py --fix-microphone")
        
        # 创建启动脚本
        launcher_path = self.create_launcher_script()
        print(f"\n💡 建议使用启动脚本: {launcher_path}")
        
        return len(issues_found) == 0

def main():
    helper = MacOSPermissionHelper()
    
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        
        if arg == "--check-only":
            # 仅检查权限，不打开设置界面
            success = True
            if not helper.check_file_permissions():
                success = False
            if not helper.check_accessibility_permission():
                success = False
            if not helper.check_microphone_permission():
                success = False
            sys.exit(0 if success else 1)
        
        elif arg == "--fix-accessibility":
            helper.open_accessibility_settings()
        
        elif arg == "--fix-microphone":
            helper.open_microphone_settings()
        
        elif arg == "--create-launcher":
            launcher_path = helper.create_launcher_script()
            print(f"✅ 启动脚本已创建: {launcher_path}")
        
        else:
            print("用法:")
            print("  python3 macos_permission_helper.py                   # 完整诊断")
            print("  python3 macos_permission_helper.py --check-only     # 仅检查权限")
            print("  python3 macos_permission_helper.py --fix-accessibility  # 打开辅助功能设置")
            print("  python3 macos_permission_helper.py --fix-microphone     # 打开麦克风设置")
            print("  python3 macos_permission_helper.py --create-launcher    # 创建启动脚本")
    else:
        # 运行完整诊断
        helper.run_full_diagnosis()

if __name__ == "__main__":
    main()