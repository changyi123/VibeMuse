# VibeMuse 网络问题解决指南

## 🚨 常见问题：模型下载失败

### 问题现象
- 首次使用时提示"网络错误"
- Whisper模型下载失败
- 程序卡在"正在下载模型..."

### 🛠️ 解决方案

#### 方案1: 使用增强下载器（推荐）
```bash
# 检查模型状态
python3 check_whisper_models.py

# 下载推荐模型（tiny + small）
python3 model_downloader.py recommended

# 下载特定模型
python3 model_downloader.py download small
```

#### 方案2: 离线安装
```bash
# 创建离线安装包（在网络好的环境中）
python3 model_downloader.py offline

# 在目标机器上安装
python3 whisper_offline_models/install_models.py
```

#### 方案3: 手动下载
如果自动下载仍然失败，可以手动下载模型文件：

1. **下载地址**：
   - small模型 (244MB，推荐): [官方链接](https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17411a391d/small.pt)
   - tiny模型 (39MB，测试用): [官方链接](https://openaipublic.azureedge.net/main/whisper/models/39ecf51c32ac6fd3c85b2c2feff23d6b49b1b50d0d7e5f8088b30ba1e19a0f7f/tiny.pt)

2. **保存位置**：
   ```bash
   # macOS/Linux
   ~/.cache/whisper/small.pt
   ~/.cache/whisper/tiny.pt
   
   # Windows
   C:\Users\{用户名}\.cache\whisper\small.pt
   C:\Users\{用户名}\.cache\whisper\tiny.pt
   ```

3. **创建目录并复制文件**：
   ```bash
   # macOS/Linux
   mkdir -p ~/.cache/whisper
   # 将下载的文件复制到该目录
   
   # Windows
   mkdir %USERPROFILE%\.cache\whisper
   # 将下载的文件复制到该目录
   ```

### 🌐 网络优化建议

#### 1. 使用代理
```bash
# 设置HTTP代理
export http_proxy=http://proxy-server:port
export https_proxy=http://proxy-server:port

# 或使用socks代理
export http_proxy=socks5://127.0.0.1:1080
export https_proxy=socks5://127.0.0.1:1080
```

#### 2. 修改DNS
```bash
# 使用公共DNS
8.8.8.8 (Google)
1.1.1.1 (Cloudflare)
223.5.5.5 (阿里云)
```

#### 3. 重试机制
程序已内置重试机制，会自动尝试多个下载源：
- 官方Azure CDN
- GitHub镜像
- 其他镜像源

### 📊 模型选择建议

| 模型 | 大小 | 速度 | 准确率 | 适用场景 |
|------|------|------|--------|----------|
| tiny | 39MB | 最快 | 较低 | 测试、低配置设备 |
| base | 74MB | 快 | 中等 | 轻量使用 |
| **small** | **244MB** | **适中** | **高** | **推荐日常使用** |
| medium | 769MB | 慢 | 很高 | 高质量要求 |
| large | 1550MB | 最慢 | 最高 | 专业用途 |

### 🔧 故障排查步骤

1. **检查网络连接**：
   ```bash
   # 测试网络连通性
   curl -I https://openaipublic.azureedge.net
   ```

2. **检查磁盘空间**：
   ```bash
   # 确保有足够空间（至少500MB）
   df -h ~/.cache
   ```

3. **检查权限**：
   ```bash
   # 确保缓存目录可写
   ls -la ~/.cache/whisper
   ```

4. **清理缓存**：
   ```bash
   # 清理损坏的下载
   rm -rf ~/.cache/whisper/*.tmp
   ```

5. **重新下载**：
   ```bash
   # 强制重新下载
   python3 model_downloader.py download small --force
   ```

### 📱 企业网络环境

如果在企业网络环境中：

1. **联系IT部门**：
   - 请求开放 `openaipublic.azureedge.net` 域名
   - 或提供代理服务器信息

2. **使用离线包**：
   - 在外部网络下载离线包
   - 通过U盘等方式传输到内网

3. **内网镜像**：
   - 企业可搭建内网模型镜像
   - 修改下载脚本指向内网地址

### 🆘 仍然无法解决？

1. **查看详细日志**：
   ```bash
   # 启用详细模式
   python3 model_downloader.py download small --verbose
   ```

2. **提交问题报告**：
   - 包含错误信息
   - 网络环境描述
   - 操作系统版本

3. **联系技术支持**：
   - GitHub Issues
   - 技术交流群

### ✅ 验证安装

下载完成后，验证模型是否正常：

```bash
# 检查模型文件
python3 check_whisper_models.py

# 测试语音识别
python3 vibemuse_desktop.py
# 按 Ctrl+M 录音测试
```

---

💡 **小贴士**: 首次安装建议先下载 `tiny` 模型进行测试，确认功能正常后再下载 `small` 模型用于日常使用。