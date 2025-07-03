
"""
Crux Framework
Advanced content processing and analytics framework
"""
import os
import logging
from typing import Optional, Dict, Any

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CruxConfig:
    """Crux configuration with fallback defaults"""
    
    def __init__(self):
        self.SECRET_KEY = os.environ.get('SECRET_KEY', 'crux-dev-key')
        self.DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///instance/vibestream.db')
        self.REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
        self.CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', self.REDIS_URL)
        self.CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', self.REDIS_URL)
        
        # Content processing settings
        self.MAX_CONCURRENT_JOBS = int(os.environ.get('MAX_CONCURRENT_JOBS', '3'))
        self.PROCESSING_TIMEOUT = int(os.environ.get('PROCESSING_TIMEOUT', '300'))
        self.TEMP_DIR = os.environ.get('TEMP_DIR', '/tmp/crux')
        
        # API Keys (optional)
        self.STREAMTAPE_LOGIN = os.environ.get('STREAMTAPE_LOGIN')
        self.STREAMTAPE_KEY = os.environ.get('STREAMTAPE_KEY')
        self.OPENROUTER_API_KEY = os.environ.get('OPENROUTER_API_KEY')
        
        # Ensure temp directory exists
        os.makedirs(self.TEMP_DIR, exist_ok=True)

# Global config instance
config = CruxConfig()

def initialize_crux(app=None) -> bool:
    """Initialize Crux framework"""
    try:
        logger.info("🚀 Initializing Crux Framework...")
        
        # Import core modules
        from . import collectors, processors, analyzers, models
        
        logger.info("✅ Core modules loaded")
        
        # Initialize collectors
        try:
            from .collectors import ContentCollector
            collector = ContentCollector()
            logger.info("✅ Content collector initialized")
        except Exception as e:
            logger.warning(f"⚠️ Collector initialization: {e}")
        
        # Initialize processors
        try:
            from .processors import VideoProcessor
            processor = VideoProcessor()
            logger.info("✅ Video processor initialized")
        except Exception as e:
            logger.warning(f"⚠️ Processor initialization: {e}")
        
        # Initialize social features
        try:
            from .social import SocialManager
            social = SocialManager()
            logger.info("✅ Social manager initialized")
        except Exception as e:
            logger.warning(f"⚠️ Social manager initialization: {e}")
        
        logger.info("✅ Crux Framework initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"❌ Crux initialization failed: {e}")
        return False

def get_crux_status() -> Dict[str, Any]:
    """Get Crux framework status"""
    try:
        return {
            'status': 'operational',
            'config_loaded': True,
            'temp_dir': config.TEMP_DIR,
            'max_jobs': config.MAX_CONCURRENT_JOBS,
            'apis_configured': {
                'streamtape': bool(config.STREAMTAPE_LOGIN and config.STREAMTAPE_KEY),
                'openrouter': bool(config.OPENROUTER_API_KEY)
            }
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }

__all__ = ['config', 'initialize_crux', 'get_crux_status']
