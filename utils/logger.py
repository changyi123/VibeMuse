import logging
import sys
import os
from datetime import datetime

def setup_logger(name, enable_file_logging=True):
    """设置日志记录器
    
    Args:
        name: 日志记录器名称
        enable_file_logging: 是否启用文件日志记录
    """
    logger = logging.getLogger(name)
    
    # 避免重复添加处理器
    if logger.handlers:
        return logger
    
    logger.setLevel(logging.INFO)
    
    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件处理器（如果启用）
    if enable_file_logging:
        try:
            # 创建日志目录
            log_dir = os.path.expanduser("~/Library/Logs/VibeScribe") if sys.platform == "darwin" else os.path.expanduser("~/.vibescribe/logs")
            os.makedirs(log_dir, exist_ok=True)
            
            # 日志文件名包含日期
            today = datetime.now().strftime("%Y-%m-%d")
            log_file = os.path.join(log_dir, f"vibescribe_{today}.log")
            
            # 文件处理器
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
            
            # 记录日志文件位置
            logger.info(f"📝 日志文件: {log_file}")
            
        except Exception as e:
            logger.warning(f"⚠️ 无法创建日志文件: {e}")
    
    return logger

def get_log_file_path():
    """获取当前日志文件路径"""
    log_dir = os.path.expanduser("~/Library/Logs/VibeScribe") if sys.platform == "darwin" else os.path.expanduser("~/.vibescribe/logs")
    today = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(log_dir, f"vibescribe_{today}.log")