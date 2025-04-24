"""
VibeStream application entry point for Replit.
This file is used by Replit to start the application using the gunicorn server.
"""
import os
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")
logger.info("VibeStream application initialized")

# This is a very simple app for development purposes when imports are having issues
# Database configuration logging (don't expose full URL in production)
db_url = os.environ.get("DATABASE_URL", "No database URL configured")
safe_db_url = db_url
if db_url != "No database URL configured":
    # Mask password if present
    if "@" in db_url:
        safe_db_url = db_url.split("@")[0].split(":")
        if len(safe_db_url) > 2:
            # Hide the password part in the URL
            safe_db_url = safe_db_url[0] + ":****@" + db_url.split("@")[1]
        else:
            safe_db_url = db_url
    
logger.info(f"Database configured to connect to: {safe_db_url}")

# Import the lightweight app for faster startup
try:
    from lightweight_app import app
    logger.info("Successfully imported lightweight_app for development")
except ImportError as e:
    # If lightweight_app.py is not available, try the simple app
    logger.warning(f"Failed to import lightweight_app: {e}, trying simple_app")
    try:
        from simple_app import app
        logger.info("Successfully imported simple_app for development")
    except ImportError as e:
        # If simple_app.py is not available, try to create a basic Flask app
        logger.error(f"Failed to import simple_app: {e}")
        try:
            from flask import Flask, jsonify
            app = Flask(__name__)
            
            @app.route('/')
            def index():
                return "VibeStream is starting up. Please check back shortly."
                
            @app.route('/health')
            def health():
                return jsonify({"status": "ok"})
                
            logger.info("Created basic fallback Flask app")
        except ImportError:
            logger.critical("Failed to create even a basic Flask app. Flask is not installed.")
            class DummyApp:
                """Dummy app for when Flask is not available"""
                def __call__(self, environ, start_response):
                    status = '500 Internal Server Error'
                    response_headers = [('Content-type', 'text/plain')]
                    start_response(status, response_headers)
                    return [b'VibeStream application failed to start. Flask is not installed.']
            
            app = DummyApp()
            logger.critical("Using dummy WSGI app as fallback")

# The app variable is used by Gunicorn to serve the application