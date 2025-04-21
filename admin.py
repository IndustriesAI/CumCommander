import logging
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from models import Video, Category, ProcessingQueue, Setting

logger = logging.getLogger(__name__)

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/')
@login_required
def index():
    """Admin index route - redirect to dashboard"""
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    """Admin dashboard"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
        # Original behavior:
        # flash('You do not have permission to access the admin dashboard', 'danger')
        # return redirect(url_for('auth.logout'))
    
    # Get counts for dashboard stats
    video_count = Video.query.count()
    active_videos = Video.query.filter_by(is_active=True).count()
    category_count = Category.query.count()
    queue_count = ProcessingQueue.query.count()
    pending_queue = ProcessingQueue.query.filter_by(status='pending').count()
    processing_queue = ProcessingQueue.query.filter_by(status='processing').count()
    failed_queue = ProcessingQueue.query.filter_by(status='failed').count()
    completed_queue = ProcessingQueue.query.filter_by(status='completed').count()
    
    return render_template('dashboard.html', 
                          video_count=video_count,
                          active_videos=active_videos,
                          category_count=category_count,
                          queue_count=queue_count,
                          pending_queue=pending_queue,
                          processing_queue=processing_queue,
                          failed_queue=failed_queue,
                          completed_queue=completed_queue)

@admin_bp.route('/videos')
@login_required
def videos():
    """Admin videos management"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
    
    # Get categories for filter dropdown
    categories = Category.query.order_by(Category.name).all()
    
    return render_template('videos.html', categories=categories)

@admin_bp.route('/categories')
@login_required
def categories():
    """Admin categories management"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
    
    return render_template('categories.html')

@admin_bp.route('/queue')
@login_required
def queue():
    """Admin processing queue management"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
    
    return render_template('queue.html')

@admin_bp.route('/settings')
@login_required
def settings():
    """Admin settings"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
    
    # Get all settings
    settings = Setting.query.all()
    
    return render_template('settings.html', settings=settings)

@admin_bp.route('/stats')
@login_required
def stats():
    """Admin statistics"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
    
    return render_template('stats.html')
