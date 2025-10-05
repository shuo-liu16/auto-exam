# config.py
"""
豆包自动答题脚本 - 配置文件
支持环境变量配置，优先使用环境变量，其次使用默认值
"""

import os
from typing import Optional
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # If python-dotenv is not available, continue without loading .env
    pass

def get_env_var(key: str, default: Optional[str] = None) -> Optional[str]:
    """获取环境变量"""
    return os.getenv(key, default)

def get_env_bool(key: str, default: bool = True) -> bool:
    """获取布尔型环境变量"""
    value = os.getenv(key, str(default)).lower()
    return value in ('true', '1', 'yes', 'on')

def get_env_int(key: str, default: int) -> int:
    """获取整型环境变量"""
    try:
        return int(os.getenv(key, str(default)))
    except (ValueError, TypeError):
        return default

# API配置 - 优先从环境变量读取
DOUBAO_API_KEY = get_env_var("DOUBAO_API_KEY", "")
DOUBAO_API_URL = get_env_var("DOUBAO_API_URL", "https://ark.cn-beijing.volces.com/api/v3")
DOUBAO_MODEL = get_env_var("DOUBAO_MODEL", "")
API_TIMEOUT = get_env_int("API_TIMEOUT", 30)
MAX_TOKENS = get_env_int("MAX_TOKENS", 150)

# 日志配置
ENABLE_LOGGING = get_env_bool("ENABLE_LOGGING", True)

# 默认登录信息（可选）
DEFAULT_USERNAME = get_env_var("DEFAULT_USERNAME")
DEFAULT_PASSWORD = get_env_var("DEFAULT_PASSWORD")

# 验证必要的配置
def validate_config():
    """验证配置是否完整"""
    if not DOUBAO_API_KEY or DOUBAO_API_KEY == "your_api_key_here":
        raise ValueError("请设置 DOUBAO_API_KEY 环境变量或在 .env 文件中配置")
    
    if not DOUBAO_MODEL or DOUBAO_MODEL == "your_model_id_here":
        raise ValueError("请设置 DOUBAO_MODEL 环境变量或在 .env 文件中配置")
    
    return True

# 自动验证配置
try:
    validate_config()
except ValueError as e:
    print(f"⚠️ 配置警告: {e}")
    print("请创建 .env 文件并配置必要的环境变量")