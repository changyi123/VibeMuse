from utils.logger import setup_logger

logger = setup_logger(__name__)

class TextEnhancer:
    def __init__(self, config):
        """
        初始化文本增强器
        支持两个AI服务提供商：通义千问(Qwen)、DeepSeek
        """
        self.config = config
        self.enhance_mode = config.get('enhance_mode', True)
        
        if not self.enhance_mode:
            logger.info("文本增强功能已禁用")
            return
            
        self.provider = config.get('ai_provider', 'none')
        self.model = config.get('model', '')
        
        # 根据提供商初始化相应的客户端
        if self.provider == 'qwen':
            self._init_qwen(config)
        elif self.provider == 'deepseek':
            self._init_deepseek(config)
        elif self.provider == 'none':
            logger.info("AI增强功能已禁用")
            self.enhance_mode = False
        else:
            logger.warning(f"未知的AI服务商: {self.provider}")
            self.enhance_mode = False
    
    def _init_qwen(self, config):
        """初始化通义千问客户端"""
        try:
            # 支持两种方式：dashscope或OpenAI兼容接口
            api_base = config.get('api_base', '')
            
            if api_base and 'dashscope.aliyuncs.com' in api_base:
                # 使用OpenAI兼容接口
                from openai import OpenAI
                api_key = config.get('api_key', '')
                
                if not api_key:
                    logger.error("通义千问 API key未设置")
                    self.enhance_mode = False
                    return
                
                self.client = OpenAI(
                    api_key=api_key,
                    base_url=api_base
                )
                self.client_type = 'openai'
                
                logger.info("通义千问客户端初始化成功 (OpenAI兼容接口)")
                logger.info(f"📝 API地址: {api_base}")
                
            else:
                # 使用原生dashscope
                from dashscope import Generation
                import dashscope
                
                api_key = config.get('api_key', '')
                if not api_key:
                    logger.error("通义千问 API key未设置")
                    self.enhance_mode = False
                    return
                
                dashscope.api_key = api_key
                self.qwen_client = Generation
                self.client_type = 'dashscope'
                
                logger.info("通义千问客户端初始化成功 (DashScope)")
            
            self.system_prompt = """你是一个文本优化助手。请将用户的口语化或粗糙的文本输入改写成清晰、完整、连贯的书面语言，同时严格保持用户的原意。不要添加信息、推断或生成代码。只输出改进后的文本。"""
            
        except ImportError as e:
            logger.error(f"缺少依赖包: {e}")
            logger.error("请运行: pip install dashscope 或 pip install openai")
            self.enhance_mode = False
        except Exception as e:
            logger.error(f"通义千问初始化失败: {e}")
            self.enhance_mode = False
    
    def _init_deepseek(self, config):
        """初始化DeepSeek客户端"""
        try:
            from openai import OpenAI
            api_key = config.get('api_key', '')
            api_base = config.get('api_base', 'https://api.deepseek.com')
            
            if not api_key:
                logger.error("DeepSeek API key未设置")
                self.enhance_mode = False
                return
            
            self.client = OpenAI(
                api_key=api_key,
                base_url=api_base
            )
            self.client_type = 'openai'
            
            self.system_prompt = """你是一个文本优化助手。请将用户的口语化或粗糙的文本输入改写成清晰、完整、连贯的书面语言，同时严格保持用户的原意。不要添加信息、推断或生成代码。只输出改进后的文本。"""
            
            logger.info("DeepSeek客户端初始化成功")
            logger.info(f"📝 API地址: {api_base}")
            
        except ImportError:
            logger.error("openai包未安装，请运行: pip install openai")
            self.enhance_mode = False
        except Exception as e:
            logger.error(f"DeepSeek初始化失败: {e}")
            self.enhance_mode = False
    
    def enhance(self, text):
        """增强文本"""
        if not text or text.strip() == "":
            return text
            
        if not self.enhance_mode:
            logger.debug("文本增强功能已禁用，返回原文")
            return text
        
        try:
            logger.info(f"🚀 使用 {self.provider} ({self.model}) 增强文本...")
            logger.debug(f"📝 原始文本: {text}")
            
            if self.provider == 'qwen':
                return self._enhance_qwen(text)
            elif self.provider == 'deepseek':
                return self._enhance_deepseek(text)
            else:
                logger.warning(f"不支持的服务商: {self.provider}")
                return text
                
        except Exception as e:
            logger.error(f"文本增强失败: {e}")
            return text
    
    def _enhance_qwen(self, text):
        """使用通义千问增强文本"""
        try:
            if hasattr(self, 'client_type') and self.client_type == 'openai':
                # OpenAI兼容接口
                response = self.client.chat.completions.create(
                    model=self.model or 'qwen-turbo',
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": text}
                    ],
                    temperature=self.config.get('temperature', 0.3),
                    top_p=self.config.get('top_p', 0.8),
                    max_tokens=1000
                )
                enhanced_text = response.choices[0].message.content.strip()
                
            else:
                # DashScope原生接口
                response = self.qwen_client.call(
                    model=self.model or 'qwen-turbo',
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": text}
                    ],
                    temperature=self.config.get('temperature', 0.3),
                    top_p=self.config.get('top_p', 0.8),
                    result_format='message'
                )
                
                if response.status_code == 200:
                    enhanced_text = response.output.choices[0].message.content.strip()
                else:
                    logger.error(f"通义千问API错误: {response.message}")
                    return text
            
            logger.debug(f"✨ 增强后文本: {enhanced_text}")
            logger.info(f"✅ 文本增强完成 (原文 {len(text)} 字符 → 优化后 {len(enhanced_text)} 字符)")
            
            return enhanced_text
            
        except Exception as e:
            logger.error(f"通义千问增强失败: {e}")
            return text
    
    def _enhance_deepseek(self, text):
        """使用DeepSeek增强文本"""
        try:
            response = self.client.chat.completions.create(
                model=self.model or 'deepseek-chat',
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": text}
                ],
                temperature=self.config.get('temperature', 0.3),
                top_p=self.config.get('top_p', 0.8),
                max_tokens=1000
            )
            
            enhanced_text = response.choices[0].message.content.strip()
            
            logger.debug(f"✨ 增强后文本: {enhanced_text}")
            logger.info(f"✅ 文本增强完成 (原文 {len(text)} 字符 → 优化后 {len(enhanced_text)} 字符)")
            
            return enhanced_text
            
        except Exception as e:
            logger.error(f"DeepSeek增强失败: {e}")
            return text