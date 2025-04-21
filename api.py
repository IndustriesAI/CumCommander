import logging
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from models import Video, Category, ProcessingQueue, Setting
from utils import RedTubeAPI, StreamTapeAPI, process_video_queue, fetch_new_videos

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__)

@api_bp.route('/videos', methods=['GET'])
def get_videos():
    """Get a list of videos with pagination and filtering"""
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    category_id = request.args.get('category_id')
    category_slug = request.args.get('category_slug')
    is_featured = request.args.get('featured', '').lower() == 'true'
    is_trending = request.args.get('trending', '').lower() == 'true'
    search_query = request.args.get('q')
    
    # Build query
    query = Video.query.filter_by(is_active=True)
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if category_slug:
        category = Category.query.filter_by(slug=category_slug).first()
        if category:
            query = query.filter_by(category_id=category.id)
    
    if is_featured:
        query = query.filter_by(is_featured=True)
    
    if is_trending:
        query = query.filter_by(is_trending=True)
    
    if search_query:
        query = query.filter(Video.title.ilike(f'%{search_query}%'))
    
    # Paginate results
    videos = query.order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    
    # Format response
    result = {
        'videos': [],
        'total': videos.total,
        'pages': videos.pages,
        'current_page': videos.page
    }
    
    for video in videos.items:
        category = Category.query.get(video.category_id) if video.category_id else None
        result['videos'].append({
            'id': video.id,
            'title': video.title,
            'duration': video.duration,
            'thumbnail_url': video.thumbnail_url,
            'streamtape_url': video.streamtape_url,
            'streamtape_id': video.streamtape_id,
            'embed_code': video.embed_code,
            'category': category.name if category else None,
            'category_slug': category.slug if category else None,
            'tags': video.get_tags(),
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat(),
            'is_featured': video.is_featured,
            'is_trending': video.is_trending
        })
    
    return jsonify(result)

@api_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get list of categories"""
    categories = Category.query.filter_by(is_active=True).all()
    result = []
    
    for category in categories:
        # Count videos in category
        video_count = Video.query.filter_by(category_id=category.id, is_active=True).count()
        
        result.append({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
            'video_count': video_count
        })
    
    return jsonify({'categories': result})

@api_bp.route('/video/<int:video_id>', methods=['GET'])
def get_video(video_id):
    """Get a specific video by ID"""
    video = Video.query.get_or_404(video_id)
    
    if not video.is_active:
        return jsonify({'error': 'Video not found'}), 404
    
    # Increment view count
    video.views += 1
    db.session.commit()
    
    # Get related videos
    related_videos = []
    if video.category_id:
        related = Video.query.filter(
            Video.category_id == video.category_id,
            Video.id != video.id,
            Video.is_active == True
        ).order_by(Video.created_at.desc()).limit(6).all()
        
        for rel_video in related:
            related_videos.append({
                'id': rel_video.id,
                'title': rel_video.title,
                'thumbnail_url': rel_video.thumbnail_url,
                'duration': rel_video.duration
            })
    
    # Get category
    category = Category.query.get(video.category_id) if video.category_id else None
    
    result = {
        'id': video.id,
        'title': video.title,
        'duration': video.duration,
        'thumbnail_url': video.thumbnail_url,
        'streamtape_url': video.streamtape_url,
        'streamtape_id': video.streamtape_id,
        'embed_code': video.embed_code,
        'category': category.name if category else None,
        'category_slug': category.slug if category else None,
        'tags': video.get_tags(),
        'views': video.views,
        'likes': video.likes,
        'created_at': video.created_at.isoformat(),
        'is_featured': video.is_featured,
        'is_trending': video.is_trending,
        'related_videos': related_videos
    }
    
    return jsonify(result)

@api_bp.route('/video/<int:video_id>/like', methods=['POST'])
def like_video(video_id):
    """Increment like count for a video"""
    video = Video.query.get_or_404(video_id)
    
    if not video.is_active:
        return jsonify({'error': 'Video not found'}), 404
    
    # Increment like count
    video.likes += 1
    db.session.commit()
    
    return jsonify({'success': True, 'likes': video.likes})

@api_bp.route('/search', methods=['GET'])
def search():
    """Search for videos"""
    query = request.args.get('q', '')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    
    if not query:
        return jsonify({'error': 'No search query provided'}), 400
    
    # Search in video titles
    videos = Video.query.filter(
        Video.title.ilike(f'%{query}%'),
        Video.is_active == True
    ).order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    
    # Format response
    result = {
        'videos': [],
        'total': videos.total,
        'pages': videos.pages,
        'current_page': videos.page,
        'query': query
    }
    
    for video in videos.items:
        category = Category.query.get(video.category_id) if video.category_id else None
        result['videos'].append({
            'id': video.id,
            'title': video.title,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'category': category.name if category else None,
            'category_slug': category.slug if category else None,
            'views': video.views,
            'created_at': video.created_at.isoformat()
        })
    
    return jsonify(result)

# Admin API endpoints
@api_bp.route('/admin/fetch-videos', methods=['POST'])
@login_required
def admin_fetch_videos():
    """Manually trigger video fetching"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Run in a separate thread to avoid blocking
    import threading
    thread = threading.Thread(target=fetch_new_videos)
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'Video fetching started'})

@api_bp.route('/admin/process-queue', methods=['POST'])
@login_required
def admin_process_queue():
    """Manually trigger queue processing"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Run in a separate thread to avoid blocking
    import threading
    thread = threading.Thread(target=process_video_queue)
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'Queue processing started'})

@api_bp.route('/admin/videos', methods=['GET'])
@login_required
def admin_get_videos():
    """Get videos for admin with all information"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    
    # Get all videos including inactive ones
    videos = Video.query.order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    
    # Format response
    result = {
        'videos': [],
        'total': videos.total,
        'pages': videos.pages,
        'current_page': videos.page
    }
    
    for video in videos.items:
        category = Category.query.get(video.category_id) if video.category_id else None
        result['videos'].append({
            'id': video.id,
            'source_id': video.source_id,
            'source_platform': video.source_platform,
            'title': video.title,
            'duration': video.duration,
            'source_url': video.source_url,
            'thumbnail_url': video.thumbnail_url,
            'streamtape_url': video.streamtape_url,
            'streamtape_id': video.streamtape_id,
            'embed_code': video.embed_code,
            'category': category.name if category else None,
            'category_id': video.category_id,
            'tags': video.get_tags(),
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat(),
            'processed_at': video.processed_at.isoformat() if video.processed_at else None,
            'is_active': video.is_active,
            'is_featured': video.is_featured,
            'is_trending': video.is_trending
        })
    
    return jsonify(result)

@api_bp.route('/admin/video/<int:video_id>', methods=['PUT'])
@login_required
def admin_update_video(video_id):
    """Update video information"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    video = Video.query.get_or_404(video_id)
    data = request.json
    
    # Update fields
    if 'title' in data:
        video.title = data['title']
    
    if 'category_id' in data:
        video.category_id = data['category_id']
    
    if 'tags' in data:
        video.set_tags(data['tags'])
    
    if 'is_active' in data:
        video.is_active = data['is_active']
    
    if 'is_featured' in data:
        video.is_featured = data['is_featured']
    
    if 'is_trending' in data:
        video.is_trending = data['is_trending']
    
    db.session.commit()
    
    return jsonify({'success': True})

@api_bp.route('/admin/video/<int:video_id>', methods=['DELETE'])
@login_required
def admin_delete_video(video_id):
    """Delete a video"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    video = Video.query.get_or_404(video_id)
    db.session.delete(video)
    db.session.commit()
    
    return jsonify({'success': True})

@api_bp.route('/admin/queue', methods=['GET'])
@login_required
def admin_get_queue():
    """Get the processing queue"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    status = request.args.get('status')
    
    # Build query
    query = ProcessingQueue.query
    
    if status:
        query = query.filter_by(status=status)
    
    # Paginate results
    queue_items = query.order_by(ProcessingQueue.created_at.desc()).paginate(page=page, per_page=per_page)
    
    # Format response
    result = {
        'items': [],
        'total': queue_items.total,
        'pages': queue_items.pages,
        'current_page': queue_items.page
    }
    
    for item in queue_items.items:
        result['items'].append({
            'id': item.id,
            'source_id': item.source_id,
            'source_platform': item.source_platform,
            'source_url': item.source_url,
            'status': item.status,
            'error': item.error,
            'attempts': item.attempts,
            'created_at': item.created_at.isoformat(),
            'updated_at': item.updated_at.isoformat()
        })
    
    return jsonify(result)

@api_bp.route('/admin/queue/<int:queue_id>/retry', methods=['POST'])
@login_required
def admin_retry_queue_item(queue_id):
    """Retry a failed queue item"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    queue_item = ProcessingQueue.query.get_or_404(queue_id)
    
    # Reset status to pending
    queue_item.status = 'pending'
    queue_item.error = None
    queue_item.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'success': True})

@api_bp.route('/admin/queue/<int:queue_id>', methods=['DELETE'])
@login_required
def admin_delete_queue_item(queue_id):
    """Delete a queue item"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    queue_item = ProcessingQueue.query.get_or_404(queue_id)
    db.session.delete(queue_item)
    db.session.commit()
    
    return jsonify({'success': True})

@api_bp.route('/admin/settings', methods=['GET'])
@login_required
def admin_get_settings():
    """Get application settings"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    settings = Setting.query.all()
    result = {}
    
    for setting in settings:
        result[setting.key] = {
            'value': setting.value,
            'description': setting.description
        }
    
    return jsonify({'settings': result})

@api_bp.route('/admin/settings', methods=['PUT'])
@login_required
def admin_update_settings():
    """Update application settings"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    
    for key, value in data.items():
        setting = Setting.query.filter_by(key=key).first()
        if setting:
            setting.value = value
    
    db.session.commit()
    
    return jsonify({'success': True})

@api_bp.route('/admin/categories', methods=['GET'])
@login_required
def admin_get_categories():
    """Get all categories for admin"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    categories = Category.query.all()
    result = []
    
    for category in categories:
        # Count videos in category
        video_count = Video.query.filter_by(category_id=category.id).count()
        
        result.append({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
            'is_active': category.is_active,
            'created_at': category.created_at.isoformat(),
            'video_count': video_count
        })
    
    return jsonify({'categories': result})

@api_bp.route('/admin/category', methods=['POST'])
@login_required
def admin_create_category():
    """Create a new category"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    
    if not data.get('name'):
        return jsonify({'error': 'Category name is required'}), 400
    
    # Check if category already exists
    existing = Category.query.filter_by(name=data['name']).first()
    if existing:
        return jsonify({'error': 'Category already exists'}), 409
    
    # Create slug from name
    from utils import slugify
    slug = data.get('slug') or slugify(data['name'])
    
    # Create category
    category = Category(
        name=data['name'],
        slug=slug,
        description=data.get('description')
    )
    
    db.session.add(category)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'category': {
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
            'is_active': category.is_active,
            'created_at': category.created_at.isoformat()
        }
    })

@api_bp.route('/admin/category/<int:category_id>', methods=['PUT'])
@login_required
def admin_update_category(category_id):
    """Update a category"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    category = Category.query.get_or_404(category_id)
    data = request.json
    
    # Update fields
    if 'name' in data:
        category.name = data['name']
    
    if 'slug' in data:
        category.slug = data['slug']
    elif 'name' in data:
        # Auto-generate slug if name changes
        from utils import slugify
        category.slug = slugify(data['name'])
    
    if 'description' in data:
        category.description = data['description']
    
    if 'is_active' in data:
        category.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({'success': True})

@api_bp.route('/admin/category/<int:category_id>', methods=['DELETE'])
@login_required
def admin_delete_category(category_id):
    """Delete a category"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    category = Category.query.get_or_404(category_id)
    
    # Check if category has videos
    video_count = Video.query.filter_by(category_id=category.id).count()
    if video_count > 0:
        return jsonify({'error': f'Cannot delete category with {video_count} videos'}), 400
    
    db.session.delete(category)
    db.session.commit()
    
    return jsonify({'success': True})

@api_bp.route('/admin/stats', methods=['GET'])
@login_required
def admin_get_stats():
    """Get application statistics"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Count videos
    total_videos = Video.query.count()
    active_videos = Video.query.filter_by(is_active=True).count()
    featured_videos = Video.query.filter_by(is_featured=True).count()
    trending_videos = Video.query.filter_by(is_trending=True).count()
    
    # Count categories
    total_categories = Category.query.count()
    active_categories = Category.query.filter_by(is_active=True).count()
    
    # Count queue items
    total_queue = ProcessingQueue.query.count()
    pending_queue = ProcessingQueue.query.filter_by(status='pending').count()
    processing_queue = ProcessingQueue.query.filter_by(status='processing').count()
    completed_queue = ProcessingQueue.query.filter_by(status='completed').count()
    failed_queue = ProcessingQueue.query.filter_by(status='failed').count()
    
    # Get top categories
    top_categories = []
    categories = Category.query.all()
    
    for category in categories:
        count = Video.query.filter_by(category_id=category.id).count()
        top_categories.append({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'count': count
        })
    
    top_categories.sort(key=lambda x: x['count'], reverse=True)
    top_categories = top_categories[:5]
    
    return jsonify({
        'videos': {
            'total': total_videos,
            'active': active_videos,
            'featured': featured_videos,
            'trending': trending_videos
        },
        'categories': {
            'total': total_categories,
            'active': active_categories,
            'top': top_categories
        },
        'queue': {
            'total': total_queue,
            'pending': pending_queue,
            'processing': processing_queue,
            'completed': completed_queue,
            'failed': failed_queue
        }
    })
