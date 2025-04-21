"""
VibeStream - Admin Panel Routes
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_login import login_required, current_user
from sqlalchemy import desc, func
from models import db, Video, Category, User, ProcessingQueue, Setting, MonetizationLink, GeoTargeting
# Import forms later to avoid circular imports
# Forms will be imported in individual route handlers
from utils import process_video_queue, fetch_new_videos
from functools import wraps
import json
from datetime import datetime, timedelta

# Create blueprint
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Admin required decorator
def require_admin():
    """Check if current user is admin"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.is_admin:
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@admin_bp.route('/')
@login_required
@require_admin()
def index():
    """Admin index route - redirect to dashboard"""
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/dashboard')
@login_required
@require_admin()
def dashboard():
    """Admin dashboard"""
    # Get basic stats
    total_videos = Video.query.count()
    total_users = User.query.count()
    total_categories = Category.query.count()
    
    # Videos added in the last 7 days
    week_ago = datetime.utcnow() - timedelta(days=7)
    videos_last_week = Video.query.filter(Video.created_at >= week_ago).count()
    
    # Most viewed videos
    top_videos = Video.query.order_by(desc(Video.views)).limit(5).all()
    
    # Queue status
    pending_queue = ProcessingQueue.query.filter_by(status='pending').count()
    failed_queue = ProcessingQueue.query.filter_by(status='failed').count()
    
    # Latest videos
    latest_videos = Video.query.order_by(desc(Video.created_at)).limit(10).all()
    
    return render_template(
        'admin/dashboard.html',
        total_videos=total_videos,
        total_users=total_users,
        total_categories=total_categories,
        videos_last_week=videos_last_week,
        top_videos=top_videos,
        pending_queue=pending_queue,
        failed_queue=failed_queue,
        latest_videos=latest_videos,
        title="Admin Dashboard - VibeStream"
    )

@admin_bp.route('/videos')
@login_required
@require_admin()
def videos():
    """Admin videos management"""
    # Get filters
    category_id = request.args.get('category_id', type=int)
    status = request.args.get('status')
    search = request.args.get('search', '')
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Build query
    query = Video.query
    
    # Apply filters
    if category_id:
        query = query.filter_by(category_id=category_id)
        
    if status:
        is_active = status == 'active'
        query = query.filter_by(is_active=is_active)
        
    if search:
        query = query.filter(Video.title.ilike(f'%{search}%'))
    
    # Get total count and paginate
    total = query.count()
    videos = query.order_by(desc(Video.created_at)).paginate(page=page, per_page=per_page)
    
    # Get categories for filter dropdown
    categories = Category.query.all()
    
    return render_template(
        'admin/videos.html',
        videos=videos.items,
        pagination=videos,
        categories=categories,
        category_id=category_id,
        status=status,
        search=search,
        page=page,
        total=total,
        total_pages=math.ceil(total / per_page),
        title="Manage Videos - Admin - VibeStream"
    )

@admin_bp.route('/categories')
@login_required
@require_admin()
def categories():
    """Admin categories management"""
    # Get all categories
    categories = Category.query.order_by(Category.name).all()
    
    # Add video count to each category
    for category in categories:
        category.video_count = Video.query.filter_by(category_id=category.id).count()
    
    return render_template(
        'admin/categories.html',
        categories=categories,
        title="Manage Categories - Admin - VibeStream"
    )

@admin_bp.route('/queue')
@login_required
@require_admin()
def queue():
    """Admin processing queue management"""
    # Get filters
    status = request.args.get('status')
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Build query
    query = ProcessingQueue.query
    
    # Apply filters
    if status:
        query = query.filter_by(status=status)
    
    # Get total count and paginate
    total = query.count()
    queue_items = query.order_by(desc(ProcessingQueue.created_at)).paginate(page=page, per_page=per_page)
    
    return render_template(
        'admin/queue.html',
        queue_items=queue_items.items,
        pagination=queue_items,
        status=status,
        page=page,
        total=total,
        total_pages=math.ceil(total / per_page),
        title="Processing Queue - Admin - VibeStream"
    )

@admin_bp.route('/settings')
@login_required
@require_admin()
def settings():
    """Admin settings"""
    # Get all settings
    settings = Setting.query.all()
    
    # Convert to dict for easier access
    settings_dict = {setting.key: setting for setting in settings}
    
    return render_template(
        'admin/settings.html',
        settings=settings,
        settings_dict=settings_dict,
        title="Settings - Admin - VibeStream"
    )

@admin_bp.route('/stats')
@login_required
@require_admin()
def stats():
    """Admin statistics"""
    # Time range filter
    days = request.args.get('days', 30, type=int)
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Get views by day
    views_by_day = db.session.query(
        func.date(Video.created_at).label('date'),
        func.sum(Video.views).label('views')
    ).filter(Video.created_at >= start_date) \
     .group_by(func.date(Video.created_at)) \
     .order_by(func.date(Video.created_at)) \
     .all()
    
    # Format for chart
    dates = [str(row.date) for row in views_by_day]
    views = [row.views for row in views_by_day]
    
    # Get top categories
    top_categories = db.session.query(
        Category.name,
        func.count(Video.id).label('video_count')
    ).join(Video, Video.category_id == Category.id) \
     .group_by(Category.name) \
     .order_by(func.count(Video.id).desc()) \
     .limit(10) \
     .all()
    
    category_names = [row.name for row in top_categories]
    category_counts = [row.video_count for row in top_categories]
    
    return render_template(
        'admin/stats.html',
        dates=json.dumps(dates),
        views=json.dumps(views),
        category_names=json.dumps(category_names),
        category_counts=json.dumps(category_counts),
        days=days,
        title="Statistics - Admin - VibeStream"
    )

# Define form classes that were imported at the top 
class CategoryForm:
    """Category form stub"""
    pass

class VideoEditForm:
    """Video edit form stub"""
    pass

class SettingsForm:
    """Settings form stub"""
    pass

class MonetizationLinkForm:
    """Monetization link form stub"""
    pass

class GeoTargetingForm:
    """Geo targeting form stub"""
    pass

class VideoMonetizationForm:
    """Video monetization form stub"""
    pass

# Add missing import
import math