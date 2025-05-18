"""
Flask application runner for the VibeStream minimal app
"""
from minimal_app import app

# This is needed for gunicorn
application = app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)