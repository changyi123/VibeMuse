# Changelog

All notable changes to VibeScribe will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] - 2024-12-03

### Added
- 🎙️ **Whisper Support**: Added OpenAI Whisper engine with multiple model sizes (tiny, base, small, medium, large)
- 🖥️ **Desktop GUI**: Complete Tkinter-based configuration interface with model management
- 📦 **Model Management**: Download, verify, and manage speech recognition models
- 🔧 **Lazy Loading**: App starts instantly without forcing model downloads
- 🌍 **Multi-language**: Support for Chinese and English recognition
- ⚙️ **Advanced Settings**: Configurable output modes, model selection, and AI providers
- 🛡️ **Model Verification**: SHA256 checksum validation for downloaded models
- 📱 **macOS App**: py2app packaging with proper bundle structure
- 🔄 **Configuration Management**: Persistent settings with JSON configuration
- 🎯 **Hotkey Support**: Global Ctrl+M recording hotkey
- 📋 **Smart Output**: Direct paste or edit mode with text enhancement

### Enhanced
- 🚀 **Performance**: Optimized startup time with on-demand model loading
- 🎨 **UI/UX**: Scrollable settings window with proper button sizing
- 📊 **Progress Tracking**: Real-time download progress for models
- 🔒 **Error Handling**: Robust error handling with user-friendly messages
- 📝 **Text Enhancement**: AI-powered text improvement with multiple providers

### Technical
- **Speech Engines**: Whisper (primary), Vosk (legacy)
- **AI Providers**: Gitee AI, Qwen, Claude/Anthropic
- **Platforms**: macOS (primary), cross-platform Python support
- **Dependencies**: Minimal core dependencies with optional AI packages

## [1.0.0] - 2024-11-XX

### Added
- 🎤 **Core Functionality**: Voice-to-text conversion using Vosk
- 🔄 **Text Processing**: AI-powered text enhancement
- 📋 **Clipboard Integration**: Automatic text pasting
- ⌨️ **Keyboard Control**: Global hotkey support
- 🌐 **Multi-platform**: Windows, macOS, Linux support
- 🎯 **Multiple Output Modes**: Direct paste and edit modes

### Initial Features
- Vosk speech recognition engine
- Basic AI text enhancement
- Configuration management
- Cross-platform compatibility
- Simple command-line interface

---

## Release Notes

### v2.0.0 - Major Feature Release

This release represents a significant evolution of VibeScribe with the addition of Whisper support, a complete desktop GUI, and advanced model management capabilities.

**Key Highlights:**
- **Whisper Integration**: State-of-the-art speech recognition with multiple model sizes
- **Desktop Application**: User-friendly GUI for all settings and model management  
- **Instant Startup**: No more forced model downloads on launch
- **macOS Native App**: Proper app bundle for seamless macOS integration

**Breaking Changes:**
- Configuration format updated (automatic migration included)
- Command-line interface enhanced with new options
- Model directory structure changed for better organization

**Migration Guide:**
- Existing users: Configuration will auto-migrate on first launch
- Models: Previous Vosk models remain compatible
- Settings: All previous settings preserved in new format

**Known Issues:**
- macOS app requires manual permission setup for microphone and accessibility
- Large Whisper models (medium/large) require significant memory

---

## Development History

**Development Timeline:**
- **2024-11**: Initial development and core features
- **2024-12**: Major rewrite with Whisper support and desktop GUI
- **Future**: Planned features include custom model support, cloud sync, and mobile apps

**Contributors:**
- Core development and architecture design
- Community feedback and testing
- Open source preparation and documentation

For detailed commit history, see the [GitHub repository](https://github.com/username/VibeScribe).