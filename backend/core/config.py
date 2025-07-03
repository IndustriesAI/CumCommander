"""
Configuration settings for the VibeStream application
"""
import os
import secrets
import logging
from datetime import datetime

class Config:
    """Configuration class for the application"""
    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
    }
    
    # API keys and services
    STREAMTAPE_API_LOGIN = os.environ.get("STREAMTAPE_API_LOGIN", "abe20ff19b701d5f43d2")
    STREAMTAPE_API_KEY = os.environ.get("STREAMTAPE_API_KEY", "4DVGDe9aPeCKm8z")
    STREAMTAPE_BASE_URL = "https://api.streamtape.com"
    
    REDTUBE_BASE_URL = "https://api.redtube.com"
    
    # Rate limiting and request configuration
    REQUEST_DELAY = int(os.environ.get("REQUEST_DELAY", 2))  # seconds between API calls
    MAX_VIDEOS_PER_RUN = int(os.environ.get("MAX_VIDEOS_PER_RUN", 10))
    
    # Default categories to fetch
    DEFAULT_CATEGORIES = [
        "milf", "teen", "amateur", "blonde", "brunette", 
        "asian", "latina", "ebony", "anal", "lesbian"
    ]
    
    # Authentication and session settings
    SECRET_KEY = os.environ.get("SECRET_KEY", secrets.token_hex(16))
    SESSION_TYPE = "filesystem"
    DEBUG = os.environ.get("DEBUG", "True").lower() == "true"
    
    # Logging configuration
    LOG_FILE = "vibestream.log"
    LOG_LEVEL = getattr(logging, os.environ.get("LOG_LEVEL", "INFO"))
    
    # Demo/development mode - automatically makes all users admins
    DEMO_MODE = os.environ.get("DEMO_MODE", "False").lower() == "false"