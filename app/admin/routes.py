"""
Admin panel routes
"""
from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from app.admin import bp
from app.models import Video, Category, Tag, User, ProcessingQueue, Subscription, Payment, db
from app.tasks.video_tasks import fetch_external_videos
from app.tasks.ai_tasks import generate_seo_content


def admin_required(f):
    """Decorator to require admin access"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard"""
    # Statistics
    stats = {
        'total_videos': Video.query.count(),
        'active_videos': Video.query.filter_by(is_active=True).count(),
        'premium_videos': Video.query.filter_by(is_premium=True).count(),
        'total_users': User.query.count(),
        'active_subscriptions': Subscription.query.filter_by(status='active').count(),
        'pending_tasks': ProcessingQueue.query.filter_by(status='pending').count(),
        'processing_tasks': ProcessingQueue.query.filter_by(status='processing').count()
    }
    
    # Recent activity
    recent_videos = Video.query.order_by(Video.created_at.desc()).limit(5).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_payments = Payment.query.filter_by(status='completed').order_by(Payment.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                          stats=stats,
                          recent_videos=recent_videos,
                          recent_users=recent_users,
                          recent_payments=recent_payments)


@bp.route('/videos')
@login_required
@admin_required
def videos():
    """Video management"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', 'all')
    
    # Base query
    query = Video.query
    
    # Apply filters
    if status == 'active':
        query = query.filter_by(is_active=True)
    elif status == 'inactive':
        query = query.filter_by(is_active=False)
    elif status == 'premium':
        query = query.filter_by(is_premium=True)
    elif status == 'processing':
        query = query.filter_by(is_processing=True)
    
    # Paginate
    videos_pagination = query.order_by(Video.created_at.desc()).paginate(
        page=page,
        per_page=25,
        error_out=False
    )
    
    return render_template('admin/videos.html',
                          videos=videos_pagination.items,
                          pagination=videos_pagination,
                          current_status=status)


@bp.route('/video/<int:video_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_video(video_id):
    """Edit video details"""
    video = Video.query.get_or_404(video_id)
    categories = Category.query.filter_by(is_active=True).all()
    
    if request.method == 'POST':
        video.title = request.form.get('title', video.title)
        video.description = request.form.get('description', video.description)
        video.seo_title = request.form.get('seo_title', video.seo_title)
        video.seo_description = request.form.get('seo_description', video.seo_description)
        video.category_id = request.form.get('category_id', type=int)
        video.is_active = request.form.get('is_active', type=bool)
        video.is_featured = request.form.get('is_featured', type=bool)
        video.is_premium = request.form.get('is_premium', type=bool)
        video.is_exclusive = request.form.get('is_exclusive', type=bool)
        
        # Handle tags
        tags_input = request.form.get('tags', '')
        if tags_input:
            tag_names = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
            video.tags.clear()
            
            for tag_name in tag_names:
                tag = Tag.query.filter_by(name=tag_name).first()
                if not tag:
                    tag = Tag(name=tag_name, slug=tag_name.lower().replace(' ', '-'))
                    db.session.add(tag)
                video.tags.append(tag)
        
        db.session.commit()
        flash('Video updated successfully', 'success')
        return redirect(url_for('admin.videos'))
    
    return render_template('admin/edit_video.html',
                          video=video,
                          categories=categories)


@bp.route('/video/<int:video_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_video(video_id):
    """Delete video"""
    video = Video.query.get_or_404(video_id)
    db.session.delete(video)
    db.session.commit()
    
    flash('Video deleted successfully', 'success')
    return redirect(url_for('admin.videos'))


@bp.route('/categories')
@login_required
@admin_required
def categories():
    """Category management"""
    categories = Category.query.order_by(Category.name).all()
    return render_template('admin/categories.html', categories=categories)


@bp.route('/categories/add', methods=['POST'])
@login_required
@admin_required
def add_category():
    """Add new category"""
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    
    if not name:
        flash('Category name is required', 'error')
        return redirect(url_for('admin.categories'))
    
    # Generate slug
    slug = name.lower().replace(' ', '-').replace('_', '-')
    
    # Check if category exists
    if Category.query.filter_by(name=name).first():
        flash('Category already exists', 'error')
        return redirect(url_for('admin.categories'))
    
    category = Category(
        name=name,
        slug=slug,
        description=description
    )
    
    db.session.add(category)
    db.session.commit()
    
    flash('Category added successfully', 'success')
    return redirect(url_for('admin.categories'))


@bp.route('/fetch-videos', methods=['GET', 'POST'])
@login_required
@admin_required
def fetch_videos():
    """Fetch videos from external sources"""
    categories = Category.query.filter_by(is_active=True).all()
    
    if request.method == 'POST':
        source = request.form.get('source')
        search_query = request.form.get('search_query', '')
        category_id = request.form.get('category_id', type=int)
        limit = request.form.get('limit', 20, type=int)
        
        # Create search parameters
        search_params = {
            'query': search_query,
            'category_id': category_id,
            'limit': min(limit, 50)  # Cap at 50
        }
        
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
        
        flash(f'Video fetch from {source} queued successfully', 'success')
        return redirect(url_for('admin.queue'))
    
    return render_template('admin/fetch_videos.html', categories=categories)


@bp.route('/queue')
@login_required
@admin_required
def queue():
    """Processing queue management"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', 'all')
    
    # Base query
    query = ProcessingQueue.query
    
    # Apply filters
    if status != 'all':
        query = query.filter_by(status=status)
    
    # Paginate
    queue_pagination = query.order_by(ProcessingQueue.created_at.desc()).paginate(
        page=page,
        per_page=25,
        error_out=False
    )
    
    return render_template('admin/queue.html',
                          queue_items=queue_pagination.items,
                          pagination=queue_pagination,
                          current_status=status)


@bp.route('/queue/<int:queue_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_queue_item(queue_id):
    """Delete queue item"""
    queue_item = ProcessingQueue.query.get_or_404(queue_id)
    
    # Cancel Celery task if still running
    if queue_item.task_id and queue_item.status in ['pending', 'processing']:
        from app.tasks.celery import make_celery
        celery = make_celery()
        celery.control.revoke(queue_item.task_id, terminate=True)
    
    db.session.delete(queue_item)
    db.session.commit()
    
    flash('Queue item deleted successfully', 'success')
    return redirect(url_for('admin.queue'))


@bp.route('/users')
@login_required
@admin_required
def users():
    """User management"""
    page = request.args.get('page', 1, type=int)
    
    users_pagination = User.query.order_by(User.created_at.desc()).paginate(
        page=page,
        per_page=25,
        error_out=False
    )
    
    return render_template('admin/users.html',
                          users=users_pagination.items,
                          pagination=users_pagination)


@bp.route('/subscriptions')
@login_required
@admin_required
def subscriptions():
    """Subscription management"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', 'all')
    
    # Base query
    query = Subscription.query.join(User)
    
    # Apply filters
    if status != 'all':
        query = query.filter(Subscription.status == status)
    
    # Paginate
    subscriptions_pagination = query.order_by(Subscription.created_at.desc()).paginate(
        page=page,
        per_page=25,
        error_out=False
    )
    
    return render_template('admin/subscriptions.html',
                          subscriptions=subscriptions_pagination.items,
                          pagination=subscriptions_pagination,
                          current_status=status)


@bp.route('/api/stats')
@login_required
@admin_required
def api_stats():
    """API endpoint for dashboard stats"""
    stats = {
        'videos': {
            'total': Video.query.count(),
            'active': Video.query.filter_by(is_active=True).count(),
            'premium': Video.query.filter_by(is_premium=True).count(),
            'processing': Video.query.filter_by(is_processing=True).count()
        },
        'users': {
            'total': User.query.count(),
            'active': User.query.filter_by(is_active=True).count()
        },
        'revenue': {
            'total_payments': Payment.query.filter_by(status='completed').count(),
            'active_subscriptions': Subscription.query.filter_by(status='active').count()
        },
        'queue': {
            'pending': ProcessingQueue.query.filter_by(status='pending').count(),
            'processing': ProcessingQueue.query.filter_by(status='processing').count(),
            'failed': ProcessingQueue.query.filter_by(status='failed').count()
        }
    }
    
    return jsonify(stats)