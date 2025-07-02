"""
VibeStream - Video Content Aggregation Platform
Main application module
"""
import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Initialize Flask extensions
db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_object=None):
    """Create and configure the Flask application"""
    app = Flask(__name__, 
               template_folder='../../templates',
               static_folder='../../static')
    
    # Load configuration
    if config_object:
        app.config.from_object(config_object)
    else:
        from backend.core.config import Config
        app.config.from_object(Config)
    
    # Enable proxies
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
    
    # Initialize extensions
    db.init_app(app)
    
    # Initialize login manager
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    # Register blueprints
    # Import the main API blueprint first
    from backend.api.v1 import api_bp
    
    # Import our Flask blueprints for template routes
    from auth import auth_bp
    from admin import admin_bp
    from monetization import monetization_bp
    from views import views_bp
    
    # Import HClips API blueprint
    from backend.api.v1.hclips import hclips_bp
    
    # Register the Flask template blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(monetization_bp)
    app.register_blueprint(views_bp)
    
    # Register HClips API blueprint
    app.register_blueprint(hclips_bp)
    
    # Register the API blueprint
    app.register_blueprint(api_bp)
    
    # Template filters
    @app.template_filter('format_date')
    def format_date(date, format='%Y-%m-%d'):
        """Format a date"""
        if date:
            return date.strftime(format)
        return ''
    
    # Initialize tasks
    with app.app_context():
        # Initialize database and startup tasks
        from backend.models import init_db
        from backend.tasks.base import run_on_startup
        
        init_db()
        run_on_startup()
    
    return app