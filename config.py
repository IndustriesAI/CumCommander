
"""
VibeStream - Unified Configuration System
Production-ready configuration with proper environment management
"""
import os
import secrets
import logging
from urllib.parse import urlparse

class Config:
    """Unified configuration class for all environments"""
    
    # Core Application Settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    SESSION_SECRET = os.environ.get('SESSION_SECRET') or secrets.token_hex(32)
    
    # Database Configuration
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///instance/vibestream.db')
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 300,
        'pool_pre_ping': True,
        'pool_size': 10,
        'max_overflow': 20
    }
    
    # Redis Configuration
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    
    # Celery Configuration
    CELERY_BROKER_URL = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERY_ACCEPT_CONTENT = ['json']
    CELERY_TIMEZONE = 'UTC'
    CELERY_ENABLE_UTC = True
    
    # API Keys - Video Hosting Services
    STREAMTAPE_LOGIN = os.environ.get('STREAMTAPE_LOGIN')
    STREAMTAPE_KEY = os.environ.get('STREAMTAPE_KEY')
    STREAMTAPE_BASE_URL = "https://api.streamtape.com"
    
    DOODSTREAM_API_KEY = os.environ.get('DOODSTREAM_API_KEY')
    MIRRORED_API_KEY = os.environ.get('MIRRORED_API_KEY')
    MIRRORED_USER_ID = os.environ.get('MIRRORED_USER_ID')
    
    # Content Source APIs
    REDTUBE_BASE_URL = "https://api.redtube.com"
    EPORNER_API_KEY = os.environ.get('EPORNER_API_KEY')
    PORNHUB_API_KEY = os.environ.get('PORNHUB_API_KEY')
    
    # AI Services
    OPENROUTER_API_KEY = os.environ.get('OPENROUTER_API_KEY')
    AI_PROVIDER = os.environ.get('AI_PROVIDER', 'openrouter')
    AI_MODEL = os.environ.get('AI_MODEL', 'anthropic/claude-3-haiku')
    
    # Payment Processing
    STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY')
    STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET')
    
    # Email Configuration
    SMTP_SERVER = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', '587'))
    SMTP_USERNAME = os.environ.get('SMTP_USERNAME')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD')
    SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
    
    # Social Media APIs
    TWITTER_API_KEY = os.environ.get('TWITTER_API_KEY')
    TWITTER_API_SECRET = os.environ.get('TWITTER_API_SECRET')
    TWITTER_ACCESS_TOKEN = os.environ.get('TWITTER_ACCESS_TOKEN')
    TWITTER_ACCESS_TOKEN_SECRET = os.environ.get('TWITTER_ACCESS_TOKEN_SECRET')
    
    FACEBOOK_APP_ID = os.environ.get('FACEBOOK_APP_ID')
    FACEBOOK_APP_SECRET = os.environ.get('FACEBOOK_APP_SECRET')
    FACEBOOK_PAGE_ID = os.environ.get('FACEBOOK_PAGE_ID')
    FACEBOOK_PAGE_ACCESS_TOKEN = os.environ.get('FACEBOOK_PAGE_ACCESS_TOKEN')
    
    # Application Settings
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    DEMO_MODE = os.environ.get('DEMO_MODE', 'True').lower() == 'true'
    FLASK_ENV = os.environ.get('FLASK_ENV', 'production')
    
    # Content Processing
    MAX_VIDEOS_PER_BATCH = int(os.environ.get('MAX_VIDEOS_PER_BATCH', '50'))
    PROCESSING_DELAY_SECONDS = int(os.environ.get('PROCESSING_DELAY_SECONDS', '2'))
    AUTO_UPLOAD_ENABLED = os.environ.get('AUTO_UPLOAD_ENABLED', 'true').lower() == 'true'
    AUTO_SEO_ENABLED = os.environ.get('AUTO_SEO_ENABLED', 'true').lower() == 'true'
    
    # File Upload Settings
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'wmv', 'flv', 'mkv', 'webm'}
    
    # Security Settings
    WTF_CSRF_ENABLED = not DEBUG
    WTF_CSRF_TIME_LIMIT = 3600
    SESSION_COOKIE_SECURE = not DEBUG
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Pagination and Display
    VIDEOS_PER_PAGE = int(os.environ.get('VIDEOS_PER_PAGE', '20'))
    TRENDING_THRESHOLD = int(os.environ.get('TRENDING_THRESHOLD', '1000'))
    
    # Default Categories
    DEFAULT_CATEGORIES = [
        "amateur", "asian", "blonde", "brunette", "ebony", 
        "latina", "lesbian", "milf", "teen", "anal"
    ]
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = "logs/vibestream.log"
    
    # Admin Configuration
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@vibestream.com')
    
    @staticmethod
    def validate_config():
        """Validate critical configuration settings"""
        warnings = []
        errors = []
        
        # Check critical API keys
        critical_keys = {
            'OPENROUTER_API_KEY': 'AI-powered SEO optimization',
            'STREAMTAPE_LOGIN': 'Video hosting',
            'STREAMTAPE_KEY': 'Video hosting'
        }
        
        for key, purpose in critical_keys.items():
            if not os.environ.get(key):
                warnings.append(f"Missing {key} - {purpose} will not work")
        
        # Check database URL format
        db_url = os.environ.get('DATABASE_URL')
        if db_url and not db_url.startswith(('postgresql://', 'sqlite:///')):
            errors.append("DATABASE_URL must start with postgresql:// or sqlite:///")
        
        return warnings, errors
    
    @staticmethod
    def get_db_connection_params():
        """Get database connection parameters for direct connections"""
        db_url = Config.DATABASE_URL
        if db_url.startswith('postgresql://'):
            parsed = urlparse(db_url)
            return {
                'host': parsed.hostname,
                'port': parsed.port or 5432,
                'database': parsed.path[1:],  # Remove leading slash
                'user': parsed.username,
                'password': parsed.password
            }
        return None

class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    WTF_CSRF_ENABLED = False

class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    WTF_CSRF_ENABLED = True

class TestingConfig(Config):
    """Testing environment configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SESSION_COOKIE_SECURE = False

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

# Get current configuration
def get_config():
    """Get the current configuration based on environment"""
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
