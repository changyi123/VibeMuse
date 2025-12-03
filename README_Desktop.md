# 🎙️ VibeScribe 桌面版

## 📖 简介

VibeScribe 桌面版是一个用户友好的语音转文字工具，支持：

- 🎯 **系统托盘运行** - 后台常驻，随时可用
- 🎤 **一键录音** - 按住 Ctrl+M 开始录音
- 🤖 **AI 增强** - 自动优化识别结果
- 📝 **可视化编辑** - 弹窗编辑，支持复制和自动输入
- 🚀 **开箱即用** - 智能默认配置，无需复杂设置

## 🔧 安装方式

### 方式一：一键安装（推荐）

```bash
chmod +x install_desktop.sh
./install_desktop.sh
```

### 方式二：手动安装依赖

```bash
# 基础依赖
pip3 install openai-whisper pyperclip pynput requests

# 桌面应用依赖
pip3 install pystray pillow

# 启动应用
./launch_desktop.sh
```

## 🚀 快速启动

### macOS
- 双击 `Applications` 中的 `VibeScribe.app`
- 或运行: `./launch_desktop.sh`

### Linux
- 在应用程序菜单中找到 VibeScribe
- 或运行: `./launch_desktop.sh`

### Windows
- 运行: `python vibescribe_desktop.py`

## 💡 使用说明

1. **启动应用**
   - 首次启动会显示主窗口
   - 可最小化到系统托盘

2. **开始录音**
   - 按住 `Ctrl+M` 开始录音
   - 录音窗口立即显示

3. **录音处理**
   - 松开按键停止录音
   - 自动语音识别和文本优化
   - 在编辑窗口中显示结果

4. **选择操作**
   - 📋 **确定并复制** - 文本复制到剪贴板
   - ⌨️ **确定并自动输入** - 直接粘贴到目标位置

## 🎯 功能特点

### 🔥 热键录音
- **默认热键**: `Ctrl+M`
- **支持组合键**: `Ctrl+E`、`Alt+M` 等
- **实时状态显示**: 录音时长、状态动画

### 🤖 AI 增强
- **语音引擎**: Whisper Small（244MB，准确率高）
- **智能优化**: 通义千问文本增强
- **多语言支持**: 中文、英文

### 📱 系统托盘
- **后台运行**: 最小化到系统托盘
- **快捷操作**: 右键菜单控制
- **状态监控**: 实时显示服务状态

### 🎨 现代 UI
- **统一窗口**: 录音+编辑一体化
- **状态转换**: 录音→处理→编辑平滑过渡
- **焦点优化**: 无需手动点击获取焦点

## ⚙️ 配置选项

### 默认配置
```json
{
    "speech_engine": "whisper",
    "whisper_model": "small",
    "language": "zh",
    "output_mode": "edit",
    "hotkey": "ctrl+m",
    "enhance_mode": true
}
```

### 自定义配置
- 修改 `config.json` 文件
- 在桌面应用中点击"设置"按钮
- 重启服务生效

## 🛠️ 高级功能

### 系统托盘菜单
- **显示主窗口** - 恢复主界面
- **重启服务** - 重新加载配置
- **退出** - 完全关闭程序

### 热键自定义
支持的热键格式：
- `ctrl+m` - Ctrl + M
- `ctrl+e` - Ctrl + E  
- `alt+m` - Alt + M
- `f12` - 功能键
- `cmd+m` - macOS Command 键

### 输出模式
- **编辑模式**: 弹出编辑窗口，可修改后操作
- **直接模式**: 识别后立即粘贴到当前位置

## 📋 系统要求

- **Python**: 3.8+
- **操作系统**: macOS 10.14+, Ubuntu 18.04+, Windows 10+
- **内存**: 推荐 4GB+（Whisper 模型需要）
- **网络**: 文本增强功能需要网络连接

## 🐛 故障排除

### 常见问题

1. **录音没反应**
   - 检查麦克风权限
   - 确认热键没有被其他应用占用

2. **无法自动输入**
   - 确认目标应用有焦点
   - 检查辅助功能权限（macOS）

3. **托盘图标不显示**
   - 安装依赖: `pip install pystray pillow`
   - 检查系统托盘设置

4. **语音识别不准确**
   - 确保环境安静
   - 说话清晰，语速适中
   - 考虑使用更大的 Whisper 模型

### 日志查看
- 控制台输出显示详细日志
- 检查 `/tmp/vibescribe_*.txt` 临时文件

## 🔄 更新升级

```bash
# 更新代码
git pull

# 重新安装依赖（如有新增）
pip3 install -r requirements.txt

# 重启桌面应用
./launch_desktop.sh
```

## 🤝 支持与反馈

- **问题反馈**: 通过 GitHub Issues
- **功能建议**: 欢迎提出改进意见
- **使用交流**: 分享使用技巧和经验

## 📄 许可证

MIT License - 自由使用、修改和分发

---

**享受高效的语音输入体验！** 🎉