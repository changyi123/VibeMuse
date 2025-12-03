#!/bin/bash

# VibeMuse 应用安装脚本（修复版）
# 安装到macOS Applications文件夹并创建启动器

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_NAME="VibeMuse"
APP_DIR="/Applications/${APP_NAME}.app"

echo "🔧 安装 VibeMuse 到应用程序文件夹..."

# 检查Python路径
PYTHON_PATH=$(which python3)
if [ -z "$PYTHON_PATH" ]; then
    echo "❌ 未找到 python3"
    exit 1
fi
echo "📍 Python路径: $PYTHON_PATH"

# 创建应用程序包结构
echo "📁 创建应用程序包..."
sudo mkdir -p "${APP_DIR}/Contents/MacOS"
sudo mkdir -p "${APP_DIR}/Contents/Resources"

# 创建 Info.plist
echo "📝 创建应用程序信息..."
sudo tee "${APP_DIR}/Contents/Info.plist" > /dev/null <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>VibeMuse</string>
    <key>CFBundleIdentifier</key>
    <string>com.vibemuse.app</string>
    <key>CFBundleName</key>
    <string>VibeMuse</string>
    <key>CFBundleDisplayName</key>
    <string>VibeMuse</string>
    <key>CFBundleVersion</key>
    <string>2.0.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleSignature</key>
    <string>VMSE</string>
    <key>CFBundleIconFile</key>
    <string>icon.icns</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.15</string>
    <key>NSRequiresAquaSystemAppearance</key>
    <false/>
    <key>NSMicrophoneUsageDescription</key>
    <string>VibeMuse需要麦克风权限来进行语音识别</string>
    <key>LSUIElement</key>
    <false/>
</dict>
</plist>
EOF

# 创建启动脚本 - 使用绝对路径并记录日志
echo "🎯 创建启动脚本..."
sudo tee "${APP_DIR}/Contents/MacOS/VibeMuse" > /dev/null <<EOF
#!/bin/bash

# 设置日志文件
LOG_FILE="\$HOME/Library/Logs/VibeMuse.log"
ERROR_LOG="\$HOME/Library/Logs/VibeMuse.error.log"

# 创建日志目录
mkdir -p "\$HOME/Library/Logs"

# 记录启动时间
echo "===== VibeMuse启动: \$(date) =====" >> "\$LOG_FILE"

# 设置环境变量
export PATH="/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:\$PATH"
export PYTHONUNBUFFERED=1

# 切换到应用程序目录
cd "${SCRIPT_DIR}" 2>> "\$ERROR_LOG"

# 检查目录是否存在
if [ ! -d "${SCRIPT_DIR}" ]; then
    echo "错误: 源码目录不存在: ${SCRIPT_DIR}" >> "\$ERROR_LOG"
    osascript -e 'display alert "VibeMuse启动失败" message "源码目录不存在，请重新安装"'
    exit 1
fi

# 检查主程序文件
if [ ! -f "${SCRIPT_DIR}/vibemuse_desktop.py" ]; then
    echo "错误: 主程序文件不存在" >> "\$ERROR_LOG"
    osascript -e 'display alert "VibeMuse启动失败" message "主程序文件不存在"'
    exit 1
fi

# 启动Python程序
echo "启动命令: ${PYTHON_PATH} vibemuse_desktop.py" >> "\$LOG_FILE"
${PYTHON_PATH} "${SCRIPT_DIR}/vibemuse_desktop.py" >> "\$LOG_FILE" 2>> "\$ERROR_LOG"

# 记录退出状态
EXIT_CODE=\$?
echo "退出状态: \$EXIT_CODE" >> "\$LOG_FILE"

if [ \$EXIT_CODE -ne 0 ]; then
    # 读取最后的错误信息
    LAST_ERROR=\$(tail -n 5 "\$ERROR_LOG" | tr '\n' ' ')
    osascript -e "display alert \"VibeMuse启动失败\" message \"错误: \$LAST_ERROR\""
fi

exit \$EXIT_CODE
EOF

# 设置执行权限
echo "🔐 设置权限..."
sudo chmod +x "${APP_DIR}/Contents/MacOS/VibeMuse"

# 复制图标文件（如果存在）
if [ -f "${SCRIPT_DIR}/icon.icns" ]; then
    echo "🎨 复制应用程序图标..."
    sudo cp "${SCRIPT_DIR}/icon.icns" "${APP_DIR}/Contents/Resources/"
fi

# 设置所有者
sudo chown -R $(whoami):staff "${APP_DIR}"

# 刷新启动台
echo "🔄 刷新启动台..."
killall Dock 2>/dev/null || true

echo ""
echo "✅ 安装完成！"
echo "📱 可以在启动台或应用程序文件夹中找到 VibeMuse"
echo "🎯 也可以通过 Spotlight 搜索启动"
echo ""
echo "📝 日志文件位置:"
echo "   • 运行日志: ~/Library/Logs/VibeMuse.log"
echo "   • 错误日志: ~/Library/Logs/VibeMuse.error.log"
echo ""
echo "🔍 如果启动失败，请查看日志文件了解详情"