"""
Video API endpoints
"""
import logging
from flask import Blueprint, jsonify, request, current_app, abort
from flask_login import current_user

from backend.models.video import Video
from backend.models.category import Category
from backend.models.setting import Setting
from backend.core.utils import slugify

logger = logging.getLogger(__name__)

videos_bp = Blueprint('videos', __name__, url_prefix='/api/v1/videos')

@videos_bp.route('', methods=['GET'])
def get_videos():
    """Get a list of videos with pagination and filtering"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Limit per_page to avoid overloading the server
    per_page = min(per_page, 50)
    
    # Get filter parameters
    category_slug = request.args.get('category')
    trending = request.args.get('trending', '').lower() == 'true'
    newest = request.args.get('newest', '').lower() == 'true'
    search_query = request.args.get('q', '')
    
    # Build the query
    query = Video.query.filter_by(is_active=True)
    
    # Apply filters
    if category_slug:
        category = Category.query.filter_by(slug=category_slug, is_active=True).first()
        if not category:
            return jsonify({
                'success': False,
                'error': 'Category not found'
            }), 404
        query = query.filter_by(category_id=category.id)
    
    if trending:
        query = query.filter_by(is_trending=True).order_by(Video.views.desc())
    elif newest:
        query = query.order_by(Video.created_at.desc())
    else:
        query = query.order_by(Video.created_at.desc())
    
    if search_query and len(search_query) >= 3:
        query = query.filter(Video.title.ilike(f'%{search_query}%'))
    
    # Execute the query with pagination
    videos_page = query.paginate(page=page, per_page=per_page, error_out=False)
    
    # Format results
    videos_data = []
    for video in videos_page.items:
        videos_data.append({
            'id': video.id,
            'title': video.title,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat() if video.created_at else None,
            'processed_at': video.processed_at.isoformat() if video.processed_at else None,
            'slug': slugify(video.title),
            'category': {
                'id': video.category.id,
                'name': video.category.name,
                'slug': video.category.slug
            } if video.category else None,
            'tags': video.get_tags(),
            'is_featured': video.is_featured,
            'is_trending': video.is_trending
        })
    
    return jsonify({
        'success': True,
        'videos': videos_data,
        'pagination': {
            'page': videos_page.page,
            'per_page': videos_page.per_page,
            'total': videos_page.total,
            'pages': videos_page.pages,
            'has_next': videos_page.has_next,
            'has_prev': videos_page.has_prev,
            'next_num': videos_page.next_num if videos_page.has_next else None,
            'prev_num': videos_page.prev_num if videos_page.has_prev else None
        }
    })

@videos_bp.route('/<int:video_id>', methods=['GET'])
def get_video(video_id):
    """Get a specific video by ID"""
    video = Video.query.filter_by(id=video_id, is_active=True).first()
    if not video:
        return jsonify({
            'success': False,
            'error': 'Video not found'
        }), 404
    
    # Increment view count
    video.views += 1
    current_app.db.session.commit()
    
    # Get related videos
    if video.category_id:
        related_videos = Video.query.filter(
            Video.category_id == video.category_id,
            Video.id != video.id,
            Video.is_active == True
        ).order_by(Video.views.desc()).limit(8).all()
    else:
        related_videos = Video.query.filter(
            Video.id != video.id,
            Video.is_active == True
        ).order_by(Video.views.desc()).limit(8).all()
    
    # Format related videos
    related_videos_data = []
    for related in related_videos:
        related_videos_data.append({
            'id': related.id,
            'title': related.title,
            'thumbnail_url': related.thumbnail_url,
            'duration': related.duration,
            'views': related.views,
            'slug': slugify(related.title),
            'category': {
                'id': related.category.id,
                'name': related.category.name,
                'slug': related.category.slug
            } if related.category else None,
        })
    
    # Return the video details
    return jsonify({
        'success': True,
        'video': {
            'id': video.id,
            'title': video.title,
            'source_platform': video.source_platform,
            'source_id': video.source_id,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'views': video.views,
            'likes': video.likes,
            'embed_code': video.embed_code,
            'streamtape_url': video.streamtape_url,
            'streamtape_id': video.streamtape_id,
            'created_at': video.created_at.isoformat() if video.created_at else None,
            'processed_at': video.processed_at.isoformat() if video.processed_at else None,
            'slug': slugify(video.title),
            'category': {
                'id': video.category.id,
                'name': video.category.name,
                'slug': video.category.slug
            } if video.category else None,
            'tags': video.get_tags(),
            'is_featured': video.is_featured,
            'is_trending': video.is_trending,
            'seo_title': video.seo_title,
            'seo_description': video.seo_description
        },
        'related_videos': related_videos_data
    })

@videos_bp.route('/<int:video_id>/like', methods=['POST'])
def like_video(video_id):
    """Increment like count for a video"""
    video = Video.query.filter_by(id=video_id, is_active=True).first()
    if not video:
        return jsonify({
            'success': False,
            'error': 'Video not found'
        }), 404
    
    # Increment like count
    video.likes += 1
    current_app.db.session.commit()
    
    return jsonify({
        'success': True,
        'likes': video.likes
    })

@videos_bp.route('/<int:video_id>/view', methods=['POST'])
def view_video(video_id):
    """Increment view count for a video"""
    video = Video.query.filter_by(id=video_id, is_active=True).first()
    if not video:
        return jsonify({
            'success': False,
            'error': 'Video not found'
        }), 404
    
    # Increment view count
    video.views += 1
    current_app.db.session.commit()
    
    return jsonify({
        'success': True,
        'views': video.views
    })

@videos_bp.route('/trending', methods=['GET'])
def get_trending_videos():
    """Get trending videos"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Limit per_page to avoid overloading the server
    per_page = min(per_page, 50)
    
    # Get trending videos
    trending_videos = Video.query.filter_by(
        is_trending=True, 
        is_active=True
    ).order_by(Video.views.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Format results
    videos_data = []
    for video in trending_videos.items:
        videos_data.append({
            'id': video.id,
            'title': video.title,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat() if video.created_at else None,
            'slug': slugify(video.title),
            'category': {
                'id': video.category.id,
                'name': video.category.name,
                'slug': video.category.slug
            } if video.category else None,
        })
    
    return jsonify({
        'success': True,
        'videos': videos_data,
        'pagination': {
            'page': trending_videos.page,
            'per_page': trending_videos.per_page,
            'total': trending_videos.total,
            'pages': trending_videos.pages,
            'has_next': trending_videos.has_next,
            'has_prev': trending_videos.has_prev,
            'next_num': trending_videos.next_num if trending_videos.has_next else None,
            'prev_num': trending_videos.prev_num if trending_videos.has_prev else None
        }
    })

@videos_bp.route('/newest', methods=['GET'])
def get_newest_videos():
    """Get newest videos"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Limit per_page to avoid overloading the server
    per_page = min(per_page, 50)
    
    # Get newest videos
    newest_videos = Video.query.filter_by(
        is_active=True
    ).order_by(Video.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Format results
    videos_data = []
    for video in newest_videos.items:
        videos_data.append({
            'id': video.id,
            'title': video.title,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat() if video.created_at else None,
            'slug': slugify(video.title),
            'category': {
                'id': video.category.id,
                'name': video.category.name,
                'slug': video.category.slug
            } if video.category else None,
        })
    
    return jsonify({
        'success': True,
        'videos': videos_data,
        'pagination': {
            'page': newest_videos.page,
            'per_page': newest_videos.per_page,
            'total': newest_videos.total,
            'pages': newest_videos.pages,
            'has_next': newest_videos.has_next,
            'has_prev': newest_videos.has_prev,
            'next_num': newest_videos.next_num if newest_videos.has_next else None,
            'prev_num': newest_videos.prev_num if newest_videos.has_prev else None
        }
    })

@videos_bp.route('/featured', methods=['GET'])
def get_featured_videos():
    """Get featured videos"""
    limit = request.args.get('limit', 8, type=int)
    
    # Limit to avoid overloading the server
    limit = min(limit, 50)
    
    # Get featured videos
    featured_videos = Video.query.filter_by(
        is_featured=True, 
        is_active=True
    ).order_by(Video.created_at.desc()).limit(limit).all()
    
    # Format results
    videos_data = []
    for video in featured_videos:
        videos_data.append({
            'id': video.id,
            'title': video.title,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat() if video.created_at else None,
            'slug': slugify(video.title),
            'category': {
                'id': video.category.id,
                'name': video.category.name,
                'slug': video.category.slug
            } if video.category else None,
        })
    
    return jsonify({
        'success': True,
        'videos': videos_data
    })
"""
Video API endpoints
"""
from flask import Blueprint, jsonify, request
from backend.models import Video, Category

bp = Blueprint('videos', __name__)

@bp.route('/')
def get_videos():
    """Get videos with filtering and pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        category = request.args.get('category')
        search = request.args.get('search')
        
        query = Video.query.filter_by(status='active')
        
        if category:
            query = query.join(Category).filter(Category.name == category)
        
        if search:
            query = query.filter(Video.title.contains(search))
        
        videos = query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'videos': [{
                'id': video.id,
                'title': video.title,
                'description': video.description,
                'thumbnail_url': video.thumbnail_url,
                'embed_code': video.embed_code,
                'duration': video.duration,
                'view_count': video.view_count,
                'created_at': video.created_at.isoformat()
            } for video in videos.items],
            'total': videos.total,
            'pages': videos.pages,
            'current_page': page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:video_id>')
def get_video(video_id):
    """Get single video details"""
    try:
        video = Video.query.get_or_404(video_id)
        return jsonify({
            'id': video.id,
            'title': video.title,
            'description': video.description,
            'thumbnail_url': video.thumbnail_url,
            'embed_code': video.embed_code,
            'duration': video.duration,
            'view_count': video.view_count,
            'source_platform': video.source_platform,
            'source_id': video.source_id,
            'created_at': video.created_at.isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:video_id>/view', methods=['POST'])
def increment_view(video_id):
    """Increment video view count"""
    try:
        video = Video.query.get_or_404(video_id)
        video.view_count = (video.view_count or 0) + 1
        from backend.models import db
        db.session.commit()
        return jsonify({'view_count': video.view_count})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
