import logging
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Video, Category, ProcessingQueue, Setting, MonetizationLink, GeoTargeting

logger = logging.getLogger(__name__)

admin_bp = Blueprint('admin', __name__)

# Admin authentication check
@admin_bp.before_request
def require_admin():
    if not current_user.is_authenticated or not current_user.is_admin:
        flash('You must be an admin to access this page', 'danger')
        return redirect(url_for('views.index'))

@admin_bp.route('/')
@login_required
def index():
    """Admin index route - redirect to dashboard"""
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    """Admin dashboard"""
    # Get some stats for the dashboard
    total_videos = Video.query.count()
    active_videos = Video.query.filter_by(is_active=True).count()
    pending_queue = ProcessingQueue.query.filter_by(status='pending').count()
    failed_queue = ProcessingQueue.query.filter_by(status='failed').count()
    
    return render_template(
        'admin/dashboard.html',
        total_videos=total_videos,
        active_videos=active_videos,
        pending_queue=pending_queue,
        failed_queue=failed_queue
    )

@admin_bp.route('/videos')
@login_required
def videos():
    """Admin videos management"""
    page = request.args.get('page', 1, type=int)
    videos = Video.query.order_by(Video.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/videos.html', videos=videos)

@admin_bp.route('/categories')
@login_required
def categories():
    """Admin categories management"""
    categories = Category.query.order_by(Category.name).all()
    
    return render_template('admin/categories.html', categories=categories)

@admin_bp.route('/queue')
@login_required
def queue():
    """Admin processing queue management"""
    status_filter = request.args.get('status', 'all')
    page = request.args.get('page', 1, type=int)
    
    query = ProcessingQueue.query
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    queue_items = query.order_by(ProcessingQueue.updated_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template(
        'admin/queue.html',
        queue_items=queue_items,
        status_filter=status_filter
    )

@admin_bp.route('/settings')
@login_required
def settings():
    """Admin settings"""
    settings = Setting.query.order_by(Setting.key).all()
    
    return render_template('admin/settings.html', settings=settings)

@admin_bp.route('/stats')
@login_required
def stats():
    """Admin statistics"""
    # Get various stats
    total_views = db.session.query(db.func.sum(Video.views)).scalar() or 0
    total_likes = db.session.query(db.func.sum(Video.likes)).scalar() or 0
    
    # Get top videos by views
    top_videos = Video.query.order_by(Video.views.desc()).limit(10).all()
    
    return render_template(
        'admin/stats.html',
        total_views=total_views,
        total_likes=total_likes,
        top_videos=top_videos
    )