"""
Crux - Configuration Module
Provides all configuration for the Crux data aggregation framework
"""
import os
import secrets
import logging
from pydantic_settings import BaseSettings
from typing import List, Dict, Any, Optional


class CruxConfig(BaseSettings):
    """Configuration settings for Crux data framework"""
    
    # Database settings
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "")
    
    # StreamTape API settings
    STREAMTAPE_LOGIN: str = os.environ.get("STREAMTAPE_LOGIN", "")
    STREAMTAPE_KEY: str = os.environ.get("STREAMTAPE_KEY", "")
    STREAMTAPE_BASE_URL: str = "https://api.streamtape.com"
    
    # RedTube API settings
    REDTUBE_BASE_URL: str = "https://api.redtube.com"
    
    # Rate limiting
    REQUEST_DELAY: int = int(os.environ.get("REQUEST_DELAY", "2"))  # seconds between API calls
    MAX_VIDEOS_PER_RUN: int = int(os.environ.get("MAX_VIDEOS_PER_RUN", "10"))
    
    # Data processing settings
    CONTENT_ANALYSIS_ENABLED: bool = os.environ.get("CONTENT_ANALYSIS_ENABLED", "True").lower() == "true"
    USER_BEHAVIOR_ANALYSIS_ENABLED: bool = os.environ.get("USER_BEHAVIOR_ANALYSIS_ENABLED", "True").lower() == "true"
    
    # Scheduled task settings
    VIDEO_FETCH_INTERVAL_HOURS: int = int(os.environ.get("VIDEO_FETCH_INTERVAL_HOURS", "6"))
    VIDEO_PROCESSING_INTERVAL_HOURS: int = int(os.environ.get("VIDEO_PROCESSING_INTERVAL_HOURS", "1"))
    ANALYTICS_INTERVAL_HOURS: int = int(os.environ.get("ANALYTICS_INTERVAL_HOURS", "24"))
    
    # Security
    SECRET_KEY: str = os.environ.get("SECRET_KEY", secrets.token_hex(16))
    
    # Logging
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")
    LOG_FILE: str = "crux.log"
    
    # Default categories to fetch
    DEFAULT_CATEGORIES: List[str] = [
        "amateur", "asian", "blonde", "brunette", "ebony",
        "latina", "lesbian", "milf", "teen", "anal"
    ]
    
    # Monetization settings
    MONETIZATION_ENABLED: bool = os.environ.get("MONETIZATION_ENABLED", "True").lower() == "true"
    GEO_TARGETING_ENABLED: bool = os.environ.get("GEO_TARGETING_ENABLED", "True").lower() == "true"
    
    # Content settings
    CONTENT_QUALITY_THRESHOLD: float = float(os.environ.get("CONTENT_QUALITY_THRESHOLD", "0.6"))
    
    class Config:
        env_file = ".env"


# Initialize config
crux_config = CruxConfig()

# Configure logging
log_level = getattr(logging, crux_config.LOG_LEVEL)
logging.basicConfig(
    level=log_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename=crux_config.LOG_FILE,
    filemode='a'
)

# Also log to console
console = logging.StreamHandler()
console.setLevel(log_level)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console.setFormatter(formatter)
logging.getLogger('').addHandler(console)

# Create logger
logger = logging.getLogger('crux')