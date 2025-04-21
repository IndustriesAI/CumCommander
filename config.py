import os
import secrets
import logging

class Config:
    """Configuration class for the application"""
    
    # Streamtape API credentials
    STREAMTAPE_API_LOGIN = os.environ.get("STREAMTAPE_API_LOGIN", "abe20ff19b701d5f43d2")
    STREAMTAPE_API_KEY = os.environ.get("STREAMTAPE_API_KEY", "4DVGDe9aPeCKm8z")
    STREAMTAPE_BASE_URL = "https://api.streamtape.com"
    
    # RedTube API
    REDTUBE_BASE_URL = "https://api.redtube.com"
    
    # API rate limiting
    REQUEST_DELAY = int(os.environ.get("REQUEST_DELAY", 2))  # seconds between API calls
    
    # Processing settings
    MAX_VIDEOS_PER_RUN = int(os.environ.get("MAX_VIDEOS_PER_RUN", 10))
    DEFAULT_CATEGORIES = [
        "milf", "teen", "amateur", "blonde", "brunette", 
        "asian", "latina", "ebony", "anal", "lesbian"
    ]
    
    # Flask application settings
    SECRET_KEY = os.environ.get("SECRET_KEY", secrets.token_hex(16))
    SESSION_TYPE = "filesystem"
    DEBUG = os.environ.get("DEBUG", "True").lower() == "true"
    
    # Logging configuration
    LOG_FILE = "vibestream.log"
    LOG_LEVEL = getattr(logging, os.environ.get("LOG_LEVEL", "INFO"))
