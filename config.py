"""
VibeStream - Configuration
"""
import os
import secrets
import logging

class Config:
    """Configuration class for the application"""
    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
    }
    
    # StreamTape API configuration
    STREAMTAPE_LOGIN = os.environ.get("STREAMTAPE_LOGIN", "")
    STREAMTAPE_KEY = os.environ.get("STREAMTAPE_KEY", "")
    STREAMTAPE_BASE_URL = "https://api.streamtape.com"
    
    # RedTube API configuration
    REDTUBE_BASE_URL = "https://api.redtube.com"
    
    # API request configuration
    REQUEST_DELAY = int(os.environ.get("REQUEST_DELAY", 2))  # seconds between API calls
    
    # Video processing configuration
    MAX_VIDEOS_PER_RUN = int(os.environ.get("MAX_VIDEOS_PER_RUN", 10))
    DEFAULT_CATEGORIES = [
        "amateur", "asian", "blonde", "brunette", "ebony",
        "latina", "lesbian", "milf", "teen", "anal"
    ]
    
    # Security configuration
    SECRET_KEY = os.environ.get("SECRET_KEY", secrets.token_hex(16))
    SESSION_TYPE = "filesystem"
    DEBUG = os.environ.get("DEBUG", "True").lower() == "true"
    
    # Logging configuration
    LOG_FILE = "vibestream.log"
    LOG_LEVEL = getattr(logging, os.environ.get("LOG_LEVEL", "INFO"))