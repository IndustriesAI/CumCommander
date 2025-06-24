"""
Main application routes
"""
from flask import render_template, request, jsonify, redirect, url_for, abort
from flask_login import current_user
from app.main import bp
from app.models import Video, Category, Tag, db
from app.models.monetization import has_premium_access, has_video_access


@bp.route('/')
def index():
    """Homepage with featured and trending videos"""
    # Get featured videos
    featured_videos = Video.query.filter_by(
        is_active=True, 
        is_featured=True
    ).limit(8).all()
    
    # Get trending videos
    trending_videos = Video.query.filter_by(
        is_active=True,
        is_trending=True
    ).limit(12).all()
    
    # Get recent videos
    recent_videos = Video.query.filter_by(
        is_active=True
    ).order_by(Video.created_at.desc()).limit(16).all()
    
    # Get categories for navigation
    categories = Category.query.filter_by(is_active=True).limit(10).all()
    
    return render_template('showbox/index.html',
                          featured_videos=featured_videos,
                          trending_videos=trending_videos,
                          recent_videos=recent_videos,
                          categories=categories)


@bp.route('/videos')
def videos():
    """Videos listing page with filters and pagination"""
    page = request.args.get('page', 1, type=int)
    category_id = request.args.get('category', type=int)
    sort = request.args.get('sort', 'recent')
    premium_only = request.args.get('premium', False, type=bool)
    
    # Base query
    query = Video.query.filter_by(is_active=True)
    
    # Apply filters
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if premium_only:
        query = query.filter_by(is_premium=True)
    
    # Apply sorting
    if sort == 'recent':
        query = query.order_by(Video.created_at.desc())
    elif sort == 'popular':
        query = query.order_by(Video.views.desc())
    elif sort == 'featured':
        query = query.filter_by(is_featured=True).order_by(Video.created_at.desc())
    elif sort == 'trending':
        query = query.filter_by(is_trending=True).order_by(Video.views.desc())
    
    # Paginate results
    videos_pagination = query.paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template('showbox/videos.html',
                          videos=videos_pagination.items,
                          pagination=videos_pagination,
                          categories=categories,
                          current_category=category_id,
                          current_sort=sort)


@bp.route('/video/<int:video_id>')
def video_detail(video_id):
    """Video detail page"""
    video = Video.query.get_or_404(video_id)
    
    if not video.is_active:
        abort(404)
    
    # Check access permissions
    user_has_access = True
    if video.is_premium or video.is_exclusive:
        if current_user.is_authenticated:
            user_has_access = (
                current_user.has_premium_access() or 
                current_user.has_video_access(video_id)
            )
        else:
            user_has_access = False
    
    # Increment view count if user has access
    if user_has_access:
        video.increment_views()
        db.session.commit()
    
    # Get related videos
    related_videos = Video.query.filter(
        Video.id != video_id,
        Video.is_active == True,
        Video.category_id == video.category_id
    ).limit(8).all()
    
    return render_template('showbox/video_detail.html',
                          video=video,
                          related_videos=related_videos,
                          user_has_access=user_has_access)


@bp.route('/category/<slug>')
def category_videos(slug):
    """Videos by category slug"""
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    page = request.args.get('page', 1, type=int)
    sort = request.args.get('sort', 'recent')
    
    # Base query for category
    query = Video.query.filter_by(
        category_id=category.id,
        is_active=True
    )
    
    # Apply sorting
    if sort == 'recent':
        query = query.order_by(Video.created_at.desc())
    elif sort == 'popular':
        query = query.order_by(Video.views.desc())
    elif sort == 'featured':
        query = query.filter_by(is_featured=True).order_by(Video.created_at.desc())
    
    # Paginate results
    videos_pagination = query.paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    return render_template('showbox/category_videos.html',
                          category=category,
                          videos=videos_pagination.items,
                          pagination=videos_pagination,
                          current_sort=sort)


@bp.route('/search')
def search():
    """Search videos"""
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    
    if not query:
        return render_template('showbox/search.html', videos=[], query=query)
    
    # Full text search
    search_results = Video.query.filter(
        Video.is_active == True,
        db.or_(
            Video.title.ilike(f'%{query}%'),
            Video.description.ilike(f'%{query}%'),
            Video.seo_title.ilike(f'%{query}%')
        )
    ).order_by(Video.views.desc())
    
    # Paginate results
    videos_pagination = search_results.paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    
    return render_template('showbox/search.html',
                          videos=videos_pagination.items,
                          pagination=videos_pagination,
                          query=query)


@bp.route('/api/video/<int:video_id>/access')
def check_video_access(video_id):
    """API endpoint to check video access"""
    if not current_user.is_authenticated:
        return jsonify({'has_access': False, 'reason': 'not_authenticated'})
    
    video = Video.query.get_or_404(video_id)
    
    if not (video.is_premium or video.is_exclusive):
        return jsonify({'has_access': True})
    
    has_access = (
        current_user.has_premium_access() or 
        current_user.has_video_access(video_id)
    )
    
    return jsonify({
        'has_access': has_access,
        'is_premium': video.is_premium,
        'is_exclusive': video.is_exclusive,
        'price_tier': video.get_price_tier()
    })


@bp.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'cum-commander',
        'version': '1.0.0'
    })