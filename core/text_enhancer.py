from utils.logger import setup_logger

logger = setup_logger(__name__)

class TextEnhancer:
    def __init__(self, config):
        """
        初始化文本增强器
        支持多个AI服务提供商：Anthropic, Qwen, Ark
        """
        self.config = config
        self.enhance_mode = config.get('enhance_mode', True)
        
        if not self.enhance_mode:
            logger.info("Text enhancement disabled")
            return
            
        self.provider = config.get('ai_provider', 'none')
        self.model = config.get('model', '')
        
        # 根据提供商初始化相应的客户端
        if self.provider == 'anthropic':
            self._init_anthropic(config)
        elif self.provider == 'qwen':
            self._init_qwen(config)
        elif self.provider == 'gitee':
            self._init_gitee(config)
        elif self.provider == 'openai':
            self._init_openai_compatible(config)
        else:
            logger.warning(f"Unknown AI provider: {self.provider}")
            self.enhance_mode = False
    
    def _init_anthropic(self, config):
        """初始化Anthropic/Claude客户端"""
        try:
            import anthropic
            api_key = config.get('api_key', config.get('anthropic_api_key', ''))
            if not api_key or api_key == 'YOUR_ANTHROPIC_API_KEY_HERE':
                logger.error("Invalid Anthropic API key")
                self.enhance_mode = False
                return
            self.client = anthropic.Anthropic(api_key=api_key)
            self.system_prompt = """你是一个文本优化助手。请将用户的口语化或粗糙的文本输入改写成清晰、完整、连贯的书面语言，同时严格保持用户的原意。不要添加信息、推断或生成代码。只输出改进后的文本。"""
            logger.info("Anthropic client initialized")
            logger.info(f"📝 Anthropic 系统提示词: {self.system_prompt}")
        except ImportError:
            logger.error("anthropic package not installed. Run: pip install anthropic")
            self.enhance_mode = False
        except Exception as e:
            logger.error(f"Failed to initialize Anthropic: {e}")
            self.enhance_mode = False
    
    def _init_qwen(self, config):
        """初始化通义千问客户端"""
        try:
            from dashscope import Generation
            import dashscope
            api_key = config.get('api_key', config.get('qwen_api_key', ''))
            if not api_key:
                logger.error("Invalid Qwen API key")
                self.enhance_mode = False
                return
            dashscope.api_key = api_key
            self.qwen_client = Generation
            self.qwen_prompt_template = """整理以下文本，使其更加通顺和规范：

{text}

要求：
1. 去除口语化表达
2. 保持原意不变
3. 语法正确通顺
4. 只输出整理后的结果，不要有其他说明"""
            logger.info("Qwen client initialized")
            logger.info(f"📝 通义千问提示词模板: {self.qwen_prompt_template[:150]}...")
        except ImportError:
            logger.error("dashscope package not installed. Run: pip install dashscope")
            self.enhance_mode = False
        except Exception as e:
            logger.error(f"Failed to initialize Qwen: {e}")
            self.enhance_mode = False
    
    def _init_gitee(self, config):
        """初始化Gitee AI客户端"""
        try:
            from openai import OpenAI
            api_key = config.get('api_key', config.get('gitee_api_key', ''))
            if not api_key:
                logger.error("Invalid Gitee AI API key")
                self.enhance_mode = False
                return
            api_base = config.get('api_base', 'https://ai.gitee.com/v1')
            if not api_base:
                api_base = 'https://ai.gitee.com/v1'
            
            self.gitee_client = OpenAI(
                base_url=api_base,
                api_key=api_key,
                default_headers={"X-Failover-Enabled": "true"},
            )
            self.gitee_system_prompt = "你是一个文本优化助手。请将用户的口语化文本改写成清晰、规范的书面语言，严格保持原意。只输出改进后的文本，不要有任何额外说明。"
            logger.info("Gitee AI client initialized")
            logger.info(f"📝 Gitee AI 系统提示词: {self.gitee_system_prompt}")
        except ImportError:
            logger.error("openai package not installed. Run: pip install openai")
            self.enhance_mode = False
        except Exception as e:
            logger.error(f"Failed to initialize Gitee AI: {e}")
            self.enhance_mode = False
    
    def _init_openai_compatible(self, config):
        """初始化OpenAI兼容服务客户端"""
        try:
            from openai import OpenAI
            api_key = config.get('api_key', '')
            if not api_key:
                logger.error("Invalid API key for OpenAI-compatible service")
                self.enhance_mode = False
                return
            
            api_base = config.get('api_base', 'https://api.openai.com/v1')
            if not api_base:
                api_base = 'https://api.openai.com/v1'
            
            self.openai_client = OpenAI(
                base_url=api_base,
                api_key=api_key
            )
            self.openai_system_prompt = "你是一个文本优化助手。请将用户的口语化文本改写成清晰、规范的书面语言，严格保持原意。只输出改进后的文本，不要有任何额外说明。"
            logger.info(f"OpenAI-compatible client initialized (base_url: {api_base})")
            
        except ImportError:
            logger.error("openai package not installed. Run: pip install openai")
            self.enhance_mode = False
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI-compatible service: {e}")
            self.enhance_mode = False
    
    def enhance(self, text):
        """增强文本"""
        if not text or text.strip() == "":
            return text
            
        if not self.enhance_mode:
            logger.debug("Enhancement disabled, returning original text")
            return text
        
        try:
            logger.info(f"🚀 使用 {self.provider} ({self.model}) 增强文本...")
            logger.debug(f"📝 原始文本: {text}")
            
            if self.provider == 'anthropic':
                return self._enhance_anthropic(text)
            elif self.provider == 'qwen':
                return self._enhance_qwen(text)
            elif self.provider == 'gitee':
                return self._enhance_gitee(text)
            elif self.provider == 'openai':
                return self._enhance_openai_compatible(text)
            else:
                return text
                
        except Exception as e:
            logger.error(f"Text enhancement error: {e}")
            return text
    
    def _enhance_anthropic(self, text):
        """使用Anthropic增强文本"""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1000,
            temperature=0.3,
            system=self.system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": text
                }
            ]
        )
        enhanced_text = response.content[0].text
        logger.info(f"✅ 增强完成: {enhanced_text}")
        return enhanced_text
    
    def _enhance_qwen(self, text):
        """使用通义千问增强文本"""
        prompt = self.qwen_prompt_template.format(text=text)
        logger.debug(f"📝 通义千问完整提示词: {prompt}")

        response = self.qwen_client.call(
            model=self.model,
            messages=[{'role': 'user', 'content': prompt}],
            temperature=0.3,
            top_p=0.8,
            max_tokens=1000
        )
        
        if response.status_code == 200:
            enhanced_text = response.output.text.strip()
            # 防止模型输出过长的解释
            if len(enhanced_text) > len(text) * 3:
                logger.warning("⚠️ AI输出过长，返回原文本")
                return text
            logger.info(f"✅ 增强完成: {enhanced_text}")
            return enhanced_text
        else:
            logger.error(f"Qwen API error: {response.message}")
            return text
    
    def _enhance_gitee(self, text):
        """使用Gitee AI增强文本"""
        logger.debug(f"📝 Gitee AI 用户输入: {text}")
        logger.debug(f"📝 Gitee AI 系统提示词: {self.gitee_system_prompt}")

        try:
            response = self.gitee_client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": self.gitee_system_prompt
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],
                model=self.model,
                stream=False,
                max_tokens=1000,
                temperature=0.3,
                top_p=0.8,
                extra_body={
                    "top_k": 50,
                },
                frequency_penalty=0,
            )
            
            if response.choices and len(response.choices) > 0:
                enhanced_text = response.choices[0].message.content.strip()
                # 防止模型输出过长的解释
                if len(enhanced_text) > len(text) * 3:
                    logger.warning("⚠️ AI输出过长，返回原文本")
                    return text
                logger.info(f"✅ 增强完成: {enhanced_text}")
                return enhanced_text
            else:
                logger.error("Gitee AI returned empty response")
                return text
                
        except Exception as e:
            logger.error(f"Gitee AI enhancement error: {e}")
            return text
    
    def _enhance_openai_compatible(self, text):
        """使用OpenAI兼容服务增强文本"""
        try:
            temperature = self.config.get('temperature', 0.3)
            top_p = self.config.get('top_p', 0.8)
            
            response = self.openai_client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": self.openai_system_prompt
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],
                model=self.model,
                stream=False,
                max_tokens=1000,
                temperature=temperature,
                top_p=top_p,
                frequency_penalty=0,
            )
            
            if response.choices and len(response.choices) > 0:
                enhanced_text = response.choices[0].message.content.strip()
                # 防止模型输出过长的解释
                if len(enhanced_text) > len(text) * 3:
                    logger.warning("⚠️ AI输出过长，返回原文本")
                    return text
                logger.info(f"✅ 增强完成: {enhanced_text}")
                return enhanced_text
            else:
                logger.error("OpenAI-compatible service returned empty response")
                return text
                
        except Exception as e:
            logger.error(f"OpenAI-compatible enhancement error: {e}")
            return text