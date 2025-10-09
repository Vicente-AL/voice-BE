from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    openai_api_key: str
    host: str = "0.0.0.0"
    port: int = 8000
    
    # OpenAI model configurations
    whisper_model: str = "whisper-1"
    gpt_model: str = "gpt-4-turbo-preview"
    tts_model: str = "tts-1-hd"  # tts-1 for faster, tts-1-hd for higher quality
    tts_voice: str = "alloy"  # alloy, echo, fable, onyx, nova, shimmer
    
    # Performance settings
    max_audio_size_mb: int = 25  # OpenAI limit
    request_timeout: int = 120
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance"""
    return Settings()
