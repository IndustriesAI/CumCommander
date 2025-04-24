"""
VibeStream application entry point for Replit.
This file is used by Replit to start the application using the gunicorn server.
"""
import os
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")
logger.info("VibeStream application initializing")

# Import directly from wsgi_app for ultra-fast startup
try:
    from wsgi_app import app
    logger.info("Successfully imported ultra-optimized WSGI app")
except ImportError as e:
    logger.error(f"Failed to import wsgi_app: {e}, fallback to minimal app")
    try:
        from minimal_app import app
        logger.info("Using minimal_app as fallback")
    except ImportError:
        logger.critical("No suitable app found, creating minimal WSGI handler")
        def app(environ, start_response):
            """Extremely minimal WSGI app for when all else fails"""
            status = '200 OK'
            response_headers = [('Content-type', 'text/plain')]
            start_response(status, response_headers)
            return [b'VibeStream API is running in emergency mode']

logger.info("Application initialization completed")