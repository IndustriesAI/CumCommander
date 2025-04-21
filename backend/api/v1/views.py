"""
Main application views
"""
from flask import Blueprint, render_template, redirect, url_for, request, current_app

from backend.app import db
from backend.models.video import Video
from backend.models.category import Category
from backend.models.setting import Setting

# Create views blueprint
views_bp = Blueprint('views', __name__)


@views_bp.route('/')
def index():
    """Homepage with featured videos"""
    # Get featured videos
    featured_videos = Video.query.filter_by(
        is_active=True, 
        is_featured=True
    ).order_by(Video.created_at.desc()).limit(8).all()
    
    # Get categories
    categories = Category.query.filter_by(is_active=True).all()
    
    # Get trending videos
    trending_videos = Video.query.filter_by(
        is_active=True, 
        is_trending=True
    ).order_by(Video.views.desc()).limit(12).all()
    
    # Get newest videos
    newest_videos = Video.query.filter_by(
        is_active=True
    ).order_by(Video.created_at.desc()).limit(12).all()
    
    return render_template(
        'index.html',
        featured_videos=featured_videos,
        trending_videos=trending_videos,
        newest_videos=newest_videos,
        categories=categories
    )


@views_bp.route('/watch/<int:video_id>/<slug>')
def watch(video_id, slug):
    """Video watch page with monetization"""
    video = Video.query.get_or_404(video_id)
    
    # Update view count
    video.views += 1
    db.session.commit()
    
    # Get related videos
    related_videos = []
    if video.category:
        related_videos = Video.query.filter(
            Video.category_id == video.category_id,
            Video.id != video.id,
            Video.is_active == True
        ).order_by(Video.created_at.desc()).limit(6).all()
    
    # If not enough related videos, add some recent ones
    if len(related_videos) < 6:
        more_videos = Video.query.filter(
            Video.id != video.id,
            Video.is_active == True
        ).order_by(Video.created_at.desc()).limit(6 - len(related_videos)).all()
        related_videos.extend(more_videos)
    
    # Get video monetization settings
    monetization = None
    if video.monetizations.first():
        monetization = video.monetizations.first()
    
    return render_template(
        'watch.html',
        video=video,
        related_videos=related_videos,
        monetization=monetization
    )


@views_bp.route('/category/<slug>')
def category(slug):
    """Category page with videos"""
    category = Category.query.filter_by(slug=slug).first_or_404()
    
    page = request.args.get('page', 1, type=int)
    per_page = int(Setting.get('videos_per_page', 24))
    
    videos = Video.query.filter_by(
        category_id=category.id,
        is_active=True
    ).order_by(Video.created_at.desc()).paginate(
        page=page, 
        per_page=per_page
    )
    
    return render_template(
        'category.html',
        category=category,
        videos=videos
    )


@views_bp.route('/trending')
def trending():
    """Trending videos page"""
    page = request.args.get('page', 1, type=int)
    per_page = int(Setting.get('videos_per_page', 24))
    
    videos = Video.query.filter_by(
        is_active=True,
        is_trending=True
    ).order_by(Video.views.desc()).paginate(
        page=page, 
        per_page=per_page
    )
    
    return render_template(
        'trending.html',
        videos=videos
    )


@views_bp.route('/newest')
def newest():
    """Newest videos page"""
    page = request.args.get('page', 1, type=int)
    per_page = int(Setting.get('videos_per_page', 24))
    
    videos = Video.query.filter_by(
        is_active=True
    ).order_by(Video.created_at.desc()).paginate(
        page=page, 
        per_page=per_page
    )
    
    return render_template(
        'newest.html',
        videos=videos
    )


@views_bp.route('/search')
def search():
    """Search results page"""
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = int(Setting.get('videos_per_page', 24))
    
    if not query:
        return redirect(url_for('views.index'))
    
    # Simple search - in a real app, consider using full-text search
    search_term = f'%{query}%'
    videos = Video.query.filter(
        Video.title.ilike(search_term),
        Video.is_active == True
    ).order_by(Video.created_at.desc()).paginate(
        page=page, 
        per_page=per_page
    )
    
    return render_template(
        'search.html',
        query=query,
        videos=videos
    )


# Template filters
@views_bp.app_template_filter('format_duration')
def format_duration(seconds):
    """Format seconds to HH:MM:SS"""
    if not seconds:
        return '00:00'
        
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    if hours:
        return f"{int(hours):02}:{int(minutes):02}:{int(seconds):02}"
    else:
        return f"{int(minutes):02}:{int(seconds):02}"