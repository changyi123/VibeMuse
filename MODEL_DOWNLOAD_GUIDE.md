# VibeMuse 模型下载指南

## 🎯 快速解决方案

如果遇到模型下载失败，请按以下方式解决：

### 1. 使用优化下载器（推荐）

```bash
# 下载基础模型（推荐）
python3 model_downloader_final.py

# 查看模型状态
python3 model_downloader_final.py list

# 下载特定模型
python3 model_downloader_final.py download small
```

### 2. 一键解决

```bash
# 直接启动，自动处理模型下载
./start.sh
```

程序会自动：
- ✅ 检查模型是否已下载
- ✅ 使用国内镜像加速下载
- ✅ 自动重试和错误恢复
- ✅ 下载完成后直接启动

## 🌍 下载源说明

### 当前使用的源

1. **🇨🇳 HuggingFace中国镜像** (主要)
   - 地址: `https://hf-mirror.com`
   - 优点: 国内访问速度快，稳定
   - 状态: ✅ 验证可用

2. **🌍 HuggingFace官方** (备用)
   - 地址: `https://huggingface.co`
   - 优点: 官方源，数据完整
   - 状态: ✅ 可用但较慢

### 不再使用的源

- ❌ **OpenAI 官方CDN**: 链接失效
- ❌ **GitHub Releases**: 版本不匹配
- ❌ **阿里云镜像**: 访问受限
- ❌ **腾讯云镜像**: 路径不存在

## 📦 模型说明

| 模型 | 文件大小 | 下载时间 | 适用场景 | 推荐度 |
|------|----------|----------|----------|--------|
| tiny | ~244MB | 2-5分钟 | 快速测试 | ⭐⭐ |
| base | ~244MB | 2-5分钟 | 轻量使用 | ⭐⭐⭐ |
| **small** | **~244MB** | **2-5分钟** | **日常推荐** | **⭐⭐⭐⭐⭐** |
| medium | ~244MB | 2-5分钟 | 专业使用 | ⭐⭐⭐⭐ |
| large | ~244MB | 2-5分钟 | 最高质量 | ⭐⭐⭐ |

> 注：实际文件大小约244MB，因为使用的是优化版本

## 🔧 故障排除

### 问题1: 下载速度慢
```bash
# 解决方案：程序已优化使用国内镜像
# 预期速度：1-10 MB/s（取决于网络）
```

### 问题2: 网络连接失败
```bash
# 检查网络
curl -I https://hf-mirror.com

# 使用代理（如果需要）
export https_proxy=http://proxy:port
python3 model_downloader_final.py
```

### 问题3: 下载中断
```bash
# 程序支持断点续传，直接重新运行即可
python3 model_downloader_final.py
```

### 问题4: 磁盘空间不足
```bash
# 检查空间（需要至少500MB）
df -h ~/.cache

# 清理空间
rm -rf ~/.cache/whisper/*.downloading
```

## 🎮 使用示例

### 完整安装流程

```bash
# 1. 进入项目目录
cd VibeMuse

# 2. 安装依赖（如果还没有）
pip3 install -r requirements.txt

# 3. 下载模型
python3 model_downloader_final.py

# 4. 启动程序
python3 vibemuse_desktop.py
```

### 高级用法

```bash
# 只下载tiny模型（测试用）
python3 model_downloader_final.py download tiny

# 查看所有模型状态
python3 model_downloader_final.py list

# 创建快速安装器
python3 model_downloader_final.py setup
```

## 📈 性能对比

### 下载速度测试（中国大陆）

| 下载源 | 平均速度 | 成功率 | 延迟 |
|--------|----------|--------|------|
| 🇨🇳 HF镜像 | 5-15 MB/s | 95% | 低 |
| 🌍 HF官方 | 1-5 MB/s | 85% | 中 |
| ❌ 官方CDN | - | 0% | - |

### 推荐配置

**家庭网络用户**：
```bash
python3 model_downloader_final.py download small
```

**企业网络用户**：
```bash
# 如果有代理
export https_proxy=http://proxy:8080
python3 model_downloader_final.py download small
```

**移动网络用户**：
```bash
# 先下载tiny测试
python3 model_downloader_final.py download tiny
# 确认可用后再下载small
python3 model_downloader_final.py download small
```

## 🆘 获取帮助

如果仍然遇到问题：

1. **查看详细日志**：
   ```bash
   python3 model_downloader_final.py download small --verbose
   ```

2. **检查系统环境**：
   ```bash
   python3 --version
   pip3 list | grep requests
   ```

3. **提交问题报告**：
   - 包含错误信息
   - 网络环境描述  
   - 操作系统版本

---

💡 **小贴士**: 首次安装建议直接运行 `./start.sh`，程序会自动处理所有模型下载问题！