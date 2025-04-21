"""
VibeStream - Flask Application
"""
import os
import logging
from urllib.parse import urlparse
from flask import Flask, Blueprint, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from sqlalchemy.exc import OperationalError

# Create extensions first (without binding to app)
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = "auth.login"

# Create and configure the app
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-key-for-vibestream")

# PostgreSQL configuration
database_url = os.environ.get("DATABASE_URL")
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
    "pool_size": 10,
    "max_overflow": 20,
}

# Initialize extensions with app
db.init_app(app)
migrate.init_app(app, db)
login_manager.init_app(app)

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Log database connection info (without credentials)
db_url = urlparse(database_url)
logger.info(f"Database configured to connect to: {db_url.scheme}://{db_url.hostname}")

# Define user loader function
@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))

# Create API blueprint
api_bp = Blueprint('api', __name__)

# Helper functions
def video_to_dict(video):
    """Convert Video model to dictionary"""
    return {
        "id": video.id,
        "title": video.title,
        "duration": video.duration,
        "thumbnail_url": video.thumbnail_url,
        "category_id": video.category_id,
        "views": video.views,
        "likes": video.likes,
        "created_at": video.created_at.isoformat(),
        "is_featured": video.is_featured,
        "is_trending": video.is_trending
    }

def category_to_dict(category):
    """Convert Category model to dictionary"""
    return {
        "id": category.id,
        "name": category.name,
        "slug": category.slug,
        "description": category.description,
        "is_active": category.is_active
    }

# API Routes
@api_bp.route('/videos')
def get_videos():
    """Get a list of videos with pagination and filtering"""
    from models import Video
    
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    category_id = request.args.get('category_id', type=int)
    search = request.args.get('search', type=str)
    
    # Build query
    query = Video.query.filter(Video.is_active == True)
    
    # Apply filters
    if category_id:
        query = query.filter(Video.category_id == category_id)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(Video.title.ilike(search_term))
    
    # Sort by newest first
    query = query.order_by(Video.created_at.desc())
    
    # Paginate results
    paginated_videos = query.paginate(page=page, per_page=per_page)
    
    # Return response
    return jsonify({
        "status": "ok",
        "data": {
            "items": [video_to_dict(video) for video in paginated_videos.items],
            "total": paginated_videos.total,
            "page": page,
            "per_page": per_page,
            "total_pages": paginated_videos.pages
        }
    })

@api_bp.route('/videos/trending')
def get_trending_videos():
    """Get trending videos"""
    from models import Video
    
    limit = request.args.get('limit', 8, type=int)
    trending_videos = Video.query.filter(
        Video.is_active == True,
        Video.is_trending == True
    ).order_by(Video.views.desc()).limit(limit).all()
    
    return jsonify({
        "status": "ok",
        "data": [video_to_dict(video) for video in trending_videos]
    })

@api_bp.route('/videos/featured')
def get_featured_videos():
    """Get featured videos"""
    from models import Video
    
    limit = request.args.get('limit', 5, type=int)
    featured_videos = Video.query.filter(
        Video.is_active == True,
        Video.is_featured == True
    ).order_by(Video.created_at.desc()).limit(limit).all()
    
    return jsonify({
        "status": "ok",
        "data": [video_to_dict(video) for video in featured_videos]
    })

@api_bp.route('/videos/<int:video_id>')
def get_video(video_id):
    """Get a specific video by ID"""
    from models import Video
    
    video = Video.query.get_or_404(video_id)
    
    # Add detailed information
    video_data = video_to_dict(video)
    video_data.update({
        "source_id": video.source_id,
        "source_platform": video.source_platform,
        "source_url": video.source_url,
        "streamtape_url": video.streamtape_url,
        "streamtape_id": video.streamtape_id,
        "embed_code": video.embed_code,
        "seo_title": video.seo_title,
        "seo_description": video.seo_description,
        "tags": video.tags
    })
    
    return jsonify({
        "status": "ok",
        "data": video_data
    })

@api_bp.route('/videos/<int:video_id>/related')
def get_related_videos(video_id):
    """Get related videos"""
    from models import Video
    
    # Get limit parameter
    limit = request.args.get('limit', 6, type=int)
    
    # Get the video
    video = Video.query.get_or_404(video_id)
    
    # Get videos with the same category
    related_videos = Video.query.filter(
        Video.is_active == True,
        Video.category_id == video.category_id,
        Video.id != video.id
    ).order_by(Video.created_at.desc()).limit(limit).all()
    
    # If we don't have enough videos, get some more
    if len(related_videos) < limit:
        # Get IDs of videos we already have
        existing_ids = [v.id for v in related_videos]
        existing_ids.append(video_id)
        
        # Get additional videos
        additional_videos = Video.query.filter(
            Video.is_active == True,
            ~Video.id.in_(existing_ids)
        ).order_by(Video.created_at.desc()).limit(limit - len(related_videos)).all()
        
        related_videos.extend(additional_videos)
    
    return jsonify({
        "status": "ok",
        "data": [video_to_dict(video) for video in related_videos]
    })

@api_bp.route('/categories')
def get_categories():
    """Get list of categories"""
    from models import Category
    
    # Get active categories
    categories = Category.query.filter(Category.is_active == True).all()
    
    return jsonify({
        "status": "ok",
        "data": [category_to_dict(category) for category in categories]
    })

@api_bp.route('/categories/<string:slug>')
def get_category_by_slug(slug):
    """Get a specific category by slug"""
    from models import Category
    
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    return jsonify({
        "status": "ok",
        "data": category_to_dict(category)
    })

@api_bp.route('/categories/<string:slug>/videos')
def get_category_videos(slug):
    """Get videos in a specific category"""
    from models import Category, Video
    
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    
    # Get category
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    # Get videos in category
    paginated_videos = Video.query.filter(
        Video.is_active == True,
        Video.category_id == category.id
    ).order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        "status": "ok",
        "category": category_to_dict(category),
        "data": {
            "items": [video_to_dict(video) for video in paginated_videos.items],
            "total": paginated_videos.total,
            "page": page,
            "per_page": per_page,
            "total_pages": paginated_videos.pages
        }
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

# Note: Using Flask-Migrate for database migrations
# Tables will be created through the migration process
# Run 'flask db init', 'flask db migrate', and 'flask db upgrade' to manage the database

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)