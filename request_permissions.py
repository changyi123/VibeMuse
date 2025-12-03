#!/usr/bin/env python3
"""
权限请求工具 - 主动请求辅助功能权限
"""

import subprocess
import sys
import os

def request_accessibility_permission():
    """请求辅助功能权限"""
    print("🔐 正在请求辅助功能权限...")
    
    # 尝试使用AppleScript请求权限
    applescript = '''
    tell application "System Events"
        try
            keystroke "test"
        on error
            display dialog "需要辅助功能权限才能监听键盘。请在系统偏好设置中授权。" buttons {"打开设置", "取消"} default button "打开设置"
            if button returned of result is "打开设置" then
                do shell script "open 'x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility'"
            end if
        end try
    end tell
    '''
    
    try:
        result = subprocess.run([
            'osascript', '-e', applescript
        ], capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print("✅ 权限请求已发送")
        else:
            print(f"⚠️ 权限请求可能失败: {result.stderr}")
            
    except Exception as e:
        print(f"❌ 无法发送权限请求: {e}")

def check_accessibility_permission():
    """检查辅助功能权限"""
    try:
        from pynput import keyboard
        
        # 创建一个临时监听器来测试权限
        def test_press(key):
            return False  # 立即停止
            
        listener = keyboard.Listener(on_press=test_press)
        listener.start()
        listener.join(timeout=1)
        
        return True
    except:
        return False

def main():
    print("🔧 VibeScribe 权限检查工具")
    print("=" * 50)
    
    if check_accessibility_permission():
        print("✅ 辅助功能权限已授权")
    else:
        print("❌ 辅助功能权限未授权")
        print("\n📋 授权步骤:")
        print("1. 系统偏好设置 → 安全性与隐私 → 隐私")
        print("2. 选择左侧的 '辅助功能'")
        print("3. 点击🔒解锁，输入密码")
        print("4. 点击 '+' 添加 VibeScribe.app")
        print("5. 或者添加 Terminal (如果从终端运行)")
        print("6. 确保勾选授权")
        
        # 自动打开设置
        request_accessibility_permission()

if __name__ == "__main__":
    main()