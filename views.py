"""
VibeStream - Main Views Routes
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, jsonify
from flask_login import login_required, current_user
from sqlalchemy import desc
from models import db, Video, Category, Setting
import math

# Create blueprint
views_bp = Blueprint('views', __name__)

@views_bp.route('/')
def index():
    """Homepage with featured videos"""
    # Get videos per page setting
    videos_per_page = int(Setting.get('videos_per_page', 24))
    
    # Get featured videos
    featured_videos = Video.query.filter_by(is_active=True, is_featured=True) \
        .order_by(desc(Video.created_at)) \
        .limit(8) \
        .all()
    
    # Get trending videos
    trending_videos = Video.query.filter_by(is_active=True, is_trending=True) \
        .order_by(desc(Video.views)) \
        .limit(8) \
        .all()
    
    # Get newest videos
    newest_videos = Video.query.filter_by(is_active=True) \
        .order_by(desc(Video.created_at)) \
        .limit(8) \
        .all()
    
    # Get categories
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        'index.html', 
        featured_videos=featured_videos,
        trending_videos=trending_videos,
        newest_videos=newest_videos,
        categories=categories,
        title="VibeStream - Video Content Aggregation"
    )

@views_bp.route('/watch/<int:video_id>/<slug>')
def watch(video_id, slug):
    """Video watch page with monetization"""
    # Get video
    video = Video.query.filter_by(id=video_id, is_active=True).first_or_404()
    
    # Increment view count (in a real app, this should be done more carefully)
    video.views += 1
    db.session.commit()
    
    # Get related videos
    related_videos = Video.query.filter(
        Video.is_active == True,
        Video.id != video_id
    )
    
    # Filter by category if available
    if video.category_id:
        related_videos = related_videos.filter(Video.category_id == video.category_id)
    
    # Limit and order related videos
    related_videos = related_videos.order_by(db.func.random()).limit(6).all()
    
    # Get monetizations
    monetizations = []
    for m in video.monetizations:
        if m.is_active:
            monetization = {
                'type': m.monetization_type,
                'ad_frequency': m.ad_frequency
            }
            
            if m.primary_link:
                monetization['primary_link'] = {
                    'name': m.primary_link.name,
                    'url': m.primary_link.get_redirect_url(source_video_id=video.id)
                }
            
            if m.secondary_link:
                monetization['secondary_link'] = {
                    'name': m.secondary_link.name,
                    'url': m.secondary_link.get_redirect_url(source_video_id=video.id)
                }
            
            monetizations.append(monetization)
            break  # Just use the first active monetization
    
    return render_template(
        'watch.html',
        video=video,
        related_videos=related_videos,
        monetizations=monetizations,
        title=f"{video.title} - VibeStream",
        meta_description=video.seo_description
    )

@views_bp.route('/category/<slug>')
def category(slug):
    """Category page with videos"""
    # Get category
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    videos_per_page = int(Setting.get('videos_per_page', 24))
    
    # Get videos for this category
    videos_query = Video.query.filter_by(category_id=category.id, is_active=True)
    total_videos = videos_query.count()
    total_pages = math.ceil(total_videos / videos_per_page)
    
    # Apply pagination
    videos = videos_query.order_by(desc(Video.created_at)) \
        .offset((page - 1) * videos_per_page) \
        .limit(videos_per_page) \
        .all()
    
    return render_template(
        'category.html',
        category=category,
        videos=videos,
        page=page,
        total_pages=total_pages,
        total_videos=total_videos,
        title=f"{category.name} Videos - VibeStream",
        meta_description=f"Watch high-quality {category.name} videos on VibeStream. Browse our collection of {category.name} content."
    )

@views_bp.route('/trending')
def trending():
    """Trending videos page"""
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    videos_per_page = int(Setting.get('videos_per_page', 24))
    
    # Get trending videos
    videos_query = Video.query.filter_by(is_active=True, is_trending=True)
    total_videos = videos_query.count()
    total_pages = math.ceil(total_videos / videos_per_page)
    
    # Apply pagination
    videos = videos_query.order_by(desc(Video.views)) \
        .offset((page - 1) * videos_per_page) \
        .limit(videos_per_page) \
        .all()
    
    return render_template(
        'trending.html',
        videos=videos,
        page=page,
        total_pages=total_pages,
        total_videos=total_videos,
        title="Trending Videos - VibeStream",
        meta_description="Browse the most popular trending videos on VibeStream. Find what everyone is watching right now."
    )

@views_bp.route('/newest')
def newest():
    """Newest videos page"""
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    videos_per_page = int(Setting.get('videos_per_page', 24))
    
    # Get newest videos
    videos_query = Video.query.filter_by(is_active=True)
    total_videos = videos_query.count()
    total_pages = math.ceil(total_videos / videos_per_page)
    
    # Apply pagination
    videos = videos_query.order_by(desc(Video.created_at)) \
        .offset((page - 1) * videos_per_page) \
        .limit(videos_per_page) \
        .all()
    
    return render_template(
        'newest.html',
        videos=videos,
        page=page,
        total_pages=total_pages,
        total_videos=total_videos,
        title="Newest Videos - VibeStream",
        meta_description="Check out the latest videos added to VibeStream. Fresh content updated regularly."
    )

@views_bp.route('/search')
def search():
    """Search results page"""
    # Get search query
    query = request.args.get('q', '')
    if not query:
        return redirect(url_for('views.index'))
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    videos_per_page = int(Setting.get('videos_per_page', 24))
    
    # Search for videos
    videos_query = Video.query.filter(
        Video.is_active == True,
        db.or_(
            Video.title.ilike(f'%{query}%'),
            Video.tags.ilike(f'%{query}%')
        )
    )
    
    total_videos = videos_query.count()
    total_pages = math.ceil(total_videos / videos_per_page)
    
    # Apply pagination
    videos = videos_query.order_by(desc(Video.created_at)) \
        .offset((page - 1) * videos_per_page) \
        .limit(videos_per_page) \
        .all()
    
    return render_template(
        'search.html',
        videos=videos,
        query=query,
        page=page,
        total_pages=total_pages,
        total_videos=total_videos,
        title=f"Search: {query} - VibeStream",
        meta_description=f"Search results for '{query}' on VibeStream. Find the best videos matching your search."
    )

# Template filter for formatting time
@views_bp.app_template_filter('format_duration')
def format_duration(seconds):
    """Format seconds to HH:MM:SS"""
    if not seconds:
        return "00:00"
    
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    seconds = seconds % 60
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    else:
        return f"{minutes:02d}:{seconds:02d}"