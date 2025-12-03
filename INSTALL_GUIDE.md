# 📱 VibeScribe安装指南

## 🎯 让App出现在应用程序列表中

### 方法1：拖拽安装（推荐）
1. 打开Finder
2. 导航到 `/Users/joe/Documents/ai/VibeScribe/`
3. 找到 `VibeScribe_Native.app`
4. **将它拖拽到 `/Applications/` 目录**
5. 重命名为 `VibeScribe.app`（如果需要）

### 方法2：使用命令行
```bash
# 复制到系统Applications目录（需要管理员权限）
sudo cp -R VibeScribe_Native.app /Applications/VibeScribe.app

# 或者复制到用户Applications目录（无需管理员权限）
cp -R VibeScribe_Native.app ~/Applications/VibeScribe.app
```

### 方法3：创建别名/快捷方式
1. 右键点击 `VibeScribe_Native.app`
2. 选择"制作替身"
3. 将替身拖拽到 `/Applications/` 目录
4. 重命名替身为 `VibeScribe`

## ✅ 安装完成后

你就可以：
- 🔍 **在Spotlight中搜索"VibeScribe"**
- 🚀 **在Launchpad中找到VibeScribe图标**
- 📁 **在Applications文件夹中看到VibeScribe**
- ⌘ **在Dock中添加到常用应用**

## 🎮 使用方法
1. 双击启动VibeScribe
2. 看到桌面窗口后，按住 **Ctrl+M** 开始录音
3. 说话
4. 松开按键停止录音
5. 在弹出的编辑器中编辑文本并选择操作

## 🔧 如果遇到权限问题
第一次启动时，macOS可能会要求权限：
1. **系统偏好设置** → **安全性与隐私** → **辅助功能**
2. 添加VibeScribe.app并勾选授权
3. 允许麦克风访问权限

## 🎉 享受使用！
现在VibeScribe就是一个完全的原生macOS应用了！