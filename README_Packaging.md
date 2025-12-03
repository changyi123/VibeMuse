# 📦 VibeScribe 打包部署指南

## 🎯 支持平台

- 🍎 **macOS** - 原生 .app 应用程序包
- 🪟 **Windows** - 独立 .exe 可执行文件  
- 🐧 **Linux** - AppImage 或可执行文件

## 🚀 一键打包

### 跨平台自动打包
```bash
python3 build_universal.py
```

这个脚本会：
1. 自动检测当前平台
2. 安装所需依赖
3. 执行对应的打包流程
4. 创建完整的发布包

## 🍎 macOS 打包

### 构建 .app 应用
```bash
# 安装构建依赖
pip3 install py2app setuptools

# 构建应用程序包
python3 build_mac_app.py

# 安装到 Applications
./install_mac_app.sh
```

### 输出文件
- `dist/VibeScribe.app` - 应用程序包
- `install_mac_app.sh` - 安装脚本
- `icon.icns` - 应用图标

### 使用方式
1. 双击安装脚本或手动拖拽到 Applications
2. 首次运行需要授权：
   - 系统偏好设置 → 安全性与隐私 → 辅助功能
   - 允许 VibeScribe 控制您的电脑
   - 允许访问麦克风
3. 按 Ctrl+M 开始录音

## 🪟 Windows 打包

### 构建 .exe 文件
```bash
# 安装构建依赖
pip install PyInstaller

# 在 Windows 系统上运行
python build_windows_exe.py

# 或使用简单方法
python build_simple_exe.py
```

### 输出文件
- `dist/VibeScribe.exe` - 可执行文件
- `install_windows_exe.bat` - 安装脚本
- `icon.ico` - 应用图标

### 使用方式
1. 运行安装脚本或直接双击 .exe
2. 首次运行需要允许：
   - Windows 防火墙权限
   - 麦克风访问权限
3. 按 Ctrl+M 开始录音

## 🐧 Linux 打包

### 构建可执行文件
```bash
# 安装构建依赖
pip install PyInstaller

# 构建应用
python build_universal.py  # 在 Linux 上运行
```

### 输出文件
- `dist/VibeScribe` - 可执行文件
- `install_linux.sh` - 安装脚本

### 使用方式
1. 运行安装脚本: `./install_linux.sh`
2. 或直接运行: `./VibeScribe`
3. 确保有麦克风权限
4. 按 Ctrl+M 开始录音

## 🔧 构建文件说明

### 核心构建脚本
- `build_universal.py` - 跨平台一键打包
- `build_mac_app.py` - macOS 专用构建
- `build_windows_exe.py` - Windows 专用构建
- `build_simple_exe.py` - Windows 简化构建

### 配置文件
- `setup.py` - py2app 构建配置 (自动生成)
- `vibescribe_windows.spec` - PyInstaller 配置 (自动生成)
- `requirements.txt` - 依赖包列表

### 安装脚本
- `install_mac_app.sh` - macOS 安装器
- `install_windows_exe.bat` - Windows 安装器  
- `install_linux.sh` - Linux 安装器

## 📋 构建要求

### 系统要求
- **Python**: 3.8+
- **内存**: 推荐 4GB+ (Whisper 模型需要)
- **磁盘**: 约 2GB 空间 (包含模型)

### 平台特定要求

#### macOS
- macOS 10.14+
- Xcode Command Line Tools
- 可选: iconutil (创建 .icns 图标)

#### Windows  
- Windows 10+
- Visual C++ Redistributable
- 可选: Windows SDK

#### Linux
- Ubuntu 18.04+ / CentOS 7+
- 音频系统支持 (ALSA/PulseAudio)
- 桌面环境 (Gnome/KDE)

## 🏗️ 构建流程

### 1. 准备环境
```bash
# 克隆代码
git clone <repository-url>
cd VibeScribe

# 安装基础依赖
pip3 install -r requirements.txt
```

### 2. 执行构建
```bash
# 一键构建（推荐）
python3 build_universal.py

# 或平台特定构建
python3 build_mac_app.py      # macOS
python3 build_windows_exe.py  # Windows
```

### 3. 测试验证
```bash
# macOS
open /Applications/VibeScribe.app

# Windows
dist/VibeScribe.exe

# Linux
./dist/VibeScribe
```

## 🎉 发布包结构

构建完成后会生成 `release_<platform>` 目录:

```
release_macos/
├── VibeScribe.app/          # 应用程序包
├── install_mac_app.sh       # 安装脚本
├── README.md                # 使用说明
└── config.json             # 配置文件

release_windows/
├── VibeScribe.exe          # 可执行文件
├── install_windows_exe.bat # 安装脚本
├── README.md               # 使用说明
└── config.json            # 配置文件

release_linux/
├── VibeScribe              # 可执行文件
├── install_linux.sh       # 安装脚本
├── README.md               # 使用说明
└── config.json            # 配置文件
```

## ⚠️ 注意事项

### 权限问题
- **macOS**: 需要授权辅助功能和麦克风权限
- **Windows**: 可能被杀毒软件误报，需要添加信任
- **Linux**: 确保音频设备权限正确

### 依赖问题
- Whisper 模型首次使用会自动下载（约 244MB）
- 网络受限环境可能需要预下载模型
- 某些 Linux 发行版需要额外音频库

### 大小优化
- 使用 `--exclude-module` 排除不需要的模块
- 考虑使用更小的 Whisper 模型（tiny, base）
- Linux 可以考虑 AppImage 格式

## 🔍 故障排除

### 构建失败
```bash
# 清理构建缓存
rm -rf build/ dist/ *.spec

# 重新安装依赖
pip3 install --upgrade --force-reinstall -r requirements.txt

# 重新构建
python3 build_universal.py
```

### 运行问题
1. 检查系统权限设置
2. 确认麦克风设备可用
3. 查看错误日志
4. 尝试在终端中运行获得详细错误信息

### 性能优化
- 使用更小的 Whisper 模型
- 调整音频采样率和chunk大小
- 关闭文本增强功能（如果不需要）

---

**🎊 恭喜！现在您可以在各个平台上分发和使用 VibeScribe 了！**