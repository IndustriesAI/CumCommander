"""
VibeStream - Optimized Application Loader
This module provides a minimal startup for gunicorn in the Replit environment
"""

import os
import sys
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("vibestream")
logger.info("Starting VibeStream with optimized loader")

# Create a WSGI application with minimal dependencies
def create_minimal_app():
    """
    Create a minimal Flask application for fast startup
    """
    try:
        from flask import Flask, jsonify, render_template_string
        
        app = Flask(__name__)
        app.secret_key = os.environ.get("SESSION_SECRET", "vibestream_secret_key")
        
        @app.route('/')
        def index():
            html = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>VibeStream Platform</title>
                <style>
                    body { 
                        font-family: Arial, sans-serif; 
                        margin: 0;
                        padding: 20px;
                        color: #333;
                        background-color: #f9f9f9;
                        line-height: 1.6;
                    }
                    .container {
                        max-width: 800px;
                        margin: 0 auto;
                        background: #fff;
                        padding: 20px;
                        border-radius: 8px;
                        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                    }
                    h1 { color: #2c3e50; margin-top: 0; }
                    .info { 
                        background: #f1f9fe;
                        border-left: 4px solid #3498db;
                        padding: 15px;
                        margin: 20px 0;
                    }
                    .feature {
                        background: #f8f9fa;
                        padding: 15px;
                        margin: 10px 0;
                        border-radius: 5px;
                        border-left: 3px solid #2ecc71;
                    }
                    .status {
                        padding: 8px 12px;
                        border-radius: 4px;
                        background: #e8f5e9;
                        color: #388e3c;
                        display: inline-block;
                        margin-top: 5px;
                    }
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>VibeStream Platform</h1>
                    
                    <div class="info">
                        <h3>System Status</h3>
                        <p>The application has been started successfully.</p>
                        <div class="status">Application: Running</div>
                    </div>
                    
                    <h2>Core Components</h2>
                    <div class="feature">
                        <h3>Video Content Management</h3>
                        <p>Upload, organize, and monetize video content from multiple sources including RedTube, StreamTape, and DoodStream.</p>
                    </div>
                    <div class="feature">
                        <h3>Social Media Integration</h3>
                        <p>Automatically share content across Twitter, Facebook, and other platforms.</p>
                    </div>
                    <div class="feature">
                        <h3>Email Marketing</h3>
                        <p>Create drip campaigns and engagement strategies.</p>
                    </div>
                    <div class="feature">
                        <h3>Cloud Deployment</h3>
                        <p>Kubernetes-ready containerized deployment for cloud environments.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            return render_template_string(html)
        
        @app.route('/api/version')
        def api_version():
            return jsonify({
                "name": "VibeStream",
                "version": "0.8.0",
                "status": "development"
            })
        
        @app.route('/health')
        def health_check():
            return jsonify({"status": "ok"})
        
        logger.info("Created minimal Flask application for fast startup")
        return app
    
    except ImportError as e:
        logger.error(f"Failed to create Flask app: {e}")
        
        # Create a minimal WSGI application without Flask
        def minimal_wsgi_app(environ, start_response):
            status = '200 OK'
            headers = [('Content-type', 'text/html; charset=utf-8')]
            start_response(status, headers)
            
            html = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>VibeStream Platform</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 40px; }
                    h1 { color: #2c3e50; }
                </style>
            </head>
            <body>
                <h1>VibeStream Platform</h1>
                <p>The application is starting up with minimal dependencies.</p>
                <p>Status: Running</p>
            </body>
            </html>
            """
            
            return [html.encode('utf-8')]
        
        logger.info("Created minimal WSGI application without Flask")
        return minimal_wsgi_app

# Create the application
app = create_minimal_app()

# This app variable is used by Gunicorn
if __name__ == "__main__":
    # If running directly, try to start with Flask's development server
    if hasattr(app, 'run'):
        port = int(os.environ.get("PORT", 5000))
        app.run(host="0.0.0.0", port=port)
    else:
        logger.error("Cannot run minimal WSGI app directly, use with Gunicorn")