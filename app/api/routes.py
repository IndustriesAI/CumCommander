"""
API routes for external integrations
"""
from flask import request, jsonify, abort
from flask_login import login_required, current_user
from functools import wraps
from app.api import bp
from app.models import Video, Category, Tag, ProcessingQueue, db
from app.tasks.video_tasks import process_video_upload, fetch_external_videos
from app.tasks.ai_tasks import generate_seo_content


def api_key_required(f):
    """Decorator to require API key authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key') or request.args.get('api_key')
        # For now, use admin authentication instead of separate API keys
        if not current_user.is_authenticated or not current_user.is_admin:
            return jsonify({'error': 'API key required'}), 401
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/videos', methods=['GET'])
def get_videos():
    """Get videos list with pagination and filters"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    category_id = request.args.get('category_id', type=int)
    is_premium = request.args.get('is_premium', type=bool)
    is_featured = request.args.get('is_featured', type=bool)
    
    # Base query
    query = Video.query.filter_by(is_active=True)
    
    # Apply filters
    if category_id:
        query = query.filter_by(category_id=category_id)
    if is_premium is not None:
        query = query.filter_by(is_premium=is_premium)
    if is_featured is not None:
        query = query.filter_by(is_featured=is_featured)
    
    # Paginate
    videos_pagination = query.order_by(Video.created_at.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    
    return jsonify({
        'videos': [video.to_dict() for video in videos_pagination.items],
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': videos_pagination.total,
            'pages': videos_pagination.pages,
            'has_next': videos_pagination.has_next,
            'has_prev': videos_pagination.has_prev
        }
    })


@bp.route('/videos/<int:video_id>', methods=['GET'])
def get_video(video_id):
    """Get single video details"""
    video = Video.query.get_or_404(video_id)
    
    if not video.is_active:
        abort(404)
    
    return jsonify(video.to_dict())


@bp.route('/videos/search', methods=['GET'])
def search_videos():
    """Search videos"""
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    
    if not query:
        return jsonify({'error': 'Search query required'}), 400
    
    # Search videos
    search_results = Video.query.filter(
        Video.is_active == True,
        db.or_(
            Video.title.ilike(f'%{query}%'),
            Video.description.ilike(f'%{query}%'),
            Video.seo_title.ilike(f'%{query}%')
        )
    ).order_by(Video.views.desc())
    
    # Paginate
    videos_pagination = search_results.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    
    return jsonify({
        'query': query,
        'videos': [video.to_dict() for video in videos_pagination.items],
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': videos_pagination.total,
            'pages': videos_pagination.pages
        }
    })


@bp.route('/categories', methods=['GET'])
def get_categories():
    """Get categories list"""
    categories = Category.query.filter_by(is_active=True).all()
    
    return jsonify({
        'categories': [
            {
                'id': cat.id,
                'name': cat.name,
                'slug': cat.slug,
                'description': cat.description,
                'video_count': cat.videos.filter_by(is_active=True).count()
            }
            for cat in categories
        ]
    })


@bp.route('/tags', methods=['GET'])
def get_tags():
    """Get tags list"""
    category_id = request.args.get('category_id', type=int)
    
    if category_id:
        # Get tags for specific category
        tags = db.session.query(Tag).join(Tag.videos).filter(
            Video.category_id == category_id,
            Video.is_active == True
        ).distinct().all()
    else:
        # Get all tags
        tags = Tag.query.all()
    
    return jsonify({
        'tags': [
            {
                'id': tag.id,
                'name': tag.name,
                'slug': tag.slug,
                'video_count': tag.videos.filter_by(is_active=True).count()
            }
            for tag in tags
        ]
    })


@bp.route('/upload', methods=['POST'])
@login_required
@api_key_required
def upload_video():
    """Upload video via API"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    title = request.form.get('title')
    description = request.form.get('description', '')
    category_id = request.form.get('category_id', type=int)
    
    if not title:
        return jsonify({'error': 'Title is required'}), 400
    
    # Create video record
    video = Video(
        title=title,
        original_title=title,
        description=description,
        category_id=category_id,
        uploader_id=current_user.id,
        is_processing=True
    )
    
    db.session.add(video)
    db.session.flush()
    
    # Save uploaded file
    import os
    from werkzeug.utils import secure_filename
    
    filename = secure_filename(file.filename)
    upload_path = f"uploads/{video.id}_{filename}"
    file.save(upload_path)
    
    # Queue processing task
    task = process_video_upload.delay(video.id, {
        'file_path': upload_path,
        'original_filename': filename
    })
    
    # Create queue record
    queue_item = ProcessingQueue(
        task_id=task.id,
        task_type='video_upload',
        video_id=video.id,
        task_metadata={'filename': filename}
    )
    db.session.add(queue_item)
    db.session.commit()
    
    return jsonify({
        'video_id': video.id,
        'task_id': task.id,
        'status': 'processing',
        'message': 'Video upload queued for processing'
    }), 202


@bp.route('/fetch', methods=['POST'])
@login_required
@api_key_required
def fetch_videos():
    """Fetch videos from external sources"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'JSON data required'}), 400
    
    source = data.get('source')
    search_params = data.get('search_params', {})
    
    if not source:
        return jsonify({'error': 'Source is required'}), 400
    
    # Queue fetch task
    task = fetch_external_videos.delay(source, search_params)
    
    # Create queue record
    queue_item = ProcessingQueue(
        task_id=task.id,
        task_type='content_fetch',
        source=source,
        task_metadata=search_params
    )
    db.session.add(queue_item)
    db.session.commit()
    
    return jsonify({
        'task_id': task.id,
        'status': 'queued',
        'message': f'Video fetch from {source} queued successfully'
    }), 202


@bp.route('/tasks/<task_id>/status', methods=['GET'])
@login_required
@api_key_required
def get_task_status(task_id):
    """Get task status"""
    queue_item = ProcessingQueue.query.filter_by(task_id=task_id).first()
    
    if not queue_item:
        return jsonify({'error': 'Task not found'}), 404
    
    return jsonify(queue_item.to_dict())


@bp.route('/videos/<int:video_id>/optimize', methods=['POST'])
@login_required
@api_key_required
def optimize_video(video_id):
    """Trigger AI optimization for video"""
    video = Video.query.get_or_404(video_id)
    
    # Queue AI optimization task
    task = generate_seo_content.delay(video_id)
    
    # Create queue record
    queue_item = ProcessingQueue(
        task_id=task.id,
        task_type='ai_optimize',
        video_id=video_id,
        task_metadata={'optimization_type': 'seo'}
    )
    db.session.add(queue_item)
    db.session.commit()
    
    return jsonify({
        'task_id': task.id,
        'status': 'queued',
        'message': 'Video optimization queued successfully'
    }), 202