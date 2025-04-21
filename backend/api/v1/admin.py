"""
Admin routes and controllers
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user

from backend.core.security import verify_admin_access

# Create admin blueprint
admin_bp = Blueprint('admin', __name__)


@admin_bp.before_request
def require_admin():
    """Require admin access for all admin routes"""
    if not verify_admin_access():
        flash('Admin access required', 'danger')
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
    return render_template(
        'admin/dashboard.html',
        active_page='dashboard'
    )


@admin_bp.route('/videos')
@login_required
def videos():
    """Admin videos management"""
    return render_template(
        'admin/videos.html',
        active_page='videos'
    )


@admin_bp.route('/categories')
@login_required
def categories():
    """Admin categories management"""
    return render_template(
        'admin/categories.html',
        active_page='categories'
    )


@admin_bp.route('/queue')
@login_required
def queue():
    """Admin processing queue management"""
    return render_template(
        'admin/queue.html',
        active_page='queue'
    )


@admin_bp.route('/settings')
@login_required
def settings():
    """Admin settings"""
    return render_template(
        'admin/settings.html',
        active_page='settings'
    )


@admin_bp.route('/stats')
@login_required
def stats():
    """Admin statistics"""
    return render_template(
        'admin/stats.html',
        active_page='stats'
    )


@admin_bp.route('/monetization')
@login_required
def monetization():
    """Admin monetization management"""
    return render_template(
        'admin/monetization.html',
        active_page='monetization'
    )