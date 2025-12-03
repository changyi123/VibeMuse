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

if ! python3 -c "import transformers" 2>/dev/null; then
    MISSING_DEPS+=("transformers")
fi

if ! python3 -c "import torch" 2>/dev/null; then
    MISSING_DEPS+=("torch")
fi

if ! python3 -c "import librosa" 2>/dev/null; then
    MISSING_DEPS+=("librosa")
fi

if ! python3 -c "import pystray" 2>/dev/null; then
    MISSING_DEPS+=("pystray")
fi

if ! python3 -c "import PIL" 2>/dev/null; then
    MISSING_DEPS+=("pillow")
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
    
    # 升级pip避免版本问题
    echo "🔧 升级pip..."
    python3 -m pip install --upgrade pip --quiet || echo "⚠️ pip升级失败，继续..."
    
    # 安装核心依赖 - 使用更好的策略
    echo "📦 安装核心依赖..."
    if python3 -m pip install --only-binary=all --prefer-binary "${MISSING_DEPS[@]}" --quiet; then
        echo "✅ 依赖安装完成 (预编译包)"
    else
        echo "⚠️ 预编译安装失败，尝试标准安装..."
        if pip3 install "${MISSING_DEPS[@]}" --quiet; then
            echo "✅ 依赖安装完成"
        else
            echo "❌ 依赖安装失败，请手动安装："
            echo "   pip3 install transformers torch librosa"
            echo "   然后重新运行 ./start.sh"
            exit 1
        fi
    fi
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

# 使用transformers自动下载模型，无需手动预下载
echo "🔍 语音模型将在首次使用时自动从Gitee下载..."

echo "🎙️ 启动 VibeMuse 桌面版..."
python3 vibemuse_desktop.py