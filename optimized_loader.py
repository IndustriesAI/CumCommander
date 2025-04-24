"""
Ultra-optimized loader for Replit
This file provides the absolute minimum needed to start a Flask app in Replit quickly
"""
import time
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("optimized_loader")
logger.info("Starting optimized loader")

# Track startup time
start_time = time.time()

def create_app():
    """Create the Flask application with minimum dependencies"""
    try:
        from flask import Flask, jsonify
        
        # Create the app with bare minimum configuration
        app = Flask(__name__)
        
        # Define the minimal routes needed for startup
        @app.route('/')
        def index():
            return """
            <html>
                <head><title>VibeStream</title></head>
                <body style="font-family: sans-serif; margin: 40px;">
                    <h1>VibeStream Platform</h1>
                    <p>Running in ultra-optimized mode for Replit.</p>
                    <p>Startup time: {:.3f} seconds</p>
                </body>
            </html>
            """.format(time.time() - start_time)
            
        @app.route('/api/status')
        def status():
            return jsonify({
                "status": "ok",
                "mode": "ultra-optimized",
                "startup_time": round((time.time() - start_time) * 1000)
            })
            
        @app.route('/health')
        def health():
            return jsonify({"status": "ok"})
            
        return app
        
    except ImportError as e:
        logger.error(f"Failed to import Flask: {e}")
        return None

# Create the app - this is used by gunicorn
app = create_app()

# If no Flask, create a minimal WSGI app
if app is None:
    def app(environ, start_response):
        """Minimal WSGI app when Flask is not available"""
        status = '200 OK'
        response_headers = [('Content-type', 'text/plain')]
        start_response(status, response_headers)
        return [b'VibeStream API is running in minimal compatibility mode']

logger.info(f"Application initialized in {time.time() - start_time:.3f} seconds")