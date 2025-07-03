
"""
Main App Module
VibeStream application initialization
"""
import os
import sys
import logging
from flask import Flask

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Create and configure the Flask application"""
    try:
        # Import and create backend app
        from backend.app import create_app as create_backend_app
        app = create_backend_app()
        
        # Initialize Crux framework
        try:
            from crux import initialize_crux
            initialize_crux(app)
            logger.info("✅ Crux framework initialized")
        except Exception as e:
            logger.warning(f"⚠️ Crux initialization: {e}")
        
        # Initialize database
        try:
            from backend.models import init_db
            with app.app_context():
                init_db(app)
            logger.info("✅ Database initialized")
        except Exception as e:
            logger.warning(f"⚠️ Database initialization: {e}")
        
        return app
        
    except Exception as e:
        logger.error(f"❌ App creation failed: {e}")
        raise

# Create app instance
try:
    app = create_app()
    logger.info("✅ VibeStream application created successfully")
except Exception as e:
    logger.error(f"❌ Failed to create application: {e}")
    app = None

__all__ = ['app', 'create_app']
