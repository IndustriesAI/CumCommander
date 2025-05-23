"""
Cum Commander - Main Application Entry Point
This module serves as the entry point for the application when run with Gunicorn
"""
import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import json
from sqlalchemy import desc, or_
from unidecode import unidecode

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "cumcommander_development_key")

# Use SQLite database
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cumcommander.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024  # 32MB max upload

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info("Cum Commander application starting...")

# Import database models
from models import db, User, Video, Category, Tag, ProcessingQueue, Setting, video_tags
from models import create_default_categories, create_admin_user

# Import admin module and monetization
from admin import admin as admin_blueprint
from monetization import monetization_bp

# Initialize database with app
db.init_app(app)

# Register blueprints
app.register_blueprint(admin_blueprint)
app.register_blueprint(monetization_bp)

# Initialize login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'admin.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Helper function to create a slug from a string
def slugify(text):
    """Convert a string to a URL-friendly slug"""
    # Convert to lowercase
    text = text.lower()
    
    # Transliterate non-ASCII characters to ASCII approximations
    text = unidecode(text)
    
    # Replace spaces with hyphens
    text = text.replace(' ', '-')
    
    # Remove non-alphanumeric characters (except hyphens)
    text = ''.join(c for c in text if c.isalnum() or c == '-')
    
    # Remove multiple consecutive hyphens
    while '--' in text:
        text = text.replace('--', '-')
    
    # Remove leading/trailing hyphens
    text = text.strip('-')
    
    return text

# Context processor to inject common data into templates
@app.context_processor
def inject_categories():
    """Add categories to all templates"""
    categories = Category.query.filter_by(is_active=True).all()
    return dict(categories=categories)

# Initialize the database on first run
# We'll call this in the with app.app_context() block below
def initialize_database():
    """Initialize the database with tables and default data"""
    db.create_all()
    create_default_categories()
    create_admin_user()
    logger.info("Database initialized with default data")

# Initialize the database with app context
with app.app_context():
    # Call the initialize database function
    initialize_database()

# Routes for frontend
@app.route('/')
def index():
    """Homepage route"""
    # Get featured videos
    featured_videos = Video.query.filter_by(is_featured=True, is_active=True).order_by(desc(Video.created_at)).limit(6).all()
    
    # Get latest videos
    latest_videos = Video.query.filter_by(is_active=True).order_by(desc(Video.created_at)).limit(8).all()
    
    # Get categories with videos
    categories = Category.query.filter_by(is_active=True).all()
    
    # Get trending videos based on view count
    trending_videos = Video.query.filter_by(is_active=True).order_by(desc(Video.views)).limit(6).all()
    
    return render_template('showbox/index.html', 
                          featured_videos=featured_videos,
                          latest_videos=latest_videos,
                          trending_videos=trending_videos,
                          categories=categories)

@app.route('/videos')
def videos():
    """All videos page with sorting and filtering"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get sort parameter
    sort = request.args.get('sort', 'newest')
    
    # Base query
    query = Video.query.filter_by(is_active=True)
    
    # Apply sorting
    if sort == 'newest':
        query = query.order_by(desc(Video.created_at))
    elif sort == 'popular':
        query = query.order_by(desc(Video.views))
    elif sort == 'trending':
        query = query.filter_by(is_trending=True).order_by(desc(Video.views))
    elif sort == 'featured':
        query = query.filter_by(is_featured=True).order_by(desc(Video.created_at))
    
    # Paginate results
    videos = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('showbox/videos.html', 
                          videos=videos,
                          current_sort=sort)

@app.route('/video/<int:video_id>')
def video_detail(video_id):
    """Video detail page"""
    video = db.session.get(Video, video_id)
    if not video:
        abort(404)
    
    # Increment view count
    video.views = (video.views or 0) + 1
    db.session.commit()
    
    # Get related videos from same category
    if video.category:
        related_videos = Video.query.filter(
            Video.category_id == video.category_id,
            Video.id != video.id,
            Video.is_active == True
        ).order_by(desc(Video.views)).limit(6).all()
    else:
        related_videos = Video.query.filter(
            Video.id != video.id,
            Video.is_active == True
        ).order_by(desc(Video.views)).limit(6).all()
    
    return render_template('showbox/video_detail.html', 
                          video=video,
                          related_videos=related_videos)

@app.route('/category/<int:category_id>')
def category_detail(category_id):
    """Category detail page"""
    category = db.session.get(Category, category_id)
    if not category:
        abort(404)
    
    # Get videos in this category
    videos = db.session.query(Video).filter(
        Video.category_id == category.id,
        Video.is_active == True
    ).order_by(Video.created_at.desc()).all()
    
    return render_template('showbox/category_detail.html',
                          category=category,
                          videos=videos)

@app.route('/category/<slug>')
def category_videos(slug):
    """Videos by category"""
    category = Category.query.filter_by(slug=slug, is_active=True).first()
    if not category:
        abort(404)
    
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get videos for this category
    videos = Video.query.filter_by(
        category_id=category.id,
        is_active=True
    ).order_by(desc(Video.created_at)).paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('showbox/category_detail.html', 
                          category=category,
                          videos=videos.items)

@app.route('/search')
def search():
    """Search videos"""
    q = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    if q:
        # Search in title and description
        videos = Video.query.filter(
            Video.is_active == True,
            or_(
                Video.title.ilike(f'%{q}%'),
                Video.description.ilike(f'%{q}%')
            )
        ).order_by(desc(Video.created_at)).paginate(page=page, per_page=per_page, error_out=False)
        videos_result = videos.items
    else:
        videos = None
        videos_result = []
    
    return render_template('showbox/search_results.html', 
                          videos=videos_result,
                          query=q)

# Admin routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password) and user.is_admin:
            login_user(user)
            flash('Login successful', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
@login_required
def admin_logout():
    """Admin logout"""
    logout_user()
    flash('You have been logged out', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    if not current_user.is_authenticated or not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('admin_login'))
    
    # Dashboard statistics
    video_count = Video.query.count()
    category_count = Category.query.count()
    tag_count = Tag.query.count()
    queue_count = ProcessingQueue.query.count()
    
    # Recent videos
    recent_videos = Video.query.order_by(desc(Video.created_at)).limit(5).all()
    
    # Pending queue items
    pending_queue = ProcessingQueue.query.filter_by(status='pending').order_by(desc(ProcessingQueue.created_at)).limit(5).all()
    pending_count = len(pending_queue)
    
    return render_template('admin/dashboard.html',
                          video_count=video_count,
                          category_count=category_count,
                          tag_count=tag_count,
                          queue_count=queue_count,
                          recent_videos=recent_videos,
                          pending_queue=pending_queue,
                          pending_count=pending_count)

@app.route('/admin/videos')
@login_required
def admin_videos():
    """Admin video management page"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    videos = Video.query.order_by(desc(Video.created_at)).paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('admin/videos.html', videos=videos)

@app.route('/admin/videos/<int:video_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_video(video_id):
    """Edit video details"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    video = Video.query.get_or_404(video_id)
    categories = Category.query.all()
    
    if request.method == 'POST':
        video.title = request.form.get('title')
        video.description = request.form.get('description')
        video.category_id = int(request.form.get('category_id')) if request.form.get('category_id') else None
        video.is_featured = 'is_featured' in request.form
        video.is_premium = 'is_premium' in request.form
        video.is_trending = 'is_trending' in request.form
        video.thumbnail_url = request.form.get('thumbnail_url')
        video.video_url = request.form.get('video_url')
        video.embed_code = request.form.get('embed_code')
        
        # Update slug if title has changed
        video.slug = slugify(video.title)
        
        # Update SEO fields
        video.seo_title = request.form.get('seo_title') or video.title
        video.seo_description = request.form.get('seo_description') or video.description
        
        db.session.commit()
        flash('Video updated successfully', 'success')
        return redirect(url_for('admin_videos'))
    
    return render_template('admin/edit_video.html', video=video, categories=categories)

@app.route('/admin/videos/delete/<int:video_id>', methods=['POST'])
@login_required
def admin_delete_video(video_id):
    """Delete a video"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    video = Video.query.get_or_404(video_id)
    db.session.delete(video)
    db.session.commit()
    
    flash('Video deleted successfully', 'success')
    return redirect(url_for('admin_videos'))

@app.route('/admin/categories', methods=['GET', 'POST'])
@login_required
def admin_categories():
    """Manage categories"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    categories = Category.query.all()
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description', '')
        
        if name:
            category = Category(
                name=name,
                slug=slugify(name),
                description=description,
                is_active=True
            )
            db.session.add(category)
            db.session.commit()
            flash('Category added successfully', 'success')
            return redirect(url_for('admin_categories'))
        else:
            flash('Category name is required', 'danger')
    
    return render_template('admin/categories.html', categories=categories)

@app.route('/admin/categories/delete/<int:category_id>', methods=['POST'])
@login_required
def admin_delete_category(category_id):
    """Delete a category"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    category = Category.query.get_or_404(category_id)
    
    # Check if category has videos
    if category.videos:
        flash('Cannot delete category with associated videos', 'danger')
        return redirect(url_for('admin_categories'))
    
    db.session.delete(category)
    db.session.commit()
    
    flash('Category deleted successfully', 'success')
    return redirect(url_for('admin_categories'))

@app.route('/admin/tags', methods=['GET', 'POST'])
@login_required
def admin_tags():
    """Manage tags"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    tags = Tag.query.all()
    
    if request.method == 'POST':
        name = request.form.get('name')
        
        if name:
            tag = Tag(
                name=name,
                slug=slugify(name)
            )
            db.session.add(tag)
            db.session.commit()
            flash('Tag added successfully', 'success')
            return redirect(url_for('admin_tags'))
        else:
            flash('Tag name is required', 'danger')
    
    return render_template('admin/tags.html', tags=tags)

@app.route('/admin/tags/delete/<int:tag_id>', methods=['POST'])
@login_required
def admin_delete_tag(tag_id):
    """Delete a tag"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    tag = Tag.query.get_or_404(tag_id)
    db.session.delete(tag)
    db.session.commit()
    
    flash('Tag deleted successfully', 'success')
    return redirect(url_for('admin_tags'))

@app.route('/admin/fetch', methods=['GET', 'POST'])
@login_required
def admin_fetch():
    """Fetch videos from external sources"""
    if not current_user.is_authenticated or not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('admin_login'))
    
    # Get API credentials status
    streamtape_api_key = os.environ.get('STREAMTAPE_KEY')
    doodstream_api_key = os.environ.get('DOODSTREAM_API_KEY')
    
    categories = Category.query.all()
    
    if request.method == 'POST':
        source = request.form.get('source')
        search_term = request.form.get('search_term', '')
        category_id = request.form.get('category', '')
        count = int(request.form.get('count', 10))
        
        if not source:
            flash('Please select a video source', 'danger')
            return redirect(url_for('admin_fetch'))
        
        # Create a processing job to fetch videos
        queue_item = ProcessingQueue(
            source=source,
            status='pending',
            video_metadata=json.dumps({
                'search_term': search_term,
                'category_id': category_id if category_id else None,
                'count': count
            })
        )
        db.session.add(queue_item)
        db.session.commit()
        
        flash(f'Video fetch job queued: {count} videos from {source}', 'success')
        return redirect(url_for('admin_queue'))
    
    return render_template('admin/fetch.html', 
                          categories=categories,
                          streamtape_api_key=streamtape_api_key,
                          doodstream_api_key=doodstream_api_key)

@app.route('/admin/queue')
@login_required
def admin_queue():
    """View and manage processing queue"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    queue_items = ProcessingQueue.query.order_by(
        desc(ProcessingQueue.created_at)
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('admin/queue.html', queue_items=queue_items)

@app.route('/admin/queue/delete/<int:queue_id>', methods=['POST'])
@login_required
def admin_delete_queue_item(queue_id):
    """Delete a queue item"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    queue_item = ProcessingQueue.query.get_or_404(queue_id)
    db.session.delete(queue_item)
    db.session.commit()
    
    flash('Queue item deleted successfully', 'success')
    return redirect(url_for('admin_queue'))

@app.route('/admin/settings', methods=['GET', 'POST'])
@login_required
def admin_settings():
    """Admin settings page"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('index'))
    
    settings = {}
    for setting in Setting.query.all():
        settings[setting.key] = setting.value
    
    if request.method == 'POST':
        # Update site settings
        for key in ['site_name', 'site_description', 'videos_per_page', 'trending_threshold']:
            value = request.form.get(key, '')
            
            # Get or create setting
            setting = Setting.query.filter_by(key=key).first()
            if not setting:
                setting = Setting(key=key)
                db.session.add(setting)
            
            setting.value = value
        
        db.session.commit()
        flash('Settings updated successfully', 'success')
        return redirect(url_for('admin_settings'))
    
    return render_template('admin/settings.html', settings=settings)

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    """Handle 500 errors"""
    return render_template('errors/500.html'), 500

# Run the app
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)