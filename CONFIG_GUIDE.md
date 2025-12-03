# VibeScribe 配置指南

## 配置文件说明

程序首次运行时会自动创建 `config.json` 配置文件。您也可以参考 `config.example.json` 示例文件进行手动配置。

## 配置选项详解

所有配置项都在 `config.json` 文件中，以下是支持的配置项和可选值：

### 基础设置

| 配置项 | 可选值 | 默认值 | 说明 |
|--------|--------|--------|------|
| `enhance_mode` | `true` / `false` | `true` | 是否启用AI文本增强 |
| `output_mode` | `"direct"` / `"edit"` | `"direct"` | 输出模式：直接输入 或 编辑窗口 |
| `language` | `"zh"` / `"en"` / `"auto"` | `"auto"` | 识别语言：中文/英文/自动检测 |

### 语音识别引擎

| 配置项 | 可选值 | 说明 |
|--------|--------|------|
| `speech_engine` | `"whisper"` / `"vosk"` | 语音识别引擎 |
| `whisper_model` | `"tiny"` / `"base"` / `"small"` / `"medium"` / `"large"` | Whisper模型大小 |
| `vosk_model_path` | `"./models/vosk-model-small-cn-0.22"` / `"./models/vosk-model-small-en-us-0.15"` | Vosk模型路径 |

**Whisper模型对比：**
- `"tiny"` - 最快，准确率低 (~39MB)
- `"base"` - 平衡选择 (~74MB) 
- `"small"` - 推荐日常使用 (~244MB)
- `"medium"` - 高准确率 (~769MB)
- `"large"` - 最高准确率 (~1550MB)

### AI服务配置

| 配置项 | 类型 | 说明 |
|--------|------|------|
| `ai_provider` | string | AI服务商选择 |
| `api_key` | string | 通用API密钥 |
| `api_base` | string | 自定义API端点（可选）|
| `model` | string | AI模型名称 |

### 支持的AI服务商

#### 通义千问 (`ai_provider: "qwen"`)
- **API Key获取**: https://dashscope.console.aliyun.com/
- **api_base**: 留空（使用默认）
- **支持模型**:
  - `"qwen-turbo"` - 快速响应（推荐）
  - `"qwen-plus"` - 平衡性能  
  - `"qwen-max"` - 最高质量

```json
{
  "ai_provider": "qwen",
  "api_key": "sk-your-qwen-api-key",
  "api_base": "",
  "model": "qwen-turbo"
}
```

#### Gitee AI (`ai_provider: "gitee"`)
- **API Key获取**: https://ai.gitee.com/
- **api_base**: `"https://ai.gitee.com/v1"`
- **支持模型**:
  - `"DeepSeek-R1"` - 推荐，响应快
  - `"Qwen2.5-7B-Instruct"` - 高质量
  - `"Yi-1.5-9B-Chat"` - 平衡选择
  - `"glm-4-flash"` - 超快响应

```json
{
  "ai_provider": "gitee",
  "api_key": "your-gitee-api-key",
  "api_base": "https://ai.gitee.com/v1",
  "model": "DeepSeek-R1"
}
```

#### Claude (`ai_provider: "anthropic"`)
- **API Key获取**: https://console.anthropic.com/
- **api_base**: 留空（使用默认）
- **支持模型**:
  - `"claude-3-haiku-20240307"` - 快速经济
  - `"claude-3-5-sonnet-20241022"` - 高质量

```json
{
  "ai_provider": "anthropic",
  "api_key": "sk-ant-your-anthropic-key",
  "api_base": "",
  "model": "claude-3-haiku-20240307"
}
```

#### OpenAI兼容服务商 (`ai_provider: "openai"`)
支持所有OpenAI API兼容的服务，如：
- **DeepSeek**: https://api.deepseek.com
- **Moonshot**: https://api.moonshot.cn  
- **智谱AI**: https://open.bigmodel.cn
- **硅基流动**: https://api.siliconflow.cn
- **本地部署**: Ollama、LM Studio等

```json
{
  "ai_provider": "openai",
  "api_key": "your-compatible-api-key",
  "api_base": "https://api.deepseek.com/v1",
  "model": "deepseek-chat"
}
```

#### 无增强模式 (`ai_provider: "none"`)
- **说明**: 仅使用语音识别，不进行AI文本增强
- **配置**: 无需API Key

```json
{
  "ai_provider": "none",
  "api_key": "",
  "api_base": "",
  "model": ""
}
```

### 快捷键设置

| 配置项 | 示例值 | 说明 |
|--------|--------|------|
| `hotkey` | 见下方 | 录音热键组合 |

**热键可选值：**
- **组合键**: `"ctrl+m"`, `"ctrl+e"`, `"alt+m"`, `"cmd+m"`, `"ctrl+j"`, `"alt+r"` 等
- **单键**: `"f12"`, `"f11"`, `"f10"`, `"cmd_r"`, `"f1"` 到 `"f12"` 等
- **自定义**: 任意字母+修饰键组合，如 `"ctrl+k"`, `"alt+t"` 等

### 音频设置

| 配置项 | 可选值 | 默认值 | 说明 |
|--------|--------|--------|------|
| `sample_rate` | `16000` / `22050` / `44100` / `48000` | `16000` | 音频采样率 (Hz) |
| `channels` | `1` / `2` | `1` | 声道数：1=单声道，2=立体声 |
| `chunk_size` | `512` / `1024` / `2048` / `4096` | `1024` | 音频块大小 |

### AI模型参数

| 配置项 | 可选值 | 默认值 | 说明 |
|--------|--------|--------|------|
| `temperature` | `0.1` ~ `1.0` | `0.3` | 创造性参数：越低越保守，越高越创新 |
| `top_p` | `0.1` ~ `1.0` | `0.8` | 多样性参数：控制词汇选择范围 |

**推荐参数组合：**
- **保守输出**: `temperature: 0.1, top_p: 0.7`
- **标准输出**: `temperature: 0.3, top_p: 0.8` (默认)
- **创意输出**: `temperature: 0.7, top_p: 0.9`

### AI服务配置

#### 通义千问 (推荐)
```json
{
  "ai_provider": "qwen",
  "qwen_api_key": "sk-your-qwen-api-key-here",
  "qwen_model": "qwen-turbo"
}
```

**可用模型:**
- `qwen-turbo` - 快速响应
- `qwen-plus` - 平衡性能  
- `qwen-max` - 最高质量

**获取API Key:** https://dashscope.console.aliyun.com/

#### Gitee AI (免费额度多)
```json
{
  "ai_provider": "gitee", 
  "gitee_api_key": "your-gitee-api-key-here",
  "gitee_model": "DeepSeek-R1"
}
```

**可用模型:**
- `DeepSeek-R1` - 推荐，响应快
- `Qwen2.5-7B-Instruct` - 高质量
- `Yi-1.5-9B-Chat` - 平衡选择
- `glm-4-flash` - 超快响应

**获取API Key:** https://ai.gitee.com/

#### Claude (Anthropic)
```json
{
  "ai_provider": "anthropic",
  "anthropic_api_key": "sk-ant-your-api-key-here", 
  "anthropic_model": "claude-3-haiku-20240307"
}
```

**可用模型:**
- `claude-3-haiku-20240307` - 快速经济
- `claude-3-5-sonnet-20241022` - 高质量

**获取API Key:** https://console.anthropic.com/

#### 无AI增强
```json
{
  "ai_provider": "none",
  "enhance_mode": false
}
```

### 高级设置

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `sample_rate` | number | `16000` | 音频采样率 (Hz) |
| `chunk_size` | number | `1024` | 音频块大小 |

## 配置文件位置

- **主配置**: `./config.json` (程序运行时自动创建)
- **示例配置**: `./config.example.json` (参考模板)
- **个人配置**: 避免提交到版本控制，已在 `.gitignore` 中排除

## 快速配置

### 1. 复制示例配置
```bash
cp config.example.json config.json
```

### 2. 编辑配置
```bash
# 使用您喜欢的编辑器
nano config.json
# 或
vim config.json
```

### 3. 重置配置
```bash
# 删除现有配置，重新运行程序将引导配置
rm config.json
python3 vibescribe_desktop.py
```

## 常见配置组合

### 快速启动 (推荐新手)
```json
{
  "enhance_mode": false,
  "speech_engine": "whisper", 
  "whisper_model": "small",
  "hotkey": "ctrl+m",
  "language": "zh",
  "output_mode": "direct"
}
```

### 高质量配置
```json
{
  "enhance_mode": true,
  "ai_provider": "qwen",
  "speech_engine": "whisper",
  "whisper_model": "medium", 
  "hotkey": "ctrl+m",
  "language": "zh",
  "output_mode": "edit"
}
```

### 轻量级配置
```json
{
  "enhance_mode": false,
  "speech_engine": "vosk",
  "vosk_model_path": "./models/vosk-model-small-cn-0.22",
  "hotkey": "f12",
  "language": "zh",
  "output_mode": "direct"
}
```

## 故障排除

### 配置无效
- 检查JSON语法是否正确
- 确保API Key格式正确
- 验证文件路径是否存在

### 重新配置
```bash
# 方法1: 删除配置文件
rm config.json

# 方法2: 使用脚本参数
./vibescribe.sh --reset-config
```