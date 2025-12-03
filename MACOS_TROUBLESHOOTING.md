# macOS 故障排除指南

VibeMuse 在 macOS 上可能遇到的权限和运行问题解决方案。

## 快速解决方案

### 1. 使用推荐的启动方式

```bash
# 方式一：使用 Python 启动器（推荐）
python3 vibemuse_launcher.py

# 方式二：使用 Shell 脚本
./start_vibemuse.sh

# 方式三：权限诊断后启动
python3 macos_permission_helper.py
./start_vibemuse.sh
```

### 2. 一键权限修复

```bash
# 运行完整的权限诊断和修复
python3 macos_permission_helper.py

# 仅检查权限状态
python3 macos_permission_helper.py --check-only

# 打开辅助功能设置
python3 macos_permission_helper.py --fix-accessibility

# 打开麦克风设置
python3 macos_permission_helper.py --fix-microphone
```

## 常见错误和解决方案

### "Operation not permitted" 错误

这个错误通常由以下原因引起：

#### 原因 1: 文件权限问题
```bash
# 解决方案：设置执行权限
chmod +x vibemuse_desktop.py
chmod +x *.sh
chmod +x *.py
```

#### 原因 2: 辅助功能权限未授权
1. 打开"系统偏好设置" → "安全性与隐私" → "隐私"
2. 选择左侧的"辅助功能"
3. 点击🔒解锁（输入管理员密码）
4. 勾选以下应用之一：
   - Terminal（如果通过终端运行）
   - Python（如果直接运行 Python 脚本）
   - PyCharm/VSCode（如果通过 IDE 运行）

#### 原因 3: 麦克风权限未授权
1. 打开"系统偏好设置" → "安全性与隐私" → "隐私"
2. 选择左侧的"麦克风"
3. 确保勾选了相关应用

#### 原因 4: Gatekeeper 限制
```bash
# 检查 Gatekeeper 状态
spctl --status

# 临时禁用（仅用于开发测试，会降低安全性）
sudo spctl --master-disable

# 重新启用
sudo spctl --master-enable
```

### "Module not found" 错误

```bash
# 安装缺失的依赖
pip3 install -r requirements.txt

# 或者单独安装
pip3 install sounddevice whisper openai-whisper pynput numpy tkinter
```

### "Cannot access microphone" 错误

1. 检查麦克风权限（见上文）
2. 检查音频设备：
   ```bash
   python3 -c "import sounddevice; print(sounddevice.query_devices())"
   ```
3. 确保没有其他应用占用麦克风

### "Accessibility API not available" 错误

1. 确保启用了辅助功能权限
2. 重启应用程序
3. 如果是通过 IDE 运行，给 IDE 授予辅助功能权限

## 高级解决方案

### 创建应用程序包

如果经常使用，可以创建 macOS 应用程序包：

```bash
# 使用 py2app（需要先安装）
pip3 install py2app

# 创建 setup.py 文件并构建
python3 setup.py py2app
```

### 代码签名（开发者）

```bash
# 对可执行文件进行签名
codesign -s "Developer ID Application: Your Name" vibemuse_desktop.py

# 验证签名
codesign -v vibemuse_desktop.py
```

### 系统完整性保护 (SIP) 问题

如果遇到 SIP 相关问题（不推荐禁用）：

```bash
# 检查 SIP 状态
csrutil status

# 禁用 SIP（需要重启到恢复模式，不推荐）
# csrutil disable
```

## 环境要求

### 最低要求
- macOS 10.14 (Mojave) 或更高版本
- Python 3.7 或更高版本
- 至少 2GB 可用内存
- 支持的音频输入设备

### 推荐配置
- macOS 11.0 (Big Sur) 或更高版本
- Python 3.9 或更高版本
- 4GB 或更多内存
- 专用麦克风设备

## 文件说明

### 核心文件
- `vibemuse_desktop.py` - 主应用程序
- `vibemuse_launcher.py` - 安全启动器（推荐使用）
- `start_vibemuse.sh` - Shell 启动脚本
- `macos_permission_helper.py` - 权限诊断工具

### 配置文件
- `config.json` - 应用程序配置
- `requirements.txt` - Python 依赖列表

### 日志文件
- `~/Library/Logs/VibeMuse/` - 应用程序日志目录

## 常用命令

### 权限相关
```bash
# 检查并修复所有权限
python3 macos_permission_helper.py

# 查看当前权限状态
python3 macos_permission_helper.py --check-only

# 手动打开系统设置
open "x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility"
open "x-apple.systempreferences:com.apple.preference.security?Privacy_Microphone"
```

### 调试相关
```bash
# 查看详细日志
tail -f ~/Library/Logs/VibeMuse/vibemuse_*.log

# 测试依赖
python3 -c "import sounddevice, whisper, tkinter, pynput; print('All dependencies OK')"

# 测试麦克风
python3 -c "import sounddevice as sd; print(sd.query_devices())"
```

### 进程管理
```bash
# 查找 VibeMuse 进程
ps aux | grep -i vibemuse

# 强制停止所有 VibeMuse 进程
pkill -f vibemuse

# 监控系统资源使用
top -pid $(pgrep -f vibemuse)
```

## 联系支持

如果上述解决方案都无法解决问题，请：

1. 运行完整诊断：`python3 macos_permission_helper.py`
2. 收集日志文件：`~/Library/Logs/VibeMuse/`
3. 记录错误信息和系统环境
4. 提交问题报告（包含诊断结果和日志）

## 已知问题

### macOS Ventura (13.0) 及更高版本
- 可能需要额外的隐私权限确认
- 建议使用最新版本的依赖包

### Apple Silicon (M1/M2) Mac
- 确保使用 ARM64 版本的 Python 和依赖包
- 某些包可能需要通过 Rosetta 运行

### 虚拟环境
- 确保虚拟环境具有正确的权限
- 权限授权应该针对虚拟环境中的 Python 解释器