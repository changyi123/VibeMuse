#!/bin/bash

# VibeMuse macOS 启动脚本
# 自动处理权限和环境设置

echo "🍎 VibeMuse macOS 启动器"
echo "========================="

# 切换到脚本目录
cd "/Users/joe/Documents/ai/VibeMuse"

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
