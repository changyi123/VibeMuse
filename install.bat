@echo off
chcp 65001 > nul
setlocal enabledelayedexpansion

echo ========================================
echo   VibeMuse Windows 安装脚本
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

echo ✅ 检测到Python: %PYTHON_CMD%
%PYTHON_CMD% --version

:: 检查并安装依赖
echo.
echo 🔍 检查依赖...

:: 创建临时Python脚本检查依赖
echo import sys > check_deps.py
echo missing_deps = [] >> check_deps.py
echo try: >> check_deps.py
echo     import pynput >> check_deps.py
echo except: missing_deps.append('pynput') >> check_deps.py
echo try: >> check_deps.py
echo     import pyperclip >> check_deps.py
echo except: missing_deps.append('pyperclip') >> check_deps.py
echo try: >> check_deps.py
echo     import sounddevice >> check_deps.py
echo except: missing_deps.append('sounddevice') >> check_deps.py
echo try: >> check_deps.py
echo     import numpy >> check_deps.py
echo except: missing_deps.append('numpy') >> check_deps.py
echo try: >> check_deps.py
echo     import whisper >> check_deps.py
echo except: missing_deps.append('openai-whisper') >> check_deps.py
echo if missing_deps: >> check_deps.py
echo     print(' '.join(missing_deps)) >> check_deps.py
echo     sys.exit(1) >> check_deps.py
echo else: >> check_deps.py
echo     sys.exit(0) >> check_deps.py

:: 运行检查脚本
for /f "delims=" %%i in ('%PYTHON_CMD% check_deps.py 2^>nul') do set MISSING_DEPS=%%i
if %errorlevel% neq 0 (
    echo 📦 安装缺失依赖: %MISSING_DEPS%
    echo ⏳ 这可能需要几分钟，请耐心等待...
    %PYTHON_CMD% -m pip install %MISSING_DEPS% --quiet
    if %errorlevel% neq 0 (
        echo ❌ 依赖安装失败
        del check_deps.py
        pause
        exit /b 1
    )
    echo ✅ 依赖安装完成
) else (
    echo ✅ 所有依赖已安装
)

:: 清理临时文件
del check_deps.py >nul 2>&1

:: 创建桌面快捷方式
echo.
echo 📌 创建桌面快捷方式...

:: 创建VBS脚本来创建快捷方式
echo Set oWS = WScript.CreateObject("WScript.Shell") > CreateShortcut.vbs
echo sLinkFile = oWS.SpecialFolders("Desktop") ^& "\VibeMuse.lnk" >> CreateShortcut.vbs
echo Set oLink = oWS.CreateShortCut(sLinkFile) >> CreateShortcut.vbs
echo oLink.TargetPath = "%CD%\start_windows.bat" >> CreateShortcut.vbs
echo oLink.WorkingDirectory = "%CD%" >> CreateShortcut.vbs
echo oLink.Description = "VibeMuse - 智能语音输入工具" >> CreateShortcut.vbs
echo oLink.IconLocation = "%CD%\icon.ico" >> CreateShortcut.vbs
echo oLink.Save >> CreateShortcut.vbs

cscript //nologo CreateShortcut.vbs
del CreateShortcut.vbs >nul 2>&1

echo ✅ 桌面快捷方式已创建

:: 创建开始菜单项
echo.
echo 📌 创建开始菜单项...

set "START_MENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs\VibeMuse"
if not exist "%START_MENU%" mkdir "%START_MENU%"

:: 创建启动脚本
echo @echo off > "%START_MENU%\VibeMuse.bat"
echo cd /d "%CD%" >> "%START_MENU%\VibeMuse.bat"
echo start %PYTHON_CMD% vibemuse_desktop.py >> "%START_MENU%\VibeMuse.bat"

echo ✅ 开始菜单项已创建

:: 询问是否设置开机自启
echo.
set /p AUTOSTART=是否设置开机自启动？(Y/N): 
if /i "%AUTOSTART%"=="Y" (
    echo 设置开机自启动...
    
    :: 创建启动脚本
    set "STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
    echo @echo off > "%STARTUP_FOLDER%\VibeMuse.bat"
    echo cd /d "%CD%" >> "%STARTUP_FOLDER%\VibeMuse.bat"
    echo start /min %PYTHON_CMD% vibemuse_desktop.py >> "%STARTUP_FOLDER%\VibeMuse.bat"
    
    echo ✅ 开机自启动已设置
)

echo.
echo ========================================
echo ✅ 安装完成！
echo.
echo 启动方式：
echo   1. 双击桌面上的 VibeMuse 快捷方式
echo   2. 从开始菜单搜索 VibeMuse
echo   3. 运行 start_windows.bat
echo.
echo 使用方法：
echo   • 按住 Ctrl+M 开始录音
echo   • 松开按键自动转文字并输入
echo ========================================
echo.
pause