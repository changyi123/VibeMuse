#!/usr/bin/env python3

import json
import os
import sys
from pathlib import Path

class ConfigManager:
    def __init__(self, config_path="config.json"):
        self.config_path = config_path
        self.config = self.load_or_create_config()
    
    def load_config_silent(self):
        """静默加载配置，不进行交互式设置"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # 返回基础默认配置
            return {
                'speech_engine': 'whisper',
                'whisper_model': 'small',
                'language': 'zh',
                'output_mode': 'edit',
                'hotkey': 'ctrl+m',
                'enhance_mode': False,  # 桌面应用默认关闭增强
                'sample_rate': 16000,
                'channels': 1,
                'chunk_size': 1024
            }
    
    def load_or_create_config(self):
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                config = json.load(f)
                
            # 检查是否需要重新配置
            if self.needs_reconfigure(config):
                return self.interactive_setup(config)
            return config
        else:
            return self.interactive_setup()
    
    def needs_reconfigure(self, config):
        """检查配置是否有效"""
        # 检查是否启用了增强模式
        if not config.get('enhance_mode', True):
            return False  # 不需要增强，不检查API key
            
        # 检查API配置
        provider = config.get('ai_provider', '')
        if provider == 'anthropic':
            return config.get('anthropic_api_key', '') == 'YOUR_ANTHROPIC_API_KEY_HERE'
        elif provider == 'qwen':
            return not config.get('qwen_api_key', '')
        elif provider == 'gitee':
            return not config.get('gitee_api_key', '')
        return True
    
    def interactive_setup(self, existing_config=None):
        """交互式配置向导"""
        config = existing_config or {}
        
        print("\n" + "="*50)
        print("🎙️ VibeScribe 配置向导")
        print("="*50)
        
        # 1. 配置增强模式
        print("\n📝 文本增强设置")
        print("文本增强可以自动纠错并优化识别结果")
        enhance_choice = input("是否启用文本增强？(y/n) [默认: y]: ").strip().lower()
        config['enhance_mode'] = enhance_choice != 'n'
        
        if config['enhance_mode']:
            # 2. 检测已安装的AI服务，并智能推荐
            print("\n🤖 检测AI服务提供商...")
            
            # 检测已安装的服务
            available_services = []
            try:
                import openai
                available_services.append("gitee")
                print("✅ 检测到 Gitee AI 可用")
            except ImportError:
                pass
                
            try:
                import dashscope
                available_services.append("qwen")
                print("✅ 检测到 通义千问 可用")
            except ImportError:
                pass
                
            try:
                import anthropic
                available_services.append("anthropic")
                print("✅ 检测到 Claude 可用")
            except ImportError:
                pass
            
            if not available_services:
                print("⚠️ 未检测到任何AI服务依赖")
                print("您可以选择：")
                print("1. 现在安装 Gitee AI (推荐)")
                print("2. 现在安装 通义千问")
                print("3. 现在安装 Claude")
                print("4. 稍后手动安装")
                
                install_choice = input("\n请选择 (1-4) [默认: 4]: ").strip() or '4'
                if install_choice == '1':
                    os.system("pip3 install openai")
                    available_services.append("gitee")
                elif install_choice == '2':
                    os.system("pip3 install dashscope")
                    available_services.append("qwen")
                elif install_choice == '3':
                    os.system("pip3 install anthropic")
                    available_services.append("anthropic")
                else:
                    print("❌ 无AI服务可用，将禁用文本增强")
                    config['enhance_mode'] = False
                    config['ai_provider'] = 'none'
                    return config
            
            # 根据可用服务显示选项
            print("\n🤖 选择AI服务提供商：")
            options = []
            option_map = {}
            
            if "gitee" in available_services:
                options.append("1. Gitee AI (支持多种模型)")
                option_map['1'] = 'gitee'
            if "qwen" in available_services:
                options.append(f"{len(options)+1}. 通义千问 (Qwen/DashScope)")
                option_map[str(len(options))] = 'qwen'
            if "anthropic" in available_services:
                options.append(f"{len(options)+1}. Claude (Anthropic)")
                option_map[str(len(options))] = 'anthropic'
                
            for option in options:
                print(option)
            
            while True:
                choice = input(f"\n请选择 (1-{len(options)}): ").strip()
                if choice in option_map:
                    break
                print(f"❌ 无效选择，请输入 1-{len(options)}")
            
            provider = option_map[choice]
            config['ai_provider'] = provider
            
            if provider == 'gitee':
                print("\n配置 Gitee AI")
                print("获取API Key: https://ai.gitee.com/")
                api_key = input("API Key: ").strip()
                config['gitee_api_key'] = api_key
                
                # 选择模型
                print("\n选择模型：")
                print("1. DeepSeek-R1 (推理能力强)")
                print("2. DeepSeek-V3 (通用能力强)")
                print("3. Qwen2.5-72B (通义千问)")
                print("4. Yi-1.5-34B (零一万物)")
                print("5. GLM-4-9B (智谱清言)")
                
                model_choice = input("\n请选择 (1-5) [默认: 1]: ").strip() or '1'
                model_map = {
                    '1': 'DeepSeek-R1',
                    '2': 'DeepSeek-V3',
                    '3': 'Qwen2.5-72B-Instruct',
                    '4': 'Yi-1.5-34B-Chat',
                    '5': 'glm-4-9b-chat'
                }
                config['model'] = model_map.get(model_choice, 'DeepSeek-R1')
                print(f"已选择模型: {config['model']}")
                
            elif provider == 'qwen':
                print("\n配置通义千问")
                print("获取API Key: https://dashscope.console.aliyun.com/")
                api_key = input("API Key: ").strip()
                config['qwen_api_key'] = api_key
                config['model'] = 'qwen-turbo'
                
            elif provider == 'anthropic':
                print("\n配置 Claude")
                print("获取API Key: https://console.anthropic.com/")
                api_key = input("API Key: ").strip()
                config['anthropic_api_key'] = api_key
                config['model'] = 'claude-3-haiku-20240307'
        else:
            print("\n✅ 已禁用文本增强，将直接输出语音识别结果")
            config['ai_provider'] = 'none'
        
        # 3. 配置热键
        print("\n⌨️ 热键设置")
        print("支持的热键：")
        print("1. Command键 (cmd)")
        print("2. 右Command键 (cmd_r)")
        print("3. Control键 (ctrl)")
        print("4. 自定义字母键")
        
        hotkey_choice = input("\n选择热键 [默认: cmd]: ").strip().lower()
        if hotkey_choice in ['', 'cmd', 'command']:
            config['hotkey'] = 'cmd'
        elif hotkey_choice in ['cmd_r', 'rcmd', 'right cmd']:
            config['hotkey'] = 'cmd_r'
        elif hotkey_choice in ['ctrl', 'control']:
            config['hotkey'] = 'ctrl'
        elif len(hotkey_choice) == 1 and hotkey_choice.isalpha():
            config['hotkey'] = hotkey_choice
        else:
            config['hotkey'] = 'cmd'
            print("使用默认热键: Command")
        
        # 4. 语音引擎配置（简化，运行时选择）
        print("\n🎤 语音识别设置")
        print("语音识别引擎将在每次启动时选择")
        print("支持 Whisper (OpenAI) 和 Vosk 引擎")
        
        # 设置默认值，运行时会被覆盖
        config['speech_engine'] = 'whisper'  # 默认偏好
        config['whisper_model'] = 'small'
        config['language'] = 'zh'
        
        # 5. 其他配置
        config['sample_rate'] = 16000
        config['channels'] = 1
        config['chunk_size'] = 1024
        config['temperature'] = 0.3
        config['top_p'] = 0.8
        
        # 保存配置
        self.save_config(config)
        
        print("\n✅ 配置完成！")
        print(f"配置已保存到: {self.config_path}")
        print("\n当前配置：")
        print(f"- 文本增强: {'启用' if config['enhance_mode'] else '禁用'}")
        if config['enhance_mode']:
            print(f"- AI服务: {config['ai_provider']}")
        print(f"- 热键: {config['hotkey']}")
        print(f"- 语言: {'中文' if config['language'] == 'zh' else '英文'}")
        print("- 输出模式: 启动时选择")
        print("\n" + "="*50)
        
        return config
    
    def save_config(self, config):
        """保存配置到文件"""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
    
    def get(self, key, default=None):
        """获取配置项"""
        return self.config.get(key, default)
    
    def update(self, key, value):
        """更新配置项"""
        self.config[key] = value
        self.save_config(self.config)