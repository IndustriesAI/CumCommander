import os
import secrets
import logging
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # API settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Video Platform API"
    
    # Database settings
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "postgresql://postgres:postgres@db:5432/videoplatform")
    
    # JWT authentication
    SECRET_KEY: str = os.environ.get("SECRET_KEY", secrets.token_hex(32))
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Redis settings
    REDIS_URL: str = os.environ.get("REDIS_URL", "redis://redis:6379/0")
    
    # StreamTape settings
    STREAMTAPE_LOGIN: str = os.environ.get("STREAMTAPE_LOGIN", "")
    STREAMTAPE_KEY: str = os.environ.get("STREAMTAPE_KEY", "")
    STREAMTAPE_BASE_URL: str = "https://api.streamtape.com"
    
    # Linkvertize settings
    LINKVERTIZE_API_KEY: str = os.environ.get("LINKVERTIZE_API_KEY", "")
    
    # OpenAI settings
    OPENAI_API_KEY: str = os.environ.get("OPENAI_API_KEY", "")
    
    # Social media settings
    TWITTER_API_KEY: str = os.environ.get("TWITTER_API_KEY", "")
    TWITTER_API_SECRET: str = os.environ.get("TWITTER_API_SECRET", "")
    TWITTER_ACCESS_TOKEN: str = os.environ.get("TWITTER_ACCESS_TOKEN", "")
    TWITTER_ACCESS_SECRET: str = os.environ.get("TWITTER_ACCESS_SECRET", "")
    
    # Telegram settings
    TELEGRAM_BOT_TOKEN: str = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID: str = os.environ.get("TELEGRAM_CHAT_ID", "")
    
    # Discord settings
    DISCORD_BOT_TOKEN: str = os.environ.get("DISCORD_BOT_TOKEN", "")
    DISCORD_CHANNEL_ID: str = os.environ.get("DISCORD_CHANNEL_ID", "")
    
    # Email settings
    SENDGRID_API_KEY: str = os.environ.get("SENDGRID_API_KEY", "")
    EMAIL_FROM: str = os.environ.get("EMAIL_FROM", "noreply@videoplatform.com")
    
    # Frontend URL
    FRONTEND_URL: str = os.environ.get("FRONTEND_URL", "http://localhost:3000")
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        env_prefix = ""

settings = Settings()