#!/bin/bash

# VibeScribe 命令行启动脚本
# 快速启动VibeScribe桌面版

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 显示欢迎信息
show_banner() {
    echo ""
    echo "╔════════════════════════════════════════╗"
    echo "║       🎙️  VibeScribe v2.0.0 🎙️        ║"
    echo "║    智能语音转文字输入工具              ║"
    echo "╚════════════════════════════════════════╝"
    echo ""
}

# 检查Python
check_python() {
    print_info "检查 Python 环境..."
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
        print_success "Python $PYTHON_VERSION 已安装"
        return 0
    else
        print_error "Python3 未安装"
        print_info "请先安装 Python 3.8 或更高版本"
        exit 1
    fi
}

# 检查并安装Python依赖
check_dependencies() {
    print_info "检查 Python 依赖..."
    
    # 核心依赖列表
    CORE_DEPS=("pynput" "pyperclip" "sounddevice" "numpy" "scipy")
    MISSING_DEPS=()
    
    for dep in "${CORE_DEPS[@]}"; do
        if ! python3 -c "import $dep" 2>/dev/null; then
            MISSING_DEPS+=("$dep")
        fi
    done
    
    # 单独检查tkinter (通常是内置的)
    if ! python3 -c "import tkinter" 2>/dev/null; then
        print_warning "tkinter 未安装，编辑模式将无法使用"
        echo "请安装 tkinter："
        if [[ "$OSTYPE" == "darwin"* ]]; then
            echo "- macOS: 通常内置在Python中"
        else
            echo "- Ubuntu/Debian: sudo apt-get install python3-tk"
            echo "- CentOS/RHEL: sudo yum install tkinter"
        fi
    else
        print_success "tkinter 已可用 (支持编辑模式)"
    fi
    
    if [ ${#MISSING_DEPS[@]} -eq 0 ]; then
        print_success "所有核心依赖已安装"
        return 0
    fi
    
    print_warning "缺少依赖: ${MISSING_DEPS[*]}"
    echo ""
    echo "是否自动安装缺失的依赖？"
    read -p "选择 (y/n) [默认: y]: " install_choice
    
    if [[ "$install_choice" != "n" ]]; then
        print_info "安装核心依赖..."
        
        # macOS特殊处理
        if [[ "$OSTYPE" == "darwin"* ]]; then
            # 检查并安装portaudio (pyaudio依赖)
            if ! brew list portaudio &>/dev/null; then
                print_info "安装 portaudio (pyaudio 依赖)..."
                print_warning "这可能需要几分钟，请耐心等待..."
                
                # 禁用Homebrew自动更新以加快速度
                export HOMEBREW_NO_AUTO_UPDATE=1
                
                # 尝试安装，如果失败提供备选方案
                if ! brew install portaudio; then
                    print_error "通过 Homebrew 安装 portaudio 失败"
                    print_info "请尝试以下备选方案："
                    echo "1. 手动安装: brew install portaudio"
                    echo "2. 或者跳过 pyaudio，使用 sounddevice（已安装）"
                    echo ""
                    read -p "是否继续安装其他依赖？(y/n) [默认: y]: " continue_choice
                    if [[ "$continue_choice" == "n" ]]; then
                        exit 1
                    fi
                fi
            else
                print_success "portaudio 已安装"
            fi
        fi
        
        # 安装Python包
        print_info "更新 pip..."
        pip3 install --upgrade pip --quiet
        
        print_info "安装核心依赖包..."
        pip3 install pynput pyperclip sounddevice numpy scipy --quiet
        
        print_info "安装语音识别引擎..."
        echo "💡 推荐安装 Whisper (OpenAI)，准确率更高"
        echo "1. 只安装 Whisper (推荐)"
        echo "2. 只安装 Vosk (传统)"
        echo "3. 两个都安装 (灵活选择)"
        
        read -p "请选择 (1-3) [默认: 1]: " speech_choice
        speech_choice=${speech_choice:-1}
        
        case "$speech_choice" in
            1)
                print_info "安装 OpenAI Whisper..."
                pip3 install openai-whisper --quiet
                print_success "✅ Whisper 安装完成，启动时可选择模型大小"
                ;;
            2)
                print_info "安装 Vosk..."
                pip3 install vosk --quiet
                print_success "✅ Vosk 安装完成，需要下载语音模型"
                ;;
            3)
                print_info "安装 Whisper 和 Vosk..."
                pip3 install openai-whisper vosk --quiet
                print_success "✅ 两个语音引擎安装完成，启动时可自由选择"
                ;;
        esac
        
        # macOS额外依赖
        if [[ "$OSTYPE" == "darwin"* ]]; then
            print_info "安装 macOS 系统依赖..."
            pip3 install pyobjc-framework-Quartz pyobjc-framework-ApplicationServices --quiet
        fi
        
        print_success "核心依赖安装完成"
    else
        print_error "请手动安装依赖后重试"
        exit 1
    fi
}

# 检查AI服务依赖
check_ai_dependencies() {
    # 如果已有配置文件，检查对应的AI服务依赖
    if [ -f "config.json" ]; then
        AI_PROVIDER=$(python3 -c "import json; print(json.load(open('config.json')).get('ai_provider', ''))" 2>/dev/null || echo "")
        
        case "$AI_PROVIDER" in
            "gitee")
                if ! python3 -c "import openai" 2>/dev/null; then
                    print_warning "检测到使用 Gitee AI，但未安装 openai 包"
                    print_info "安装 openai..."
                    pip3 install openai
                    print_success "openai 包安装完成"
                fi
                ;;
            "qwen")
                if ! python3 -c "import dashscope" 2>/dev/null; then
                    print_warning "检测到使用通义千问，但未安装 dashscope 包"
                    print_info "安装 dashscope..."
                    pip3 install dashscope
                    print_success "dashscope 包安装完成"
                fi
                ;;
            "anthropic")
                if ! python3 -c "import anthropic" 2>/dev/null; then
                    print_warning "检测到使用 Claude，但未安装 anthropic 包"
                    print_info "安装 anthropic..."
                    pip3 install anthropic
                    print_success "anthropic 包安装完成"
                fi
                ;;
        esac
    else
        # 首次运行，检测已有AI服务依赖
        print_info "检测 AI 服务依赖..."
        
        HAS_OPENAI=false
        HAS_DASHSCOPE=false
        HAS_ANTHROPIC=false
        
        if python3 -c "import openai" 2>/dev/null; then
            HAS_OPENAI=true
            print_success "检测到 openai 包 (Gitee AI)"
        fi
        
        if python3 -c "import dashscope" 2>/dev/null; then
            HAS_DASHSCOPE=true
            print_success "检测到 dashscope 包 (通义千问)"
        fi
        
        if python3 -c "import anthropic" 2>/dev/null; then
            HAS_ANTHROPIC=true
            print_success "检测到 anthropic 包 (Claude)"
        fi
        
        # 如果没有任何AI服务，询问是否安装
        if [ "$HAS_OPENAI" = false ] && [ "$HAS_DASHSCOPE" = false ] && [ "$HAS_ANTHROPIC" = false ]; then
            echo ""
            print_warning "未检测到任何 AI 服务依赖"
            echo "是否现在安装一个AI服务？（也可以稍后手动安装）"
            echo "1. Gitee AI (推荐，免费额度多)"
            echo "2. 通义千问"
            echo "3. Claude (Anthropic)"
            echo "4. 跳过（稍后配置）"
            
            read -p "请选择 (1-4) [默认: 4]: " ai_choice
            ai_choice=${ai_choice:-4}
            
            case "$ai_choice" in
                1)
                    pip3 install openai --quiet
                    print_success "Gitee AI 依赖安装完成"
                    ;;
                2)
                    pip3 install dashscope --quiet
                    print_success "通义千问依赖安装完成"
                    ;;
                3)
                    pip3 install anthropic --quiet
                    print_success "Claude 依赖安装完成"
                    ;;
                4)
                    print_info "跳过 AI 服务依赖安装"
                    print_info "程序将在配置时提示安装所需依赖"
                    ;;
            esac
        else
            print_success "AI 服务依赖检测完成"
        fi
    fi
}

# 检查并下载Vosk模型
check_models() {
    print_info "检查语音识别模型..."
    
    # 检查中文模型
    if [ -d "./models/vosk-model-small-cn-0.22" ]; then
        print_success "中文语音模型已安装"
        return 0
    fi
    
    # 检查英文模型
    if [ -d "./models/vosk-model-small-en-us-0.15" ]; then
        print_success "英文语音模型已安装"
        return 0
    fi
    
    # 需要下载模型
    print_warning "未找到语音识别模型"
    echo ""
    echo "选择要下载的语音模型："
    echo "1. 中文模型 (推荐普通话使用)"
    echo "2. 英文模型"
    echo "3. 中英文模型都下载"
    
    read -p "请选择 (1-3) [默认: 1]: " model_choice
    model_choice=${model_choice:-1}
    
    mkdir -p models
    cd models
    
    case "$model_choice" in
        1)
            print_info "下载中文模型 (83MB)..."
            if command -v wget &> /dev/null; then
                wget -q --show-progress https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip
            else
                curl -L -O https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip
            fi
            unzip -q vosk-model-small-cn-0.22.zip
            rm vosk-model-small-cn-0.22.zip
            print_success "中文模型下载完成"
            ;;
        2)
            print_info "下载英文模型 (40MB)..."
            if command -v wget &> /dev/null; then
                wget -q --show-progress https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
            else
                curl -L -O https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
            fi
            unzip -q vosk-model-small-en-us-0.15.zip
            rm vosk-model-small-en-us-0.15.zip
            print_success "英文模型下载完成"
            ;;
        3)
            # 下载中文模型
            print_info "下载中文模型 (83MB)..."
            if command -v wget &> /dev/null; then
                wget -q --show-progress https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip
            else
                curl -L -O https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip
            fi
            unzip -q vosk-model-small-cn-0.22.zip
            rm vosk-model-small-cn-0.22.zip
            print_success "中文模型下载完成"
            
            # 下载英文模型
            print_info "下载英文模型 (40MB)..."
            if command -v wget &> /dev/null; then
                wget -q --show-progress https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
            else
                curl -L -O https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
            fi
            unzip -q vosk-model-small-en-us-0.15.zip
            rm vosk-model-small-en-us-0.15.zip
            print_success "英文模型下载完成"
            ;;
    esac
    
    cd ..
}

# 检查macOS权限
check_macos_permissions() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        print_info "检查 macOS 权限设置..."
        echo ""
        echo "⚠️  请确保已授予以下权限："
        echo "1. 麦克风权限：系统偏好设置 > 安全性与隐私 > 隐私 > 麦克风"
        echo "2. 辅助功能权限：系统偏好设置 > 安全性与隐私 > 隐私 > 辅助功能"
        echo ""
        echo "请确认已设置好权限，按回车继续..."
        read
    fi
}

# 运行主程序
run_program() {
    print_info "启动 VibeScribe..."
    echo ""
    
    # 检查是否有正在运行的实例
    if pgrep -f "python.*main.py" > /dev/null; then
        print_warning "VibeScribe 已经在运行中"
        echo "是否要停止现有实例并重新启动？"
        read -p "选择 (y/n) [默认: n]: " restart_choice
        
        if [[ "$restart_choice" == "y" ]]; then
            pkill -f "python.*main.py"
            sleep 1
        else
            exit 0
        fi
    fi
    
    # 运行程序
    python3 main.py
}

# 显示帮助信息
show_help() {
    echo "用法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  --help, -h        显示帮助信息"
    echo "  --install         只安装依赖和模型，不运行程序"
    echo "  --reset-config    重置配置文件"
    echo "  --update-deps     更新所有依赖到最新版本"
    echo ""
    echo "Python程序选项 (可通过 python3 main.py 直接使用):"
    echo "  --engine [whisper|vosk]       直接指定语音引擎"
    echo "  --output-mode [direct|edit]   输出模式: direct=直接粘贴, edit=编辑模式"
    echo "  --whisper-model [tiny|base|small|medium|large]  Whisper模型大小"
    echo "  --language [zh|en|auto]       识别语言"
    echo "  --quick                       快速启动模式"
    echo ""
    echo "示例:"
    echo "  $0                            # 正常启动(选择引擎和输出模式)"
    echo "  python3 main.py --quick       # 快速启动，使用默认设置"
    echo "  python3 main.py --engine whisper --output-mode edit  # 指定引擎和编辑模式"
    echo ""
    echo "默认行为: 检查环境并运行程序"
}

# 主流程
main() {
    # 处理命令行参数
    case "${1:-}" in
        --help|-h)
            show_help
            exit 0
            ;;
        --install)
            show_banner
            check_python
            check_dependencies
            check_ai_dependencies
            check_models
            print_success "安装完成！运行 './vibescribe.sh' 启动程序"
            exit 0
            ;;
        --reset-config)
            if [ -f "config.json" ]; then
                rm config.json
                print_success "配置文件已重置，下次运行将重新配置"
            else
                print_info "配置文件不存在"
            fi
            exit 0
            ;;
        --update-deps)
            print_info "更新所有依赖..."
            pip3 install --upgrade vosk pyaudio pynput pyperclip sounddevice numpy
            pip3 install --upgrade openai dashscope anthropic
            if [[ "$OSTYPE" == "darwin"* ]]; then
                pip3 install --upgrade pyobjc-framework-Quartz pyobjc-framework-ApplicationServices
            fi
            print_success "依赖更新完成"
            exit 0
            ;;
    esac
    
    # 正常启动流程
    show_banner
    check_python
    check_dependencies
    check_ai_dependencies
    check_models
    check_macos_permissions
    run_program
}

# 错误处理
trap 'print_error "发生错误，退出程序"; exit 1' ERR

# 运行主函数
main "$@"