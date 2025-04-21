import logging
import uuid
from datetime import datetime
from flask import Blueprint, render_template, abort, request, current_app
from models import Video, Category, MonetizationLink, VideoMonetization, Setting, GeoTargeting
from utils import get_client_ip, get_country_from_ip

logger = logging.getLogger(__name__)

views_bp = Blueprint('views', __name__)

@views_bp.route('/')
def index():
    """Homepage with featured videos"""
    # Get featured/trending videos
    featured_videos = Video.query.filter_by(is_featured=True, is_active=True).order_by(
        Video.created_at.desc()).limit(8).all()
    
    trending_videos = Video.query.filter_by(is_trending=True, is_active=True).order_by(
        Video.views.desc()).limit(8).all()
    
    newest_videos = Video.query.filter_by(is_active=True).order_by(
        Video.created_at.desc()).limit(12).all()
    
    # Get popular categories
    categories = Category.query.filter_by(is_active=True).order_by(
        Category.id).all()
    
    return render_template(
        'index.html',
        featured_videos=featured_videos,
        trending_videos=trending_videos,
        newest_videos=newest_videos,
        categories=categories,
        now=datetime.utcnow()
    )

@views_bp.route('/watch/<int:video_id>/<path:slug>')
def watch(video_id, slug):
    """Video watch page with monetization"""
    # Get video
    video = Video.query.filter_by(id=video_id, is_active=True).first_or_404()
    
    # Increment view count
    video.views += 1
    current_app.db.session.commit()
    
    # Get monetization settings
    monetization_settings = VideoMonetization.query.filter_by(video_id=video_id).first()
    
    # Default monetization settings
    monetization_enabled = Setting.get('monetization_enabled', 'true') == 'true'
    monetization_type = Setting.get('monetization_type', 'both')
    ad_frequency = int(Setting.get('ad_refresh_rate', '60'))
    
    # Override with video-specific settings if available
    if monetization_settings:
        if not monetization_settings.is_active:
            monetization_enabled = False
        else:
            monetization_type = monetization_settings.monetization_type
            ad_frequency = monetization_settings.ad_frequency
    
    # If monetization is disabled, use default settings
    if not monetization_enabled:
        monetization_type = 'none'
    
    # Get related videos
    if video.category_id:
        related_videos = Video.query.filter(
            Video.category_id == video.category_id,
            Video.id != video.id,
            Video.is_active == True
        ).order_by(Video.views.desc()).limit(6).all()
    else:
        related_videos = Video.query.filter(
            Video.id != video.id,
            Video.is_active == True
        ).order_by(Video.views.desc()).limit(6).all()
    
    # Get popular categories for footer
    popular_categories = Category.query.filter_by(is_active=True).order_by(
        Category.id).limit(5).all()
    
    # Generate monetization links
    primary_link_url = "#"
    secondary_link_url = "#"
    tracking_id = str(uuid.uuid4())[:8]
    
    if monetization_enabled and monetization_type in ['links', 'both']:
        # Get client country for geo-targeting
        client_ip = get_client_ip()
        country_code = get_country_from_ip(client_ip)
        
        # Try to get geo-targeted link first
        primary_link = GeoTargeting.get_link_for_country(country_code)
        
        # If no geo-targeted link or video has specific settings
        if not primary_link and monetization_settings and monetization_settings.primary_link_id:
            primary_link = monetization_settings.primary_link
        
        # Fallback to first active link
        if not primary_link:
            primary_link = MonetizationLink.query.filter_by(is_active=True).first()
        
        # Get secondary link
        secondary_link = None
        if monetization_settings and monetization_settings.secondary_link_id:
            secondary_link = monetization_settings.secondary_link
        
        # Fallback to another active link
        if not secondary_link and primary_link:
            secondary_link = MonetizationLink.query.filter(
                MonetizationLink.id != primary_link.id,
                MonetizationLink.is_active == True
            ).first()
        
        # Generate redirect URLs
        if primary_link:
            primary_link_url = f"/monetization/redirect/{tracking_id}?lid={primary_link.id}&vid={video.id}&c=primary"
        
        if secondary_link:
            secondary_link_url = f"/monetization/redirect/{tracking_id}?lid={secondary_link.id}&vid={video.id}&c=secondary"
    
    return render_template(
        'watch.html',
        video=video,
        related_videos=related_videos,
        popular_categories=popular_categories,
        monetization_enabled=monetization_enabled,
        monetization_type=monetization_type,
        ad_frequency=ad_frequency,
        primary_link_url=primary_link_url,
        secondary_link_url=secondary_link_url,
        tracking_id=tracking_id,
        now=datetime.utcnow()
    )

@views_bp.route('/category/<path:slug>')
def category(slug):
    """Category page with videos"""
    # Get category
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    # Get videos in this category
    page = request.args.get('page', 1, type=int)
    per_page = int(Setting.get('videos_per_page', '20'))
    
    videos = Video.query.filter_by(
        category_id=category.id,
        is_active=True
    ).order_by(Video.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get popular categories for sidebar
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        'category.html',
        category=category,
        videos=videos,
        categories=categories,
        now=datetime.utcnow()
    )

@views_bp.route('/trending')
def trending():
    """Trending videos page"""
    # Get trending videos
    page = request.args.get('page', 1, type=int)
    per_page = int(Setting.get('videos_per_page', '20'))
    
    videos = Video.query.filter_by(
        is_trending=True,
        is_active=True
    ).order_by(Video.views.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get popular categories for sidebar
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        'trending.html',
        videos=videos,
        categories=categories,
        now=datetime.utcnow()
    )

@views_bp.route('/newest')
def newest():
    """Newest videos page"""
    # Get newest videos
    page = request.args.get('page', 1, type=int)
    per_page = int(Setting.get('videos_per_page', '20'))
    
    videos = Video.query.filter_by(
        is_active=True
    ).order_by(Video.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get popular categories for sidebar
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        'newest.html',
        videos=videos,
        categories=categories,
        now=datetime.utcnow()
    )

@views_bp.route('/search')
def search():
    """Search results page"""
    query = request.args.get('q', '')
    
    if not query or len(query) < 3:
        abort(400, description="Search query must be at least 3 characters")
    
    # Get search results
    page = request.args.get('page', 1, type=int)
    per_page = int(Setting.get('videos_per_page', '20'))
    
    videos = Video.query.filter(
        Video.title.ilike(f'%{query}%'),
        Video.is_active == True
    ).order_by(Video.views.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get popular categories for sidebar
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        'search.html',
        query=query,
        videos=videos,
        categories=categories,
        now=datetime.utcnow()
    )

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