# 🚀 VibeScribe 自动安装和更新系统

## 🎯 一键安装

**最简单的安装方法：**
```bash
./quick_install.sh
```

这会：
- ✅ 自动安装到Applications目录
- ✅ 注册URL Scheme (vibescribe://)
- ✅ 设置正确的权限
- ✅ 可选择开机自启动
- ✅ 可选择立即启动

## 🔧 高级安装选项

### 安装到用户Applications目录（推荐）
```bash
python3 vibescribe_installer.py install
```

### 安装到系统Applications目录
```bash
python3 vibescribe_installer.py install-system
```

### 查看安装状态
```bash
python3 vibescribe_installer.py status
```

### 启动应用
```bash
python3 vibescribe_installer.py launch
```

### 设置开机自启动
```bash
python3 vibescribe_installer.py autostart
```

### 取消开机自启动
```bash
python3 vibescribe_installer.py no-autostart
```

### 卸载程序
```bash
python3 vibescribe_installer.py uninstall
```

## 🔄 自动更新功能

### 检查更新
```bash
python3 auto_updater.py check
```

### 启动后台自动更新检查
```bash
python3 auto_updater.py start
```

### 查看更新设置
```bash
python3 auto_updater.py settings
```

## 📱 安装后的使用方式

### 启动方式（任选其一）：
1. **Launchpad** → 找到VibeScribe图标 → 点击
2. **Spotlight** → 搜索"VibeScribe" → 回车
3. **Applications文件夹** → 双击VibeScribe.app
4. **Dock** → 右键Applications → VibeScribe
5. **命令行** → `python3 vibescribe_installer.py launch`

### 使用方法：
1. 启动App（看到桌面控制窗口）
2. **按住 Ctrl+M** 开始录音
3. 说话（录音编辑器会弹出）
4. **松开按键** 停止录音
5. 等待语音识别和文本增强
6. 在编辑器中编辑文本
7. 选择"复制"或"自动输入"

## ⚙️ 高级功能

### URL Scheme支持
安装后可以通过URL启动：
```
vibescribe://record    # 直接开始录音
vibescribe://open      # 打开应用
```

### 开机自启动
```bash
# 启用
python3 vibescribe_installer.py autostart

# 禁用
python3 vibescribe_installer.py no-autostart
```

### 自动更新配置
可以配置：
- 检查更新频率
- 是否自动下载
- 是否自动安装
- 是否接收Beta版本

## 🛠️ 故障排除

### 如果热键不工作
1. 检查辅助功能权限：
   - 系统偏好设置 → 安全性与隐私 → 辅助功能
   - 确保VibeScribe.app已添加并勾选

2. 重启应用：
   ```bash
   python3 vibescribe_installer.py launch
   ```

### 如果找不到应用
```bash
# 检查安装状态
python3 vibescribe_installer.py status

# 重新安装
python3 vibescribe_installer.py install
```

### 完全重置
```bash
# 卸载
python3 vibescribe_installer.py uninstall

# 重新安装
./quick_install.sh
```

## 🎊 完美的Mac App体验

现在你拥有的是一个：
- ✅ **真正的原生macOS应用**
- ✅ **出现在Applications目录**
- ✅ **支持Launchpad和Spotlight**
- ✅ **完全支持热键功能**
- ✅ **自动安装和更新**
- ✅ **开机自启动支持**
- ✅ **URL Scheme支持**

**享受你的VibeScribe语音助手吧！** 🎙️✨