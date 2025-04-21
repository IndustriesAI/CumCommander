"""
VibeStream - Configuration
FastAPI version
"""
import os
import secrets
import logging
from pydantic_settings import BaseSettings

class Config(BaseSettings):
    """Application configuration"""
    # Database
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "")
    
    # External APIs
    STREAMTAPE_LOGIN: str = os.environ.get("STREAMTAPE_LOGIN", "")
    STREAMTAPE_KEY: str = os.environ.get("STREAMTAPE_KEY", "")
    STREAMTAPE_BASE_URL: str = "https://api.streamtape.com"
    
    REDTUBE_BASE_URL: str = "https://api.redtube.com"
    
    # API settings
    REQUEST_DELAY: int = int(os.environ.get("REQUEST_DELAY", "2"))  # seconds between API calls
    MAX_VIDEOS_PER_RUN: int = int(os.environ.get("MAX_VIDEOS_PER_RUN", "10"))
    
    # Default categories
    DEFAULT_CATEGORIES: list = [
        "amateur", "asian", "blonde", "brunette", "ebony",
        "latina", "lesbian", "milf", "teen", "anal"
    ]
    
    # Auth
    SECRET_KEY: str = os.environ.get("SECRET_KEY", secrets.token_hex(16))
    
    # App settings
    DEBUG: bool = os.environ.get("DEBUG", "True").lower() == "true"
    
    # Logging
    LOG_FILE: str = "vibestream.log"
    LOG_LEVEL: int = getattr(logging, os.environ.get("LOG_LEVEL", "INFO"))
    
    class Config:
        env_file = ".env"
        
# Create config instance
config = Config()