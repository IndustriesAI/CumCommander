#!/usr/bin/env python3
"""
VibeStream - Run Application Script
This script runs the Flask application with the scheduler enabled
"""
import os
import logging
from app import app
from tasks import run_on_startup

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def main():
    """Main function to run the application"""
    # Initialize the database
    from models import db
    with app.app_context():
        db.create_all()
        logger.info("Database tables created")
    
    # Initialize tasks and scheduler
    with app.app_context():
        run_on_startup()
        logger.info("Application initialized with background tasks")
    
    # Run the Flask application
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)

if __name__ == "__main__":
    main()