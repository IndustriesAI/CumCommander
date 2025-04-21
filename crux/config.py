"""
Crux - Configuration Module
Contains all configuration values for the Crux framework
"""
import os
import secrets
import logging
from typing import List
from pydantic_settings import BaseSettings


class CruxConfig(BaseSettings):
    """Crux framework configuration"""
    
    # Database
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "")
    
    # API Credentials
    STREAMTAPE_LOGIN: str = os.environ.get("STREAMTAPE_LOGIN", "")
    STREAMTAPE_KEY: str = os.environ.get("STREAMTAPE_KEY", "")
    STREAMTAPE_BASE_URL: str = "https://api.streamtape.com"
    
    REDTUBE_BASE_URL: str = "https://api.redtube.com"
    
    # Request Settings
    REQUEST_DELAY: int = int(os.environ.get("REQUEST_DELAY", "2"))  # seconds between API calls
    MAX_VIDEOS_PER_RUN: int = int(os.environ.get("MAX_VIDEOS_PER_RUN", "10"))
    
    # Default Categories
    DEFAULT_CATEGORIES: List[str] = [
        "amateur", "asian", "blonde", "brunette", "ebony",
        "latina", "lesbian", "milf", "teen", "anal"
    ]
    
    # Task Intervals
    VIDEO_FETCH_INTERVAL_HOURS: int = int(os.environ.get("VIDEO_FETCH_INTERVAL_HOURS", "6"))
    VIDEO_PROCESSING_INTERVAL_HOURS: int = int(os.environ.get("VIDEO_PROCESSING_INTERVAL_HOURS", "1"))
    ANALYTICS_INTERVAL_HOURS: int = int(os.environ.get("ANALYTICS_INTERVAL_HOURS", "24"))
    
    # Logging
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")
    
    # App settings
    DEBUG: bool = os.environ.get("DEBUG", "True").lower() == "true"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create and configure logger
def configure_logging():
    """Configure logging for the Crux framework"""
    log_level = getattr(logging, CruxConfig().LOG_LEVEL)
    
    # Create logger
    logger = logging.getLogger('crux')
    logger.setLevel(log_level)
    
    # Create console handler and set level
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Add formatter to console handler
    console_handler.setFormatter(formatter)
    
    # Add console handler to logger
    logger.addHandler(console_handler)
    
    return logger


# Initialize config and logger
crux_config = CruxConfig()
logger = configure_logging()