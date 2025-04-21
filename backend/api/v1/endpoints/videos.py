"""
Videos API endpoints
"""
from flask import jsonify, request, Blueprint
from flask_login import login_required, current_user

from backend.app import db
from backend.models.video import Video
from backend.models.category import Category
from backend.models.processing_queue import ProcessingQueue
from backend.core.security import verify_admin_access

# Create videos blueprint
videos_api = Blueprint('videos_api', __name__)


@videos_api.route('/api/videos', methods=['GET'])
def get_videos():
    """Get a list of videos with pagination and filtering"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 24, type=int)
    category_id = request.args.get('category_id', type=int)
    featured = request.args.get('featured', type=int)
    trending = request.args.get('trending', type=int)
    
    # Build the query
    query = Video.query.filter_by(is_active=True)
    
    # Apply filters
    if category_id:
        query = query.filter_by(category_id=category_id)
    if featured:
        query = query.filter_by(is_featured=True)
    if trending:
        query = query.filter_by(is_trending=True)
    
    # Apply sorting
    sort = request.args.get('sort', 'newest')
    if sort == 'newest':
        query = query.order_by(Video.created_at.desc())
    elif sort == 'views':
        query = query.order_by(Video.views.desc())
    elif sort == 'likes':
        query = query.order_by(Video.likes.desc())
    
    # Paginate
    videos = query.paginate(page=page, per_page=per_page)
    
    # Format the response
    result = {
        'videos': [],
        'meta': {
            'current_page': videos.page,
            'total_pages': videos.pages,
            'total_items': videos.total,
            'per_page': per_page
        }
    }
    
    for video in videos.items:
        result['videos'].append({
            'id': video.id,
            'title': video.title,
            'duration': video.duration,
            'thumbnail_url': video.thumbnail_url,
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat() if video.created_at else None,
            'category': {
                'id': video.category.id,
                'name': video.category.name,
                'slug': video.category.slug
            } if video.category else None,
            'is_featured': video.is_featured,
            'is_trending': video.is_trending
        })
    
    return jsonify(result)


@videos_api.route('/api/categories', methods=['GET'])
def get_categories():
    """Get list of categories"""
    categories = Category.query.filter_by(is_active=True).all()
    result = []
    
    for category in categories:
        result.append({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description
        })
    
    return jsonify(result)


@videos_api.route('/api/videos/<int:video_id>', methods=['GET'])
def get_video(video_id):
    """Get a specific video by ID"""
    video = Video.query.get_or_404(video_id)
    
    # Increment view count
    video.views += 1
    db.session.commit()
    
    # Format response
    result = {
        'id': video.id,
        'title': video.title,
        'duration': video.duration,
        'source_url': video.source_url,
        'thumbnail_url': video.thumbnail_url,
        'streamtape_url': video.streamtape_url,
        'embed_code': video.embed_code,
        'views': video.views,
        'likes': video.likes,
        'created_at': video.created_at.isoformat() if video.created_at else None,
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
    }
    
    return jsonify(result)


@videos_api.route('/api/videos/<int:video_id>/like', methods=['POST'])
def like_video(video_id):
    """Increment like count for a video"""
    video = Video.query.get_or_404(video_id)
    
    # Increment likes
    video.likes += 1
    db.session.commit()
    
    return jsonify({
        'id': video.id,
        'likes': video.likes
    })


@videos_api.route('/api/search', methods=['GET'])
def search():
    """Search for videos"""
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 24, type=int)
    
    if not query:
        return jsonify({
            'videos': [],
            'meta': {
                'current_page': 1,
                'total_pages': 0,
                'total_items': 0,
                'per_page': per_page
            }
        })
    
    # Simple search - in a real app, consider using full-text search
    search_term = f'%{query}%'
    videos = Video.query.filter(
        Video.title.ilike(search_term),
        Video.is_active == True
    ).order_by(Video.created_at.desc()).paginate(
        page=page, 
        per_page=per_page
    )
    
    # Format the response
    result = {
        'videos': [],
        'meta': {
            'current_page': videos.page,
            'total_pages': videos.pages,
            'total_items': videos.total,
            'per_page': per_page,
            'query': query
        }
    }
    
    for video in videos.items:
        result['videos'].append({
            'id': video.id,
            'title': video.title,
            'duration': video.duration,
            'thumbnail_url': video.thumbnail_url,
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat() if video.created_at else None,
            'category': {
                'id': video.category.id,
                'name': video.category.name,
                'slug': video.category.slug
            } if video.category else None,
            'is_featured': video.is_featured,
            'is_trending': video.is_trending
        })
    
    return jsonify(result)