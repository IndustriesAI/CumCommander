import os
import logging
from app import app, db
from models import init_db
from auth import auth_bp
from admin import admin_bp
from api import api_bp
from monetization import monetization_bp
from views import views_bp
from tasks import run_on_startup

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Add db to app context for easy access in views
app.db = db

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(api_bp, url_prefix='/api')
app.register_blueprint(monetization_bp)
app.register_blueprint(views_bp)

# Initialize the database and startup tasks
with app.app_context():
    init_db()
    run_on_startup()

# Template filters
@app.template_filter('format_date')
def format_date(date, format='%Y-%m-%d'):
    """Format a date"""
    if date:
        return date.strftime(format)
    return ''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
