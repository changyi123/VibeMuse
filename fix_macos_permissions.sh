#!/bin/bash

# VibeMuse macOS 权限一键修复工具
# 解决 "Operation not permitted" 错误

echo "🍎 VibeMuse macOS 权限修复工具"
echo "================================"

# 切换到脚本目录
cd "$(dirname "$0")"

echo "📁 修复文件权限..."

# 修复主要脚本的执行权限
chmod +x vibemuse_desktop.py
chmod +x vibemuse_launcher.py  
chmod +x macos_permission_helper.py
chmod +x start_vibemuse.sh
chmod +x *.sh
chmod +x *.py 2>/dev/null || true

echo "✅ 文件权限已修复"

echo "🔍 运行权限诊断..."
python3 macos_permission_helper.py

echo ""
echo "🚀 权限修复完成！"
echo ""
echo "现在可以使用以下方式启动 VibeMuse:"
echo "1. python3 vibemuse_launcher.py  (推荐)"
echo "2. ./start_vibemuse.sh"
echo "3. python3 vibemuse_desktop.py"
echo ""
echo "如仍有权限问题，请按照诊断工具的提示进行操作。"