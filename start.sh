#!/bin/bash

# VibeMuse 快速启动脚本
# 自动安装依赖并启动程序

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 启动 VibeMuse..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 python3，请先安装 Python 3.8+"
    echo "📥 下载地址: https://www.python.org/downloads/"
    exit 1
fi

# 检查核心依赖
echo "🔍 检查依赖..."
MISSING_DEPS=()

if ! python3 -c "import pynput" 2>/dev/null; then
    MISSING_DEPS+=("pynput")
fi

if ! python3 -c "import pyperclip" 2>/dev/null; then
    MISSING_DEPS+=("pyperclip")
fi

if ! python3 -c "import sounddevice" 2>/dev/null; then
    MISSING_DEPS+=("sounddevice")
fi

if ! python3 -c "import numpy" 2>/dev/null; then
    MISSING_DEPS+=("numpy")
fi

if ! python3 -c "import scipy" 2>/dev/null; then
    MISSING_DEPS+=("scipy")
fi

if ! python3 -c "import whisper" 2>/dev/null; then
    MISSING_DEPS+=("openai-whisper")
fi

# 安装缺失依赖
if [ ${#MISSING_DEPS[@]} -ne 0 ]; then
    echo "📦 安装缺失依赖: ${MISSING_DEPS[*]}"
    echo "⏳ 这可能需要几分钟，请耐心等待..."
    
    # macOS特殊处理
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "🍎 检测到macOS，安装系统依赖..."
        pip3 install pyobjc-framework-Quartz pyobjc-framework-ApplicationServices --quiet || true
    fi
    
    # 安装核心依赖
    pip3 install "${MISSING_DEPS[@]}" --quiet
    echo "✅ 依赖安装完成"
fi

# macOS权限提醒
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo ""
    echo "🔐 请确保已授予以下权限："
    echo "   • 麦克风权限：系统偏好设置 > 安全性与隐私 > 隐私 > 麦克风"
    echo "   • 辅助功能权限：系统偏好设置 > 安全性与隐私 > 隐私 > 辅助功能"
    echo ""
fi

# 启动程序

# 检查并预下载Whisper模型
echo "🔍 检查语音模型..."
python3 check_whisper_models.py > /dev/null 2>&1 || {
    echo "📦 首次使用，需要下载语音模型..."
    echo ""
    echo "请选择下载方式："
    echo "1. 使用默认链接下载 (可能失败)"
    echo "2. 使用自定义链接下载 (推荐)"
    echo ""
    read -p "请选择 [1/2]: " choice
    
    case $choice in
        1)
            echo "⏳ 使用默认链接下载，请稍候..."
            python3 model_downloader_gitee_direct.py
            ;;
        2)
            echo "🔗 启动交互式自定义下载..."
            python3 model_downloader_gitee_direct.py interactive
            ;;
        *)
            echo "❌ 无效选择，使用默认方式下载..."
            python3 model_downloader_gitee_direct.py
            ;;
    esac
}

echo "🎙️ 启动 VibeMuse 桌面版..."
python3 vibemuse_desktop.py