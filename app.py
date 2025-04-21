"""
VibeStream - Flask Application
"""
import os
from flask import Flask, Blueprint, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import logging

# Create and configure the app
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-key-for-vibestream")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "auth.login"

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

# Define user loader function
@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))

# Create API blueprint
api_bp = Blueprint('api', __name__)

# API Routes
@api_bp.route('/videos')
def get_videos():
    """Get a list of videos with pagination and filtering"""
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    
    # Dummy response for now
    return jsonify({
        "status": "ok",
        "data": {
            "items": [
                {
                    "id": 1,
                    "title": "Sample Video 1",
                    "duration": 180,
                    "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Sample+Video+1",
                    "category_id": 1,
                    "views": 1250,
                    "likes": 85,
                    "created_at": "2025-04-01T12:00:00",
                    "is_featured": True,
                    "is_trending": True
                },
                {
                    "id": 2,
                    "title": "Sample Video 2",
                    "duration": 240,
                    "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Sample+Video+2",
                    "category_id": 2,
                    "views": 980,
                    "likes": 65,
                    "created_at": "2025-04-02T14:30:00",
                    "is_featured": False,
                    "is_trending": False
                }
            ],
            "total": 2,
            "page": page,
            "per_page": per_page,
            "total_pages": 1
        }
    })

@api_bp.route('/categories')
def get_categories():
    """Get list of categories"""
    return jsonify({
        "status": "ok",
        "data": [
            {"id": 1, "name": "Amateur", "slug": "amateur", "description": "Amateur videos", "is_active": True},
            {"id": 2, "name": "Asian", "slug": "asian", "description": "Asian videos", "is_active": True},
            {"id": 3, "name": "Blonde", "slug": "blonde", "description": "Blonde videos", "is_active": True},
            {"id": 4, "name": "Brunette", "slug": "brunette", "description": "Brunette videos", "is_active": True}
        ]
    })

# Register blueprint
app.register_blueprint(api_bp, url_prefix="/api")

# Root route
@app.route('/')
def home():
    return jsonify({
        "status": "ok",
        "message": "VibeStream API is running"
    })

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)