"""
VibeStream - Main Application Module
This module initializes the Flask app and sets up the routes
"""
import os
import logging
from flask import Flask
from models import db, Video, Category

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info("VibeStream application starting...")

# Create Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "vibestream_development_key")

# Use SQLite database
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///vibestream.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Initialize database
db.init_app(app)

# Initialize app routes below - we'll import these after db setup
# This avoids circular imports between modules

# Initialize database with app context
with app.app_context():
    db.create_all()

# Application entry point for Gunicorn
application = app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)