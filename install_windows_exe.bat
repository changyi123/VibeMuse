@echo off
chcp 65001 >nul

echo 🎙️ VibeScribe Windows 安装器
echo ============================

set "EXE_PATH=dist\VibeScribe.exe"
set "INSTALL_DIR=%USERPROFILE%\AppData\Local\VibeScribe"
set "DESKTOP_LINK=%USERPROFILE%\Desktop\VibeScribe.lnk"
set "START_MENU_LINK=%APPDATA%\Microsoft\Windows\Start Menu\Programs\VibeScribe.lnk"

REM 检查 EXE 文件
if not exist "%EXE_PATH%" (
    echo ❌ 错误: 未找到 %EXE_PATH%
    echo 请先运行 python build_windows_exe.py
    pause
    exit /b 1
)

echo ✅ 找到可执行文件: %EXE_PATH%

REM 创建安装目录
echo 📁 创建安装目录...
if exist "%INSTALL_DIR%" rmdir /s /q "%INSTALL_DIR%"
mkdir "%INSTALL_DIR%"

REM 复制文件
echo 📦 正在安装...
copy "%EXE_PATH%" "%INSTALL_DIR%\"
if exist "icon.ico" copy "icon.ico" "%INSTALL_DIR%\"

REM 创建桌面快捷方式
echo 🖥️ 创建桌面快捷方式...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP_LINK%'); $Shortcut.TargetPath = '%INSTALL_DIR%\VibeScribe.exe'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.IconLocation = '%INSTALL_DIR%\icon.ico'; $Shortcut.Save()"

REM 创建开始菜单快捷方式
echo 📱 创建开始菜单快捷方式...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%START_MENU_LINK%'); $Shortcut.TargetPath = '%INSTALL_DIR%\VibeScribe.exe'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.IconLocation = '%INSTALL_DIR%\icon.ico'; $Shortcut.Save()"

echo ✅ 安装成功!
echo.
echo 🚀 启动方式:
echo 1. 双击桌面上的 VibeScribe 快捷方式
echo 2. 从开始菜单启动 VibeScribe
echo 3. 直接运行: %INSTALL_DIR%\VibeScribe.exe
echo.
echo ⚠️ 首次运行可能需要授权:
echo 1. Windows 防火墙权限
echo 2. 麦克风访问权限
echo.
echo 💡 使用说明:
echo - 按住 Ctrl+M 开始录音
echo - 松开按键停止录音并处理
echo.

set /p "launch=是否立即启动 VibeScribe? (y/n): "
if /i "%launch%"=="y" (
    echo 🚀 正在启动...
    start "" "%INSTALL_DIR%\VibeScribe.exe"
)

pause