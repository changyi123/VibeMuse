# VibeScribe 简单使用指南

## 🚀 两种启动方式

### 1. 命令行启动 (推荐开发和测试)
```bash
./start.sh
```
- 直接在终端运行程序
- 可以看到实时日志输出
- 适合开发和调试

### 2. 安装到应用程序 (推荐日常使用)
```bash
./install.sh
```
- 将VibeScribe安装到Applications文件夹
- 可以从启动台点击图标启动
- 可以通过Spotlight搜索启动
- 像其他macOS应用一样使用

## 📋 使用前准备

1. **安装Python依赖**:
   ```bash
   pip3 install pynput pyperclip sounddevice numpy openai-whisper
   ```

2. **设置macOS权限**:
   - 系统偏好设置 → 安全性与隐私 → 隐私 → 麦克风 ✅
   - 系统偏好设置 → 安全性与隐私 → 隐私 → 辅助功能 ✅

3. **配置AI服务** (可选，用于文本增强):
   - 程序启动后点击"⚙️ 设置"进行配置
   - 支持通义千问、Gitee AI、Claude等

## 🎯 快速开始

1. **首次使用**: `./start.sh`
2. **配置热键和AI**: 点击设置按钮
3. **安装到系统**: `./install.sh`
4. **日常使用**: 从启动台启动VibeScribe

就这么简单！