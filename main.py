"""
VibeStream - Main Application Entry Point
"""
import os
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Import the Flask app and register the views blueprint
from app import app
from views import views_bp
from auth import auth_bp
from admin import admin_bp
from api import api_bp
from monetization import monetization_bp

# Register blueprints
app.register_blueprint(views_bp)
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(api_bp, url_prefix='/api')
app.register_blueprint(monetization_bp, url_prefix='/monetization')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
