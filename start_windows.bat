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

echo 🔍 检查语音模型...
%PYTHON_CMD% check_whisper_models.py >nul 2>&1
if %errorlevel% neq 0 (
    echo 📦 首次使用，需要下载语音模型...
    echo.
    echo 请选择下载方式：
    echo 1. 使用默认链接下载 (可能失败)
    echo 2. 使用自定义链接下载 (推荐)
    echo.
    set /p choice="请选择 [1/2]: "
    
    if "!choice!"=="1" (
        echo ⏳ 使用默认链接下载，请稍候...
        %PYTHON_CMD% model_downloader_gitee_direct.py
    ) else if "!choice!"=="2" (
        echo 🔗 启动交互式自定义下载...
        %PYTHON_CMD% model_downloader_gitee_direct.py interactive
    ) else (
        echo ❌ 无效选择，使用默认方式下载...
        %PYTHON_CMD% model_downloader_gitee_direct.py
    )
)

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