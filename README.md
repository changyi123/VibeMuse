# VibeScribe 🎙️

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey)](#)

**智能语音转文字输入工具** - 支持实时语音识别和AI文本增强，让语音输入变得简单高效。

## 🚀 一键启动

获取代码后，两行命令即可完成安装和启动：

```bash
git clone https://gitee.com/your-username/VibeScribe.git
cd VibeScribe && ./start.sh
```

**启动脚本会自动：**
- ✅ 检查Python环境 (需要Python 3.8+)
- ✅ 自动安装所需依赖包
- ✅ 提醒设置macOS权限
- ✅ 启动桌面版程序

**首次启动时：**
- 🎯 程序会引导你配置热键和AI服务
- 🤖 可选择Whisper语音识别引擎
- 📝 可配置通义千问/Gitee AI等文本增强

启动后按 **Ctrl+M** 开始录音，松开自动转文字并输入！

### 📱 安装到程序栏 (可选)

```bash
./install.sh
```
将VibeScribe安装到应用程序文件夹，之后可从启动台直接启动。

## ✨ 核心特性

- 🎤 **热键录音** - Ctrl+M 触发，实时录制
- 🤖 **双引擎识别** - Whisper(高精度) + Vosk(轻量级)
- 🌍 **中英双语** - 自动识别中文/英文语音
- 📝 **AI增强** - 支持通义千问、Gitee AI文本优化
- 🖥️ **桌面应用** - 图形界面，模型管理，配置简单
- 📋 **直接输入** - 处理后文本自动输入当前应用

## 🏗️ 技术架构

### 依赖技术栈

**语音识别引擎：**
- **OpenAI Whisper** - 高精度离线语音识别
- **Vosk** - 轻量级多语言语音识别

**AI文本增强：**
- **通义千问 (DashScope)** - 阿里云大语言模型
- **Gitee AI** - 国产AI平台，支持多模型
- **Claude (Anthropic)** - 高质量文本处理

**核心框架：**
- **Python 3.8+** - 主开发语言
- **Tkinter** - 桌面GUI界面
- **SoundDevice** - 音频录制
- **PyAutoGUI** - 自动输入控制

### 架构设计

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   🎤 音频录制    │ -> │  🧠 语音识别     │ -> │  ✨ 文本增强     │
│  audio_recorder │    │ speech_recognizer│    │  text_enhancer  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
          │                        │                        │
          v                        v                        v
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  ⌨️ 键盘控制     │    │  ⚙️ 配置管理     │    │  📋 文本输入     │
│keyboard_controller│    │ config_manager  │    │ 自动粘贴到光标位置│
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

**数据流：**
1. **热键触发** → 开始录音
2. **音频采集** → 实时音频数据
3. **语音识别** → 转换为文字
4. **AI增强** → 优化语法和表达（可选）
5. **自动输入** → 输入到当前应用

## 📖 使用说明

### 基础使用

1. **启动程序** - 运行 `python3 vibescribe_desktop.py`
2. **录音** - 按住 `Ctrl+M` 开始录音
3. **转换** - 松开按键，自动识别并处理
4. **输入** - 处理后的文本自动输入到光标位置

### 配置选项

程序提供图形化配置界面，支持：

- **语音引擎选择** - Whisper (高精度) 或 Vosk (快速)
- **模型大小** - tiny/base/small/medium/large
- **输出模式** - 直接输入 或 编辑窗口
- **AI增强** - 开启/关闭文本优化
- **快捷键设置** - 自定义录音热键

### AI服务配置

支持多个国内AI服务，首次使用时程序会引导配置：

| 服务 | 特点 | 获取方式 |
|------|------|----------|
| **通义千问** | 阿里云服务，稳定可靠 | [dashscope.console.aliyun.com](https://dashscope.console.aliyun.com/) |
| **Gitee AI** | 国产平台，免费额度多 | [ai.gitee.com](https://ai.gitee.com/) |
| **本地模式** | 纯语音识别，无AI增强 | 无需配置 |

## 📁 项目结构

```
VibeScribe/
├── core/                      # 核心功能模块
│   ├── audio_recorder.py     # 音频录制
│   ├── speech_recognizer.py  # 语音识别引擎
│   ├── text_enhancer.py      # AI文本增强
│   ├── keyboard_controller.py # 键盘控制
│   └── config_manager.py     # 配置管理
├── utils/                     # 工具函数
├── models/                    # 语音模型存储（自动下载）
├── vibescribe_desktop.py     # 🖥️ 桌面应用主程序
├── vibescribe.sh             # 🚀 一键启动脚本
└── requirements.txt          # 依赖列表
```

## 📝 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [OpenAI Whisper](https://github.com/openai/whisper) - 语音识别技术
- [Vosk](https://alphacephei.com/vosk/) - 离线语音识别
- [通义千问](https://www.aliyun.com/) - AI文本处理
- [Gitee AI](https://ai.gitee.com/) - AI服务平台

---

**如有问题或建议，欢迎提交 [Issue](https://gitee.com/your-username/VibeScribe/issues) 💬**