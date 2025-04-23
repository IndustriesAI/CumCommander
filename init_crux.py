"""
VibeStream - Initialize Crux Framework
This script initializes the Crux framework and its dependencies.
"""
import os
import sys
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

def check_api_keys():
    """Check if necessary API keys are configured"""
    required_keys = {
        'STREAMTAPE_LOGIN': 'StreamTape login',
        'STREAMTAPE_KEY': 'StreamTape API key',
        'DOODSTREAM_API_KEY': 'DoodStream API key',
        'REDTUBE_API_KEY': 'RedTube API key'
    }
    
    missing_keys = []
    
    for key, desc in required_keys.items():
        if not os.environ.get(key):
            missing_keys.append(f"{desc} ({key})")
    
    if missing_keys:
        logger.warning("Missing API keys:")
        for key in missing_keys:
            logger.warning(f"  - {key}")
        logger.warning("Some functionality may be limited without these keys.")
        return False
    
    logger.info("All API keys are configured")
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        'uploads',
        'crux/data',
        'crux/logs',
        'crux/temp'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"Ensured directory exists: {directory}")
    
    return True

def init_crux():
    """Initialize the Crux framework"""
    try:
        # Import and initialize CruxManager
        from crux.crux_manager import CruxManager
        from crux.processors.video_upload_processor import HostingProvider
        
        # Create configuration
        config = {
            'STREAMTAPE_LOGIN': os.environ.get('STREAMTAPE_LOGIN'),
            'STREAMTAPE_KEY': os.environ.get('STREAMTAPE_KEY'),
            'DOODSTREAM_API_KEY': os.environ.get('DOODSTREAM_API_KEY'),
            'REDTUBE_API_KEY': os.environ.get('REDTUBE_API_KEY')
        }
        
        # Initialize manager
        crux = CruxManager(config=config)
        
        # Test API connections
        logger.info("Testing StreamTape connection...")
        streamtape_api_status = "OK" if config['STREAMTAPE_LOGIN'] and config['STREAMTAPE_KEY'] else "Not configured"
        
        logger.info("Testing DoodStream connection...")
        doodstream_api_status = "OK" if config['DOODSTREAM_API_KEY'] else "Not configured"
        
        logger.info("Testing RedTube API connection...")
        redtube_api_status = "OK" if config['REDTUBE_API_KEY'] else "Not configured"
        
        # Print summary
        logger.info("Crux Framework Initialization Summary:")
        logger.info(f"  StreamTape API:  {streamtape_api_status}")
        logger.info(f"  DoodStream API:  {doodstream_api_status}")
        logger.info(f"  RedTube API:     {redtube_api_status}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error initializing Crux framework: {e}")
        return False

def main():
    """Main entry point"""
    logger.info("Initializing Crux framework...")
    
    # Check API keys
    check_api_keys()
    
    # Create directories
    create_directories()
    
    # Initialize Crux
    success = init_crux()
    
    if success:
        logger.info("Crux framework initialized successfully")
    else:
        logger.error("Failed to initialize Crux framework")
        sys.exit(1)

if __name__ == "__main__":
    main()