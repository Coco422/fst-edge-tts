"""
配置文件
"""
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""
    
    # 服务配置
    app_name: str = "Edge-TTS Service"
    app_version: str = "1.0.0"
    host: str = "0.0.0.0"
    port: int = 8000
    
    # 目录配置
    cache_dir: Path = Path("./cache")
    
    # TTS 默认配置
    default_voice: str = "zh-CN-XiaoxiaoNeural"
    default_rate: str = "+0%"
    default_volume: str = "+0%"
    default_pitch: str = "+0Hz"
    
    # 缓存配置
    enable_cache: bool = True
    max_cache_size_mb: int = 1000  # 最大缓存大小（MB）
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
