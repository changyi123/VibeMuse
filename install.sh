#!/bin/bash

# VibeScribe 应用安装脚本
# 安装到macOS Applications文件夹并创建启动器

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_NAME="VibeScribe"
APP_DIR="/Applications/${APP_NAME}.app"

echo "🔧 安装 VibeScribe 到应用程序文件夹..."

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
    <string>VibeScribe</string>
    <key>CFBundleIdentifier</key>
    <string>com.vibescribe.app</string>
    <key>CFBundleName</key>
    <string>VibeScribe</string>
    <key>CFBundleDisplayName</key>
    <string>VibeScribe</string>
    <key>CFBundleVersion</key>
    <string>2.0.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleSignature</key>
    <string>VSBC</string>
    <key>CFBundleIconFile</key>
    <string>icon.icns</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.15</string>
    <key>NSRequiresAquaSystemAppearance</key>
    <false/>
</dict>
</plist>
EOF

# 创建启动脚本
echo "🎯 创建启动脚本..."
sudo tee "${APP_DIR}/Contents/MacOS/VibeScribe" > /dev/null <<EOF
#!/bin/bash

# 进入源码目录
cd "${SCRIPT_DIR}"

# 启动Python程序
python3 vibescribe_desktop.py
EOF

# 复制图标文件（如果存在）
if [ -f "${SCRIPT_DIR}/icon.icns" ]; then
    echo "🎨 复制应用程序图标..."
    sudo cp "${SCRIPT_DIR}/icon.icns" "${APP_DIR}/Contents/Resources/"
fi

# 设置执行权限
echo "🔐 设置权限..."
sudo chmod +x "${APP_DIR}/Contents/MacOS/VibeScribe"

# 设置所有者
sudo chown -R $(whoami):staff "${APP_DIR}"

echo "✅ 安装完成！"
echo "📱 可以在启动台或应用程序文件夹中找到 VibeScribe"
echo "🎯 也可以通过 Spotlight 搜索启动"