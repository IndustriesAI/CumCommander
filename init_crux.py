"""
VibeStream - Crux Framework Initialization
This script initializes the Crux framework and integrates it with the main application
"""
import os
import sys
import logging
from datetime import datetime
from app import app, db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('crux-init.log')
    ]
)
logger = logging.getLogger('init_crux')


def initialize_crux_database():
    """Initialize Crux database tables"""
    from models import ViewEvent, EngagementEvent, ContentAnalytics, UserAnalytics
    
    logger.info("Initializing Crux database tables")
    with app.app_context():
        try:
            # Create tables
            db.create_all()
            logger.info("Crux database tables created successfully")
            return True
        except Exception as e:
            logger.error(f"Error creating Crux database tables: {e}")
            return False


def create_default_settings():
    """Create default settings for the Crux framework"""
    from models import Setting
    
    logger.info("Creating default settings for Crux framework")
    with app.app_context():
        try:
            # Check if settings exist
            settings = [
                {'key': 'video_fetch_interval_hours', 'value': '6'},
                {'key': 'video_processing_interval_hours', 'value': '1'},
                {'key': 'analytics_interval_hours', 'value': '24'},
                {'key': 'max_videos_per_run', 'value': '10'},
                {'key': 'trending_threshold', 'value': '100'}
            ]
            
            for setting in settings:
                existing = db.session.query(Setting).filter_by(key=setting['key']).first()
                if not existing:
                    # Create new setting
                    db.session.add(Setting(
                        key=setting['key'],
                        value=setting['value']
                    ))
                    logger.info(f"Created setting: {setting['key']} = {setting['value']}")
                else:
                    logger.info(f"Setting {setting['key']} already exists")
            
            db.session.commit()
            logger.info("Default settings created successfully")
            return True
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error creating default settings: {e}")
            return False


def verify_api_credentials():
    """Verify that API credentials are available"""
    missing_credentials = []
    
    # Check StreamTape credentials
    if not os.environ.get('STREAMTAPE_LOGIN'):
        missing_credentials.append('STREAMTAPE_LOGIN')
    
    if not os.environ.get('STREAMTAPE_KEY'):
        missing_credentials.append('STREAMTAPE_KEY')
    
    if missing_credentials:
        logger.error(f"Missing API credentials: {', '.join(missing_credentials)}")
        return False
    
    logger.info("API credentials verified successfully")
    return True


def main():
    """Main initialization function"""
    logger.info("Starting Crux framework initialization")
    
    # Check if database connection is available
    with app.app_context():
        try:
            db.engine.connect()
            logger.info("Database connection verified")
        except Exception as e:
            logger.error(f"Error connecting to database: {e}")
            return False
    
    # Verify API credentials
    if not verify_api_credentials():
        logger.warning("API credentials verification failed, streaming functionality may be limited")
    
    # Initialize database
    if not initialize_crux_database():
        logger.error("Failed to initialize Crux database tables")
        return False
    
    # Create default settings
    if not create_default_settings():
        logger.error("Failed to create default settings")
        return False
    
    logger.info("Crux framework initialization completed successfully")
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)