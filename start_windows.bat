@echo off
chcp 65001 > nul
title VibeMuse - 智能语音输入工具

echo ========================================
echo   🚀 启动 VibeMuse
echo ========================================
echo.

:: 检查Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    py --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo ❌ 未找到Python，请先安装Python 3.8+
        echo 📥 下载地址: https://www.python.org/downloads/
        pause
        exit /b 1
    ) else (
        set PYTHON_CMD=py
    )
) else (
    set PYTHON_CMD=python
)

echo 🔍 检查依赖...

:: 快速检查核心依赖
%PYTHON_CMD% -c "import pynput, pyperclip, sounddevice, numpy, whisper" 2>nul
if %errorlevel% neq 0 (
    echo.
    echo ⚠️  缺少必要的依赖包
    echo 📦 正在自动安装依赖...
    echo.
    
    %PYTHON_CMD% -m pip install pynput pyperclip sounddevice numpy openai-whisper --quiet
    
    if %errorlevel% neq 0 (
        echo ❌ 依赖安装失败，请手动运行: pip install -r requirements.txt
        pause
        exit /b 1
    )
    
    echo ✅ 依赖安装完成
)

:: 启动程序
echo.
echo 🎙️ 启动 VibeMuse 桌面版...
echo.
echo ========================================
echo   使用说明：
echo   • 按住 Ctrl+M 开始录音
echo   • 松开按键自动转文字
echo   • 按 ESC 或关闭窗口退出
echo ========================================
echo.

%PYTHON_CMD% vibemuse_desktop.py

if %errorlevel% neq 0 (
    echo.
    echo ❌ 程序异常退出
    echo 请查看错误信息或联系技术支持
    pause
)