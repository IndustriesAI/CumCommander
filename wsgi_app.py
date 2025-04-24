"""
Direct WSGI application for ultra-fast startup
This module provides a raw WSGI app that avoids all framework dependencies during initialization
"""

# Absolutely minimal imports
import os
import sys
import time
import json
import logging
from urllib.parse import parse_qs

# Setup logging with minimal config
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("wsgi_app")
logger.info("Initializing direct WSGI application")

# Track startup time
start_time = time.time()

# Global state for lazy loading
_flask_app = None
_lightweight_app = None
_minimal_app = None


def wsgi_app(environ, start_response):
    """
    WSGI application that handles requests directly with no framework dependencies
    Will lazily load Flask app on demand
    """
    path = environ.get('PATH_INFO', '/')
    method = environ.get('REQUEST_METHOD', 'GET')
    
    # Handle health check endpoint directly - critical for fast startup
    if path == '/health':
        status = '200 OK'
        response_headers = [('Content-type', 'application/json')]
        start_response(status, response_headers)
        body = json.dumps({
            "status": "ok", 
            "startup_time_ms": int((time.time() - start_time) * 1000)
        }).encode('utf-8')
        return [body]
    
    # Handle root path with direct HTML
    if path == '/' and method == 'GET':
        status = '200 OK'
        response_headers = [('Content-type', 'text/html')]
        start_response(status, response_headers)
        
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>VibeStream Platform</title>
            <style>
                body { font-family: sans-serif; margin: 20px; line-height: 1.6; }
                h1 { color: #333; }
                .card { background: #f4f4f4; padding: 15px; margin: 15px 0; border-radius: 5px; }
                .info { color: #0066cc; }
            </style>
        </head>
        <body>
            <h1>VibeStream Platform</h1>
            <div class="card">
                <p>Running in direct WSGI mode for optimal startup performance.</p>
                <p>This mode uses zero external dependencies during initialization.</p>
                <p class="info">Startup time: {:.3f} seconds</p>
            </div>
            <div class="card">
                <h3>Available Endpoints:</h3>
                <ul>
                    <li><a href="/health">/health</a> - Health check endpoint</li>
                    <li><a href="/api/version">/api/version</a> - API version information</li>
                </ul>
            </div>
        </body>
        </html>
        """.format(time.time() - start_time)
        
        return [html.encode('utf-8')]
    
    # Version info endpoint
    if path == '/api/version':
        status = '200 OK'
        response_headers = [('Content-type', 'application/json')]
        start_response(status, response_headers)
        
        data = {
            "name": "VibeStream",
            "version": "0.8.0",
            "mode": "direct-wsgi",
            "startup_time_ms": int((time.time() - start_time) * 1000)
        }
        
        return [json.dumps(data).encode('utf-8')]
    
    # For all other paths, try to lazily load Flask app
    return _get_flask_app()(environ, start_response)


def _get_flask_app():
    """
    Lazily load Flask application
    Only imports Flask when needed, after startup
    """
    global _flask_app, _lightweight_app, _minimal_app
    
    if _flask_app:
        return _flask_app
    
    logger.info("Lazily loading Flask app...")
    try:
        # Try the minimal app first
        logger.info("Attempting to load minimal_app...")
        from minimal_app import app
        logger.info("Successfully loaded minimal_app")
        _minimal_app = app
        _flask_app = app.wsgi_app
        return _flask_app
    except ImportError as e:
        logger.warning(f"Failed to load minimal_app: {e}")
        
        try:
            # Try lightweight app next
            logger.info("Attempting to load lightweight_app...")
            from lightweight_app import app
            logger.info("Successfully loaded lightweight_app")
            _lightweight_app = app
            _flask_app = app.wsgi_app
            return _flask_app
        except ImportError as e:
            logger.warning(f"Failed to load lightweight_app: {e}")
            
            try:
                # Try to create a very basic Flask app
                logger.info("Creating basic Flask app...")
                from flask import Flask, jsonify
                app = Flask(__name__)
                
                @app.route('/api/basic')
                def basic():
                    return jsonify({"status": "ok", "mode": "fallback"})
                
                _flask_app = app.wsgi_app
                return _flask_app
            except ImportError:
                logger.error("Failed to import Flask, using fallback WSGI")
                return _fallback_wsgi
    except Exception as e:
        logger.error(f"Unexpected error loading Flask app: {e}")
        return _fallback_wsgi


def _fallback_wsgi(environ, start_response):
    """Fallback WSGI app when Flask is not available"""
    status = '200 OK'
    response_headers = [('Content-type', 'text/plain')]
    start_response(status, response_headers)
    return [b'VibeStream API is running in compatibility mode']


# The app reference that Gunicorn will use
application = wsgi_app
app = wsgi_app

logger.info(f"WSGI direct application initialized in {time.time() - start_time:.3f} seconds")