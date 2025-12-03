# VibeMuse 模型下载简化指南

## 🎯 快速开始

只需要运行一个命令：

```bash
# 自动下载并启动
./start.sh
```

程序会自动：
- ✅ 检查模型是否已下载
- ✅ 使用 Gitee 国内源下载 small 模型
- ✅ 下载完成后启动程序

## 📦 可用模型

我们提供两个经过优化的模型：

| 模型 | 大小 | 说明 | 推荐度 |
|------|------|------|--------|
| **small** | ~244MB | **推荐日常使用** | **⭐⭐⭐⭐⭐** |
| base | ~142MB | 基础使用，速度更快 | ⭐⭐⭐⭐ |

## 🔧 手动下载

如果需要手动下载模型：

```bash
# 下载推荐模型（默认）
python3 model_downloader_gitee_direct.py

# 下载 small 模型
python3 model_downloader_gitee_direct.py small

# 下载 base 模型  
python3 model_downloader_gitee_direct.py base

# 下载两个模型
python3 model_downloader_gitee_direct.py both

# 查看状态
python3 model_downloader_gitee_direct.py list
```

## ✅ 优势

1. **国内源**：使用 Gitee LFS，下载速度快
2. **稳定可靠**：直连链接，无需多个镜像尝试
3. **简单易用**：只提供必要的两个模型
4. **自动集成**：与启动脚本完美整合

## 🚨 故障排除

### 问题1: 下载失败
```bash
# 重新运行即可
python3 model_downloader_gitee_direct.py
```

### 问题2: 网络连接错误
- 检查网络连接
- 确保可以访问 gitee.com

### 问题3: 磁盘空间不足
```bash
# 检查空间（需要至少2GB）
df -h ~/.cache
```

## 📁 文件位置

下载的模型保存在：
- **macOS/Linux**: `~/.cache/whisper/`
- **Windows**: `C:\Users\{用户名}\.cache\whisper\`

## 🎮 完整流程

1. **克隆项目**：
   ```bash
   git clone <项目地址>
   cd VibeMuse
   ```

2. **一键启动**：
   ```bash
   ./start.sh  # macOS/Linux
   # 或
   start_windows.bat  # Windows
   ```

3. **开始使用**：
   - 按住 Ctrl+M 录音
   - 松开按键完成识别

就这么简单！🎉