"""
Admin API endpoints
"""
from flask import jsonify, request, Blueprint
from flask_login import login_required, current_user
from datetime import datetime

from backend.app import db
from backend.models.video import Video
from backend.models.category import Category
from backend.models.processing_queue import ProcessingQueue
from backend.models.setting import Setting
from backend.models.monetization import MonetizationLink, Conversion
from backend.models.user import User
from backend.core.security import verify_admin_access
from backend.services.video_service import fetch_new_videos, process_video_queue

# Create admin API blueprint
admin_api = Blueprint('admin_api', __name__)


@admin_api.before_request
def require_admin():
    """Require admin access for all admin API routes"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403


@admin_api.route('/api/admin/fetch-videos', methods=['POST'])
@login_required
def admin_fetch_videos():
    """Manually trigger video fetching"""
    try:
        count = request.json.get('count', 10) if request.json else 10
        videos = fetch_new_videos(limit=count)
        return jsonify({
            'success': True,
            'message': f'Added {len(videos)} videos to the processing queue',
            'videos': videos
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error fetching videos: {str(e)}'
        }), 500


@admin_api.route('/api/admin/process-queue', methods=['POST'])
@login_required
def admin_process_queue():
    """Manually trigger queue processing"""
    try:
        processed = process_video_queue()
        return jsonify({
            'success': True,
            'message': f'Processed {processed} videos from the queue',
            'count': processed
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error processing queue: {str(e)}'
        }), 500


@admin_api.route('/api/admin/videos', methods=['GET'])
@login_required
def admin_get_videos():
    """Get videos for admin with all information"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Apply filters
    query = Video.query
    
    category_id = request.args.get('category_id', type=int)
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    is_active = request.args.get('is_active')
    if is_active is not None:
        query = query.filter_by(is_active=is_active == '1')
    
    is_featured = request.args.get('is_featured')
    if is_featured is not None:
        query = query.filter_by(is_featured=is_featured == '1')
    
    is_trending = request.args.get('is_trending')
    if is_trending is not None:
        query = query.filter_by(is_trending=is_trending == '1')
    
    search = request.args.get('search')
    if search:
        query = query.filter(Video.title.ilike(f'%{search}%'))
    
    # Apply sorting
    sort = request.args.get('sort', 'newest')
    if sort == 'newest':
        query = query.order_by(Video.created_at.desc())
    elif sort == 'oldest':
        query = query.order_by(Video.created_at.asc())
    elif sort == 'title':
        query = query.order_by(Video.title.asc())
    elif sort == 'views':
        query = query.order_by(Video.views.desc())
    elif sort == 'likes':
        query = query.order_by(Video.likes.desc())
    
    # Paginate
    videos = query.paginate(page=page, per_page=per_page)
    
    # Format response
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
            'source_platform': video.source_platform,
            'source_id': video.source_id,
            'source_url': video.source_url,
            'thumbnail_url': video.thumbnail_url,
            'streamtape_url': video.streamtape_url,
            'streamtape_id': video.streamtape_id,
            'embed_code': video.embed_code,
            'category_id': video.category_id,
            'category_name': video.category.name if video.category else None,
            'tags': video.get_tags(),
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat() if video.created_at else None,
            'processed_at': video.processed_at.isoformat() if video.processed_at else None,
            'is_active': video.is_active,
            'is_featured': video.is_featured,
            'is_trending': video.is_trending,
            'seo_title': video.seo_title,
            'seo_description': video.seo_description,
            'has_monetization': video.monetizations.count() > 0
        })
    
    return jsonify(result)


@admin_api.route('/api/admin/videos/<int:video_id>', methods=['PUT'])
@login_required
def admin_update_video(video_id):
    """Update video information"""
    video = Video.query.get_or_404(video_id)
    data = request.json
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Update fields
    if 'title' in data:
        video.title = data['title']
    
    if 'category_id' in data:
        # Validate category exists
        if data['category_id']:
            category = Category.query.get(data['category_id'])
            if not category:
                return jsonify({'error': 'Invalid category ID'}), 400
        video.category_id = data['category_id']
    
    if 'tags' in data:
        video.set_tags(data['tags'])
    
    if 'is_active' in data:
        video.is_active = data['is_active']
    
    if 'is_featured' in data:
        video.is_featured = data['is_featured']
    
    if 'is_trending' in data:
        video.is_trending = data['is_trending']
    
    if 'seo_title' in data:
        video.seo_title = data['seo_title']
    
    if 'seo_description' in data:
        video.seo_description = data['seo_description']
    
    db.session.commit()
    
    # Regenerate SEO content if needed
    if 'regenerate_seo' in data and data['regenerate_seo']:
        video.generate_seo_content()
        db.session.commit()
    
    # Format response
    result = {
        'id': video.id,
        'title': video.title,
        'category_id': video.category_id,
        'category_name': video.category.name if video.category else None,
        'tags': video.get_tags(),
        'is_active': video.is_active,
        'is_featured': video.is_featured,
        'is_trending': video.is_trending,
        'seo_title': video.seo_title,
        'seo_description': video.seo_description
    }
    
    return jsonify(result)


@admin_api.route('/api/admin/videos/<int:video_id>', methods=['DELETE'])
@login_required
def admin_delete_video(video_id):
    """Delete a video"""
    video = Video.query.get_or_404(video_id)
    
    # Delete monetization settings first
    for monetization in video.monetizations:
        db.session.delete(monetization)
    
    # Delete conversions related to this video
    Conversion.query.filter_by(video_id=video_id).delete()
    
    # Delete the video
    db.session.delete(video)
    db.session.commit()
    
    return jsonify({'message': 'Video deleted successfully'})


@admin_api.route('/api/admin/queue', methods=['GET'])
@login_required
def admin_get_queue():
    """Get the processing queue"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Apply filters
    query = ProcessingQueue.query
    
    status = request.args.get('status')
    if status:
        query = query.filter_by(status=status)
    
    # Apply sorting
    sort = request.args.get('sort', 'newest')
    if sort == 'newest':
        query = query.order_by(ProcessingQueue.created_at.desc())
    elif sort == 'oldest':
        query = query.order_by(ProcessingQueue.created_at.asc())
    elif sort == 'updated':
        query = query.order_by(ProcessingQueue.updated_at.desc())
    
    # Paginate
    queue_items = query.paginate(page=page, per_page=per_page)
    
    # Format response
    result = {
        'items': [],
        'meta': {
            'current_page': queue_items.page,
            'total_pages': queue_items.pages,
            'total_items': queue_items.total,
            'per_page': per_page
        }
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
            'created_at': item.created_at.isoformat() if item.created_at else None,
            'updated_at': item.updated_at.isoformat() if item.updated_at else None
        })
    
    return jsonify(result)


@admin_api.route('/api/admin/queue/<int:queue_id>/retry', methods=['POST'])
@login_required
def admin_retry_queue_item(queue_id):
    """Retry a failed queue item"""
    queue_item = ProcessingQueue.query.get_or_404(queue_id)
    
    if queue_item.status not in ['failed', 'pending']:
        return jsonify({'error': 'Can only retry failed or pending items'}), 400
    
    # Reset status and increment attempts
    queue_item.status = 'pending'
    queue_item.attempts += 1
    queue_item.error = None
    queue_item.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'id': queue_item.id,
        'status': queue_item.status,
        'attempts': queue_item.attempts,
        'updated_at': queue_item.updated_at.isoformat() if queue_item.updated_at else None
    })


@admin_api.route('/api/admin/queue/<int:queue_id>', methods=['DELETE'])
@login_required
def admin_delete_queue_item(queue_id):
    """Delete a queue item"""
    queue_item = ProcessingQueue.query.get_or_404(queue_id)
    
    db.session.delete(queue_item)
    db.session.commit()
    
    return jsonify({'message': 'Queue item deleted successfully'})


@admin_api.route('/api/admin/settings', methods=['GET'])
@login_required
def admin_get_settings():
    """Get application settings"""
    # Query all settings
    settings = Setting.query.all()
    result = {}
    
    for setting in settings:
        result[setting.key] = {
            'value': setting.value,
            'description': setting.description
        }
    
    return jsonify(result)


@admin_api.route('/api/admin/settings', methods=['PUT'])
@login_required
def admin_update_settings():
    """Update application settings"""
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    updated = []
    
    for key, value in data.items():
        setting_value = value
        setting_desc = None
        
        # If value is a dict with value and description
        if isinstance(value, dict) and 'value' in value:
            setting_value = value['value']
            if 'description' in value:
                setting_desc = value['description']
        
        Setting.set(key, setting_value, setting_desc)
        updated.append(key)
    
    return jsonify({
        'message': f'Updated {len(updated)} settings',
        'updated': updated
    })


@admin_api.route('/api/admin/stats', methods=['GET'])
@login_required
def admin_get_stats():
    """Get application statistics"""
    # General stats
    total_videos = Video.query.count()
    active_videos = Video.query.filter_by(is_active=True).count()
    total_views = db.session.query(db.func.sum(Video.views)).scalar() or 0
    total_likes = db.session.query(db.func.sum(Video.likes)).scalar() or 0
    total_users = User.query.count()
    
    # Queue stats
    total_queue = ProcessingQueue.query.count()
    pending_queue = ProcessingQueue.query.filter_by(status='pending').count()
    processing_queue = ProcessingQueue.query.filter_by(status='processing').count()
    completed_queue = ProcessingQueue.query.filter_by(status='completed').count()
    failed_queue = ProcessingQueue.query.filter_by(status='failed').count()
    
    # Video stats by category
    categories = Category.query.all()
    category_stats = []
    
    for category in categories:
        count = Video.query.filter_by(category_id=category.id).count()
        if count > 0:
            category_stats.append({
                'id': category.id,
                'name': category.name,
                'count': count
            })
    
    # Video stats by platform
    platform_stats = db.session.query(
        Video.source_platform,
        db.func.count(Video.id)
    ).group_by(Video.source_platform).all()
    
    platforms = []
    for platform, count in platform_stats:
        platforms.append({
            'platform': platform,
            'count': count
        })
    
    # Recent activities (newest videos and queue items)
    recent_videos = Video.query.order_by(Video.created_at.desc()).limit(5).all()
    recent_videos_list = []
    
    for video in recent_videos:
        recent_videos_list.append({
            'id': video.id,
            'title': video.title,
            'created_at': video.created_at.isoformat() if video.created_at else None
        })
    
    recent_queue = ProcessingQueue.query.order_by(
        ProcessingQueue.updated_at.desc()
    ).limit(5).all()
    recent_queue_list = []
    
    for item in recent_queue:
        recent_queue_list.append({
            'id': item.id,
            'source_id': item.source_id,
            'status': item.status,
            'updated_at': item.updated_at.isoformat() if item.updated_at else None
        })
    
    # Monetization stats
    total_clicks = Conversion.query.filter_by(event_type='click').count()
    total_conversions = Conversion.query.filter_by(event_type='conversion').count()
    
    conversion_rate = 0
    if total_clicks > 0:
        conversion_rate = (total_conversions / total_clicks) * 100
    
    return jsonify({
        'general': {
            'total_videos': total_videos,
            'active_videos': active_videos,
            'total_views': total_views,
            'total_likes': total_likes,
            'total_users': total_users
        },
        'queue': {
            'total': total_queue,
            'pending': pending_queue,
            'processing': processing_queue,
            'completed': completed_queue,
            'failed': failed_queue
        },
        'categories': category_stats,
        'platforms': platforms,
        'recent': {
            'videos': recent_videos_list,
            'queue': recent_queue_list
        },
        'monetization': {
            'total_clicks': total_clicks,
            'total_conversions': total_conversions,
            'conversion_rate': conversion_rate
        }
    })
"""
Admin API endpoints
"""
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from backend.models import User, Video, Category, get_model_stats

bp = Blueprint('admin', __name__)

@bp.before_request
@login_required
def require_admin():
    """Require admin access for all endpoints"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403

@bp.route('/stats')
def get_stats():
    """Get admin statistics"""
    try:
        stats = get_model_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/users')
def get_users():
    """Get all users"""
    try:
        users = User.query.all()
        return jsonify([{
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'is_admin': user.is_admin,
            'is_active': user.is_active,
            'created_at': user.created_at.isoformat()
        } for user in users])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/videos')
def get_videos():
    """Get all videos with pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        videos = Video.query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'videos': [{
                'id': video.id,
                'title': video.title,
                'source_platform': video.source_platform,
                'status': video.status,
                'created_at': video.created_at.isoformat()
            } for video in videos.items],
            'total': videos.total,
            'pages': videos.pages,
            'current_page': page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
