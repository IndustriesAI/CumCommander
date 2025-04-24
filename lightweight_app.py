"""
Lightweight Flask application for development and testing.
This version strips out complex dependencies for faster startup.
"""
import os
import logging
from flask import Flask, jsonify

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")
logger.info("VibeStream lightweight application started")

# Create Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "vibestream_secret_key")

# Routes
@app.route('/')
def index():
    return """
    <html>
        <head>
            <title>VibeStream - Video Content Platform</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 0; padding: 20px; line-height: 1.6; }
                h1 { color: #2c3e50; }
                .container { max-width: 1200px; margin: 0 auto; }
                .info { background: #f8f9fa; border-left: 4px solid #007bff; padding: 15px; margin: 20px 0; }
                .feature { background: #e9ecef; padding: 15px; margin: 10px 0; border-radius: 5px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Welcome to VibeStream Platform</h1>
                <div class="info">
                    <p>This is a lightweight version of the VibeStream platform for development and testing.</p>
                    <p>The application is running successfully!</p>
                </div>
                
                <h2>Core Features:</h2>
                <div class="feature">
                    <h3>Video Content Management</h3>
                    <p>Upload, organize, and monetize video content from multiple sources</p>
                </div>
                <div class="feature">
                    <h3>Social Media Integration</h3>
                    <p>Automatically share content across Twitter, Facebook, and other platforms</p>
                </div>
                <div class="feature">
                    <h3>Email Marketing Campaigns</h3>
                    <p>Create drip campaigns and engagement strategies</p>
                </div>
                <div class="feature">
                    <h3>Containerized Deployment</h3>
                    <p>Kubernetes-ready deployment for cloud environments</p>
                </div>
            </div>
        </body>
    </html>
    """

@app.route('/api/version')
def api_version():
    return jsonify({
        "name": "VibeStream",
        "version": "0.5.0",
        "status": "development",
        "services": [
            "video_management",
            "social_media",
            "email_marketing",
            "containerization"
        ]
    })

@app.route('/health')
def health_check():
    return jsonify({"status": "ok"})

# Start the app
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)