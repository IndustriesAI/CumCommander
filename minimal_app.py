"""
Minimal Flask application for fast startup in Replit.
This version has the absolute minimum dependencies and functionality.
"""
import os
import logging
from flask import Flask, jsonify

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("minimal_app")
logger.info("VibeStream minimal application starting")

# Create Flask app with absolute minimum configuration
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "vibestream_secret_key")

# Define minimal routes

@app.route('/')
def index():
    """Home page with minimal HTML"""
    return """
    <html>
        <head>
            <title>VibeStream - Video Platform</title>
            <style>
                body { font-family: sans-serif; margin: 40px; }
                h1 { color: #333; }
                .message { background: #f4f4f4; padding: 20px; border-radius: 5px; }
            </style>
        </head>
        <body>
            <h1>VibeStream Platform</h1>
            <div class="message">
                <p>The minimal version of VibeStream is running.</p>
                <p>This minimal version is designed for fast startup in Replit.</p>
                <p>API endpoints are available at <a href="/api/version">/api/version</a>.</p>
            </div>
        </body>
    </html>
    """

@app.route('/api/version')
def api_version():
    """API version endpoint"""
    return jsonify({
        "name": "VibeStream",
        "version": "0.8.0",
        "status": "minimal",
        "message": "This is the minimal API for fast startup"
    })

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "ok"})

@app.route('/api/features')
def features():
    """List available features"""
    return jsonify({
        "success": True,
        "features": [
            "Video monetization",
            "Social media integration",
            "Email marketing",
            "Optimized startup"
        ],
        "message": "Full features available in the complete application"
    })

# Start the app
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)