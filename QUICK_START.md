# VibeScribe 快速开始指南

## 🎯 新用户3步走

### 1️⃣ 下载代码
```bash
git clone https://gitee.com/your-username/VibeScribe.git
cd VibeScribe
```

### 2️⃣ 一键启动  
```bash
./start.sh
```
启动脚本会自动安装依赖并启动程序！

### 3️⃣ 开始使用
- 按 **Ctrl+M** 开始录音
- 松开按键自动转文字并输入

## 🛠️ 环境要求

**基础要求：**
- ✅ Python 3.8+ 
- ✅ macOS/Windows/Linux

**会自动安装：**
- 🔧 pynput, pyperclip, sounddevice, numpy
- 🤖 openai-whisper (语音识别)
- 💬 AI服务包 (可选)

## ⚙️ 首次配置

程序启动后：

1. **设置热键** - 默认 Ctrl+M，可自定义
2. **选择语音引擎** - 推荐 Whisper
3. **配置AI服务** (可选) - 用于文本增强：
   - 通义千问 (推荐)
   - Gitee AI
   - Claude

## 🔐 macOS权限设置

**必需权限：**
- 麦克风权限：系统偏好设置 → 安全性与隐私 → 隐私 → 麦克风
- 辅助功能：系统偏好设置 → 安全性与隐私 → 隐私 → 辅助功能

## 📱 安装到系统 (可选)

```bash
./install.sh
```

安装后可以：
- 从启动台启动 VibeScribe
- 通过 Spotlight 搜索启动
- 像其他macOS应用一样使用

## 🚀 就这么简单！

下载 → 运行 `./start.sh` → 开始使用

首次运行会自动处理所有设置，无需手动安装依赖！