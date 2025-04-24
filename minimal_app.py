"""
Minimal Flask application for development and testing.
This version has zero dependencies for immediate startup.
"""
from flask import Flask

# Create Flask app
app = Flask(__name__)

# Routes
@app.route('/')
def index():
    return """
    <html>
        <head>
            <title>VibeStream - Video Platform</title>
            <style>
                body { font-family: Arial, sans-serif; text-align: center; padding: 40px; }
                h1 { color: #2c3e50; }
            </style>
        </head>
        <body>
            <h1>VibeStream Platform</h1>
            <p>The application is running successfully!</p>
        </body>
    </html>
    """

@app.route('/health')
def health_check():
    return '{"status": "ok"}'

# Start the app
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)