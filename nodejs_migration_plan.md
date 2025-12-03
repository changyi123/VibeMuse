# VibeMuse Node.js 迁移方案

## 🎯 迁移策略

### 架构设计
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Node.js 前端    │    │  Python AI后端   │    │   系统集成      │
│  - 热键监听      │ -> │  - 语音识别      │ -> │  - 剪贴板操作    │
│  - GUI界面      │    │  - AI文本增强     │    │  - 自动输入      │
│  - 配置管理      │    │  - 模型加载      │    │  - 系统通知      │
│  - 跨平台兼容    │    │  - 音频处理      │    │                │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 分离的好处
1. **Node.js负责用户体验** - 界面、配置、热键
2. **Python负责AI计算** - 保留现有的Whisper等功能
3. **最佳平台兼容性** - 各自发挥优势

## 🚀 实施方案

### Phase 1: Node.js 核心框架
```bash
# 项目结构
vibemuse/
├── package.json
├── src/
│   ├── main.js              # Electron主进程
│   ├── renderer/            # 前端界面
│   ├── hotkey/             # 热键管理
│   ├── config/             # 配置管理
│   └── bridge/             # 与Python通信
├── python/                  # 现有Python代码
└── dist/                   # 打包输出
```

### Phase 2: 关键技术栈
- **Electron** - 跨平台桌面应用
- **robotjs** - 键盘鼠标控制
- **node-global-key-listener** - 全局热键
- **clipboard** - 剪贴板操作
- **child_process** - 调用Python后端

### Phase 3: 安装体验改善
```bash
# 用户只需要一条命令
npx vibemuse

# 或全局安装
npm install -g vibemuse
vibemuse
```

## 📦 实现细节

### 1. 热键管理 (Node.js)
```javascript
const { GlobalKeyboardListener } = require("node-global-key-listener");

class HotkeyManager {
    constructor() {
        this.listener = new GlobalKeyboardListener();
        this.isRecording = false;
    }
    
    setHotkey(keys) {
        this.listener.addListener((e, down) => {
            if (e.state === "DOWN" && this.matchesHotkey(e, keys)) {
                this.startRecording();
            } else if (e.state === "UP" && this.isRecording) {
                this.stopRecording();
            }
        });
    }
}
```

### 2. 系统集成 (Node.js)
```javascript
const robot = require("robotjs");
const clipboard = require("clipboardy");

class SystemIntegration {
    async pasteText(text) {
        clipboard.writeSync(text);
        robot.keyTap("v", process.platform === "darwin" ? "command" : "control");
    }
    
    showNotification(title, message) {
        new Notification(title, { body: message });
    }
}
```

### 3. AI后端通信 (Node.js -> Python)
```javascript
const { spawn } = require("child_process");

class AIBackend {
    async recognizeSpeech(audioFile) {
        return new Promise((resolve, reject) => {
            const python = spawn("python", ["ai/recognize.py", audioFile]);
            
            python.stdout.on("data", (data) => {
                resolve(JSON.parse(data.toString()));
            });
            
            python.stderr.on("data", (data) => {
                reject(new Error(data.toString()));
            });
        });
    }
}
```

## 🔄 迁移步骤

### 立即可行的方案：
1. **保留Python核心** - 语音识别和AI功能不变
2. **Node.js包装器** - 处理UI、热键、系统集成
3. **简化安装** - 用户只需安装Node.js

### 长期优化：
1. **WebAssembly** - 将Whisper编译为WASM
2. **云端API** - 语音识别API化
3. **纯前端** - 完全去掉Python依赖

## 💡 建议行动

### 现阶段（解决当前问题）：
1. 修复Python权限问题 ✅
2. 优化现有安装脚本 ✅
3. 验证核心功能稳定性

### 下阶段（技术升级）：
1. 创建Node.js原型
2. 实现热键和界面
3. 保持Python AI后端
4. 逐步迁移功能

### 最终目标：
- 一键安装：`npx vibemuse`
- 跨平台兼容：无权限问题
- 现代化界面：Web技术栈
- 简化维护：统一技术栈

## 🎯 现在就开始？

如果你想立即体验Node.js方案，我可以创建一个最小可行版本：
- Electron桌面应用
- 全局热键支持
- 调用现有Python后端
- 现代化配置界面

这样既保留了现有的AI功能，又获得了更好的用户体验。