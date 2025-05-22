"""
VibeStream - Main Views
Implements the frontend views for the application with Showbox-style UI
"""
import json
from datetime import datetime
from flask import render_template, redirect, url_for, abort, jsonify, request, Blueprint
from models import db, Video, Category

# Create a Flask blueprint for custom template filters
bp = Blueprint('filters', __name__)

# Template filter to convert JSON string to Python object
@bp.app_template_filter('from_json')
def from_json(value):
    """Convert JSON string to Python object"""
    if not value:
        return []
    try:
        return json.loads(value)
    except:
        return []

def index():
    """Home page with Showbox-style UI"""
    # Get featured videos
    featured_videos = db.session.query(Video).filter(
        Video.is_featured == True,
        Video.is_active == True
    ).order_by(Video.created_at.desc()).limit(6).all()
    
    # Get recent videos
    recent_videos = db.session.query(Video).filter(
        Video.is_active == True
    ).order_by(Video.created_at.desc()).limit(6).all()
    
    # Get trending videos
    trending_videos = db.session.query(Video).filter(
        Video.is_trending == True,
        Video.is_active == True
    ).order_by(Video.views.desc()).limit(6).all()
    
    # Get categories with videos
    categories = db.session.query(Category).filter(
        Category.is_active == True
    ).all()
    
    return render_template('showbox/index.html',
                          featured_videos=featured_videos,
                          recent_videos=recent_videos,
                          trending_videos=trending_videos,
                          categories=categories)

def video_detail(video_id):
    """Video detail page"""
    video = db.session.get(Video, video_id)
    if not video:
        abort(404)
    
    # Get related videos from the same category
    related_videos = []
    if video.category_id:
        related_videos = db.session.query(Video).filter(
            Video.category_id == video.category_id,
            Video.id != video.id,
            Video.is_active == True
        ).order_by(Video.views.desc()).limit(5).all()
    
    # If not enough related videos, add some recent ones
    if len(related_videos) < 5:
        additional_videos = db.session.query(Video).filter(
            Video.id != video.id,
            Video.is_active == True
        ).order_by(Video.created_at.desc()).limit(5 - len(related_videos)).all()
        related_videos.extend(additional_videos)
    
    return render_template('showbox/video_detail.html',
                          video=video,
                          related_videos=related_videos)

def category_detail(category_id):
    """Category detail page"""
    category = db.session.get(Category, category_id)
    if not category:
        abort(404)
    
    # Get videos in this category
    videos = db.session.query(Video).filter(
        Video.category_id == category.id,
        Video.is_active == True
    ).order_by(Video.created_at.desc()).all()
    
    return render_template('showbox/category_detail.html',
                          category=category,
                          videos=videos)

def increment_view(video_id):
    """AJAX endpoint to increment view count"""
    video = db.session.get(Video, video_id)
    if not video:
        abort(404)
    video.views = (video.views or 0) + 1
    db.session.commit()
    return jsonify({"success": True, "views": video.views})

def search():
    """Search results page"""
    query = request.args.get('q', '')
    
    if not query:
        return redirect(url_for('index'))
    
    # Search for videos
    videos = db.session.query(Video).filter(
        Video.is_active == True,
        db.or_(
            Video.title.ilike(f"%{query}%"),
            Video.description.ilike(f"%{query}%"),
            Video.tags_json.ilike(f"%{query}%")
        )
    ).order_by(Video.created_at.desc()).all()
    
    return render_template('showbox/search_results.html',
                          query=query,
                          videos=videos)

def init_views(app):
    """Initialize views with the Flask app"""
    # Register the custom filters blueprint
    app.register_blueprint(bp)
    
    # Register routes
    app.add_url_rule('/', 'index', index)
    app.add_url_rule('/video/<int:video_id>', 'video_detail', video_detail)
    app.add_url_rule('/category/<int:category_id>', 'category_detail', category_detail)
    app.add_url_rule('/video/<int:video_id>/view', 'increment_view', increment_view, methods=['POST'])
    app.add_url_rule('/search', 'search', search)
    
    # Error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('showbox/error.html', 
                              error_code=404, 
                              error_message="Page not found"), 404
    
    @app.errorhandler(500)
    def server_error(e):
        return render_template('showbox/error.html',
                              error_code=500,
                              error_message="Server error"), 500