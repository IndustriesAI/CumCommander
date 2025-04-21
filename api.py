import logging
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, Video, Category, ProcessingQueue, Setting

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__)

@api_bp.route('/videos')
def get_videos():
    """Get a list of videos with pagination and filtering"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    category_slug = request.args.get('category')
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    # Base query
    query = Video.query.filter_by(is_active=True)
    
    # Apply filters
    if category_slug:
        category = Category.query.filter_by(slug=category_slug).first()
        if category:
            query = query.filter_by(category_id=category.id)
    
    # Apply sorting
    if sort_by == 'views':
        if sort_order == 'desc':
            query = query.order_by(Video.views.desc())
        else:
            query = query.order_by(Video.views)
    elif sort_by == 'likes':
        if sort_order == 'desc':
            query = query.order_by(Video.likes.desc())
        else:
            query = query.order_by(Video.likes)
    else:  # Default sort by created_at
        if sort_order == 'desc':
            query = query.order_by(Video.created_at.desc())
        else:
            query = query.order_by(Video.created_at)
    
    # Pagination
    videos_page = query.paginate(page=page, per_page=per_page, error_out=False)
    
    # Prepare response
    result = {
        'videos': [{
            'id': video.id,
            'title': video.title,
            'duration': video.duration,
            'thumbnail_url': video.thumbnail_url,
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat(),
            'category': video.category.name if video.category else None,
            'url': video.get_landing_page_url()
        } for video in videos_page.items],
        'pagination': {
            'total': videos_page.total,
            'pages': videos_page.pages,
            'current_page': videos_page.page,
            'per_page': videos_page.per_page,
            'has_next': videos_page.has_next,
            'has_prev': videos_page.has_prev
        }
    }
    
    return jsonify(result)

@api_bp.route('/categories')
def get_categories():
    """Get list of categories"""
    categories = Category.query.filter_by(is_active=True).all()
    
    result = [{
        'id': category.id,
        'name': category.name,
        'slug': category.slug,
        'description': category.description
    } for category in categories]
    
    return jsonify(result)

@api_bp.route('/videos/<int:video_id>')
def get_video(video_id):
    """Get a specific video by ID"""
    video = Video.query.filter_by(id=video_id, is_active=True).first_or_404()
    
    # Prepare related videos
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
    
    result = {
        'id': video.id,
        'title': video.title,
        'duration': video.duration,
        'thumbnail_url': video.thumbnail_url,
        'embed_code': video.embed_code,
        'streamtape_url': video.streamtape_url,
        'views': video.views,
        'likes': video.likes,
        'created_at': video.created_at.isoformat(),
        'category': {
            'id': video.category.id,
            'name': video.category.name,
            'slug': video.category.slug
        } if video.category else None,
        'tags': video.get_tags(),
        'related_videos': [{
            'id': rv.id,
            'title': rv.title,
            'duration': rv.duration,
            'thumbnail_url': rv.thumbnail_url,
            'views': rv.views,
            'url': rv.get_landing_page_url()
        } for rv in related_videos]
    }
    
    return jsonify(result)

@api_bp.route('/videos/<int:video_id>/like', methods=['POST'])
def like_video(video_id):
    """Increment like count for a video"""
    video = Video.query.filter_by(id=video_id, is_active=True).first_or_404()
    
    video.likes += 1
    db.session.commit()
    
    return jsonify({
        'success': True,
        'likes': video.likes
    })

@api_bp.route('/search')
def search():
    """Search for videos"""
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    if not query or len(query) < 3:
        return jsonify({
            'videos': [],
            'pagination': {
                'total': 0,
                'pages': 0,
                'current_page': page,
                'per_page': per_page,
                'has_next': False,
                'has_prev': False
            }
        })
    
    # Search videos
    videos_page = Video.query.filter(
        Video.title.ilike(f'%{query}%'),
        Video.is_active == True
    ).order_by(Video.views.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Prepare response
    result = {
        'videos': [{
            'id': video.id,
            'title': video.title,
            'duration': video.duration,
            'thumbnail_url': video.thumbnail_url,
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat(),
            'category': video.category.name if video.category else None,
            'url': video.get_landing_page_url()
        } for video in videos_page.items],
        'pagination': {
            'total': videos_page.total,
            'pages': videos_page.pages,
            'current_page': videos_page.page,
            'per_page': videos_page.per_page,
            'has_next': videos_page.has_next,
            'has_prev': videos_page.has_prev
        }
    }
    
    return jsonify(result)

# Admin API endpoints
@api_bp.route('/admin/fetch', methods=['POST'])
@login_required
def admin_fetch_videos():
    """Manually trigger video fetching"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    from utils import fetch_new_videos
    count = fetch_new_videos()
    
    return jsonify({
        'success': True,
        'message': f'Started fetching {count} new videos'
    })

@api_bp.route('/admin/process', methods=['POST'])
@login_required
def admin_process_queue():
    """Manually trigger queue processing"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    from utils import process_video_queue
    count = process_video_queue()
    
    return jsonify({
        'success': True,
        'message': f'Processing {count} videos in queue'
    })