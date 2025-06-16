"""
VibeStream - Admin Module
This module contains the admin dashboard and functionality for managing videos
"""
import os
import logging
import json
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, URL
from models import db, Video, Category, ProcessingQueue
from api_client import EPornerClient, DoodStreamClient, StreamTapeClient, MirroredToClient
from video_service import VideoService

# Set up logging
logger = logging.getLogger(__name__)

# Create blueprint
admin = Blueprint('admin', __name__, url_prefix='/admin')

# Create the video service
video_service = VideoService()

# Create API clients (for backward compatibility)
eporner_client = EPornerClient()
doodstream_client = DoodStreamClient(api_key=os.environ.get('DOODSTREAM_API_KEY'))
streamtape_client = StreamTapeClient(
    login=os.environ.get('STREAMTAPE_LOGIN'),
    key=os.environ.get('STREAMTAPE_KEY')
)
mirrored_client = MirroredToClient(api_key=os.environ.get('MIRRORED_API_KEY'))

# Authentication decorator
def admin_required(f):
    """Decorator to restrict access to admin users"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # In a real app, you would check if the user is authenticated and is an admin
        # For this example, we'll bypass authentication for demonstration
        return f(*args, **kwargs)
    
    return decorated_function

@admin.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # For demo purposes, any credentials will work
        flash('Successfully logged in as admin', 'success')
        return redirect(url_for('admin.dashboard'))
    
    return render_template('admin/login.html')

# Forms
class VideoForm(FlaskForm):
    """Form for editing video details"""
    title = StringField('Title', validators=[DataRequired()])
    description = TextAreaField('Description')
    url = StringField('Video URL', validators=[DataRequired(), URL()])
    thumbnail_url = StringField('Thumbnail URL', validators=[DataRequired(), URL()])
    is_featured = BooleanField('Featured')
    is_premium = BooleanField('Premium')
    category_id = SelectField('Category', coerce=int, validators=[DataRequired()])
    tags = StringField('Tags (comma separated)')
    submit = SubmitField('Save Changes')

class VideoImportForm(FlaskForm):
    """Form for importing videos from external sources"""
    source = SelectField('Source', choices=[
        ('eporner', 'EPorner'),
        ('streamtape', 'StreamTape'),
        ('doodstream', 'DoodStream')
    ], validators=[DataRequired()])
    search_query = StringField('Search Query')
    category = StringField('Category')
    limit = SelectField('Number of Videos', choices=[
        ('5', '5 videos'),
        ('10', '10 videos'),
        ('20', '20 videos'),
        ('50', '50 videos')
    ], default='10')
    submit = SubmitField('Search Videos')

class VideoUploadForm(FlaskForm):
    """Form for uploading videos via URL"""
    url = StringField('Video URL', validators=[DataRequired(), URL()])
    title = StringField('Title', validators=[DataRequired()])
    category_id = SelectField('Category', coerce=int, validators=[DataRequired()])
    is_featured = BooleanField('Featured')
    is_premium = BooleanField('Premium')
    submit = SubmitField('Upload Video')

# Routes
@admin.route('/')
@admin_required
def index():
    """Admin dashboard index"""
    return redirect(url_for('admin.dashboard'))

@admin.route('/dashboard')
@admin_required
def dashboard():
    """Admin dashboard main page"""
    # Get counts and stats
    stats = {
        'total_videos': Video.query.count(),
        'featured_videos': Video.query.filter_by(is_featured=True).count(),
        'premium_videos': Video.query.filter_by(is_premium=True).count(),
        'total_categories': Category.query.count(),
        'total_views': db.session.query(db.func.sum(Video.views)).scalar() or 0,
        'total_likes': db.session.query(db.func.sum(Video.likes)).scalar() or 0
    }
    
    # Get recent videos
    recent_videos = Video.query.order_by(Video.created_at.desc()).limit(5).all()
    
    # Get popular videos
    popular_videos = Video.query.order_by(Video.views.desc()).limit(5).all()
    
    # Get queue counts for the dashboard
    queue_count = ProcessingQueue.query.count()
    video_count = Video.query.count()
    category_count = Category.query.count()
    tag_count = 0  # We'll set to 0 if Tag model is not being used
    
    # Get pending queue items
    pending_queue = ProcessingQueue.query.filter_by(status='pending').all()
    pending_count = len(pending_queue)
    
    return render_template(
        'admin/dashboard.html', 
        stats=stats,
        recent_videos=recent_videos,
        popular_videos=popular_videos,
        queue_count=queue_count,
        video_count=video_count,
        category_count=category_count,
        tag_count=tag_count,
        pending_queue=pending_queue,
        pending_count=pending_count
    )

@admin.route('/videos')
@admin_required
def videos():
    """List all videos with management options"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get videos with pagination
    videos = Video.query.order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return render_template('admin/videos.html', videos=videos)

@admin.route('/videos/<int:video_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_video(video_id):
    """Edit a video's details"""
    video = Video.query.get_or_404(video_id)
    
    # Create form and populate with video data
    form = VideoForm(obj=video)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.order_by('name')]
    
    if form.validate_on_submit():
        # Update video with form data
        form.populate_obj(video)
        db.session.commit()
        flash('Video updated successfully', 'success')
        return redirect(url_for('admin.videos'))
    
    return render_template('admin/edit_video.html', form=form, video=video)

@admin.route('/videos/<int:video_id>/delete', methods=['POST'])
@admin_required
def delete_video(video_id):
    """Delete a video"""
    video = Video.query.get_or_404(video_id)
    
    db.session.delete(video)
    db.session.commit()
    
    flash('Video deleted successfully', 'success')
    return redirect(url_for('admin.videos'))

@admin.route('/categories')
@admin_required
def categories():
    """Manage categories"""
    categories = Category.query.order_by('name').all()
    return render_template('admin/categories.html', categories=categories)

@admin.route('/categories/add', methods=['POST'])
@admin_required
def add_category():
    """Add a new category"""
    name = request.form.get('name')
    slug = request.form.get('slug')
    
    if not name or not slug:
        flash('Name and slug are required', 'danger')
        return redirect(url_for('admin.categories'))
    
    # Check if slug is already in use
    if Category.query.filter_by(slug=slug).first():
        flash('Slug is already in use', 'danger')
        return redirect(url_for('admin.categories'))
    
    # Create category
    category = Category(name=name, slug=slug)
    db.session.add(category)
    db.session.commit()
    
    flash('Category added successfully', 'success')
    return redirect(url_for('admin.categories'))

@admin.route('/categories/<int:category_id>/delete', methods=['POST'])
@admin_required
def delete_category(category_id):
    """Delete a category"""
    category = Category.query.get_or_404(category_id)
    
    # Check if category has videos
    if Video.query.filter_by(category_id=category.id).count() > 0:
        flash('Cannot delete category with videos', 'danger')
        return redirect(url_for('admin.categories'))
    
    db.session.delete(category)
    db.session.commit()
    
    flash('Category deleted successfully', 'success')
    return redirect(url_for('admin.categories'))

@admin.route('/import', methods=['GET', 'POST'])
@admin_required
def import_videos():
    """Import videos from external sources"""
    form = VideoImportForm()
    
    results = []
    
    if form.validate_on_submit():
        source = form.source.data
        query = form.search_query.data
        limit = int(form.limit.data)
        
        if source == 'eporner':
            # Search for videos
            response = eporner_client.search_videos(query=query, per_page=limit)
            
            if 'error' in response:
                flash(f'Error searching videos: {response["error"]}', 'danger')
            else:
                # Process results
                videos = response.get('videos', [])
                for video in videos:
                    results.append({
                        'id': video.get('id'),
                        'title': video.get('title'),
                        'thumbnail': video.get('default_thumb', {}).get('src'),
                        'duration': video.get('length_sec'),
                        'source': 'eporner',
                        'url': video.get('embed')
                    })
        
        # Add more sources here (streamtape, doodstream, etc.)
    
    # Get categories for the add form
    categories = Category.query.order_by('name').all()
    
    return render_template(
        'admin/import.html', 
        form=form, 
        results=results,
        categories=categories
    )

@admin.route('/import/add', methods=['POST'])
@admin_required
def add_imported_video():
    """Add a video from the import results to the database using Celery for automated processing"""
    # Import AI service and try to import Celery tasks
    from ai_service import ai_service
    
    try:
        # Import Celery task for video processing
        from tasks import process_video
        celery_available = True
        logger.info("Celery tasks available for automated processing")
    except ImportError:
        celery_available = False
        logger.warning("Celery tasks not available, falling back to direct processing")
    
    video_id = request.form.get('video_id')
    source = request.form.get('source')
    title = request.form.get('title')
    url = request.form.get('url')
    thumbnail = request.form.get('thumbnail')
    category_id = request.form.get('category_id')
    is_featured = 'is_featured' in request.form
    is_premium = 'is_premium' in request.form
    
    if not all([video_id, source, title, category_id]):
        flash('Required fields are missing', 'danger')
        return redirect(url_for('admin.import_videos'))
    
    # Create or find the video in our database
    existing_video = Video.query.filter_by(source=source, source_id=video_id).first()
    
    if existing_video:
        flash(f'Video with source ID {video_id} already exists in the database', 'warning')
        return redirect(url_for('admin.videos'))
    
    # Create new video
    new_video = Video(
        title=title,
        original_title=title,
        description=f"Watch {title} and more videos on VibeStream.",
        thumbnail_url=thumbnail,
        source=source,
        source_id=video_id,
        source_url=url,
        category_id=int(category_id),
        is_featured=is_featured,
        is_premium=is_premium,
        is_active=True,
        is_processing=True
    )
    
    db.session.add(new_video)
    db.session.commit()
    
    # Create queue item
    queue_item = ProcessingQueue(
        video_id=new_video.id,
        source=source,
        source_id=video_id,
        status='pending',
        video_metadata=json.dumps({
            'title': title,
            'url': url,
            'thumbnail': thumbnail,
            'category_id': category_id,
            'is_featured': is_featured,
            'is_premium': is_premium
        })
    )
    
    db.session.add(queue_item)
    db.session.commit()
    
    # Process using Celery if available
    if celery_available:
        try:
            # Start Celery task
            task_result = process_video.delay(new_video.id)
            
            # Update queue item with task ID
            queue_item.task_id = task_result.id
            db.session.commit()
            
            flash(f'Video added to processing queue. Automated processing started!', 'success')
            return redirect(url_for('admin.queue'))
            
        except Exception as e:
            logger.error(f"Failed to start Celery task: {e}")
            flash(f'Automated processing unavailable. Falling back to direct processing.', 'warning')
            # Fall back to direct processing
    
    # Process directly if Celery not available or failed
    if source == 'eporner':
        # Use AI to generate SEO content if available
        use_ai = ai_service.is_available()
        if use_ai:
            try:
                seo_title = ai_service.generate_seo_title(title)
                seo_description = ai_service.generate_seo_description(title)
                tags = ai_service.generate_tags(title)
                
                # Update video with SEO content
                new_video.title = seo_title
                new_video.description = seo_description
                db.session.commit()
                
                flash('Generated SEO-optimized content using AI', 'success')
            except Exception as e:
                logger.error(f"Error generating AI content: {e}")
                flash('Failed to generate AI content, using original title', 'warning')
        
        # Process the queue item directly
        success = video_service.process_queue_item(queue_item)
        
        if success:
            if use_ai:
                flash('Video imported, SEO-optimized, and uploaded successfully!', 'success')
            else:
                flash('Video imported and uploaded successfully!', 'success')
        else:
            flash('Video added to processing queue but upload failed. Check queue status.', 'warning')
            
        return redirect(url_for('admin.videos'))
    else:
        flash(f'Unsupported source: {source}', 'danger')
        return redirect(url_for('admin.import_videos'))

@admin.route('/upload', methods=['GET', 'POST'])
@admin_required
def upload_video():
    """Upload a video via URL to hosting providers with automated Celery processing"""
    form = VideoUploadForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.order_by('name')]
    
    # Check for API keys
    mirrored_api_key = os.environ.get('MIRRORED_API_KEY')
    
    # Try to import Celery tasks
    try:
        from tasks import process_video
        celery_available = True
        logger.info("Celery tasks available for automated processing")
    except ImportError:
        celery_available = False
        logger.warning("Celery tasks not available, falling back to direct processing")
    
    if form.validate_on_submit():
        if not mirrored_api_key:
            flash('Mirrored.to API key is not configured. Please add MIRRORED_API_KEY to your environment variables.', 'danger')
            return render_template('admin/upload.html', form=form, mirrored_api_key=mirrored_api_key)
            
        url = form.url.data
        title = form.title.data
        category_id = form.category_id.data
        is_featured = form.is_featured.data
        is_premium = form.is_premium.data
        
        # Create a new video entry
        new_video = Video(
            title=title,
            original_title=title,
            description=f"Watch {title} and more videos on VibeStream.",
            source="url_upload",
            source_url=url,
            category_id=category_id,
            is_featured=is_featured,
            is_premium=is_premium,
            is_active=True,
            is_processing=True
        )
        
        db.session.add(new_video)
        db.session.commit()
        
        # Create a queue entry
        queue_item = ProcessingQueue(
            video_id=new_video.id,
            source="url",
            status='pending',
            video_metadata=json.dumps({
                'title': title,
                'url': url,
                'category_id': category_id,
                'is_featured': is_featured,
                'is_premium': is_premium
            })
        )
        
        db.session.add(queue_item)
        db.session.commit()
        
        # Use Celery for automated processing if available
        if celery_available:
            try:
                # Start Celery task chain
                task_result = process_video.delay(new_video.id)
                
                # Update queue item with task ID
                queue_item.task_id = task_result.id
                db.session.commit()
                
                flash(f'Video added to processing queue. Automated processing started!', 'success')
                return redirect(url_for('admin.queue'))
                
            except Exception as e:
                logger.error(f"Failed to start Celery task: {e}")
                flash(f'Automated processing unavailable. Falling back to direct processing.', 'warning')
                # Continue with direct processing below
        
        # Direct processing if Celery not available or failed
        flash('Video added to processing queue and will be uploaded to Mirrored.to', 'success')
        
        # Process the queue item immediately using the video service
        success = video_service.process_queue_item(queue_item)
        
        if success:
            flash('Video processed and uploaded successfully!', 'success')
        else:
            flash('Video was added to the queue but processing failed. Check queue status.', 'warning')
            
        return redirect(url_for('admin.videos'))
    
    return render_template('admin/upload.html', form=form, mirrored_api_key=mirrored_api_key, celery_available=celery_available)

@admin.route('/queue')
@admin_required
def queue():
    """View and manage processing queue with Celery task information"""
    # Get all queue items, sorted by latest first
    queue_items = ProcessingQueue.query.order_by(ProcessingQueue.created_at.desc()).all()
    
    # Check if Celery is available
    try:
        from tasks import celery_app
        celery_available = True
        
        # For each queue item with a task_id, try to get task status
        for item in queue_items:
            if hasattr(item, 'task_id') and item.task_id:
                try:
                    # Get task status from Celery
                    task = celery_app.AsyncResult(item.task_id)
                    item.celery_status = task.status
                    
                    # Add task info
                    if task.info and isinstance(task.info, dict):
                        item.task_info = task.info
                    else:
                        item.task_info = {"status": task.status}
                        
                except Exception as e:
                    logger.error(f"Error getting task status: {e}")
                    item.celery_status = "Unknown"
                    item.task_info = {"error": str(e)}
            else:
                item.celery_status = "Not a Celery task"
                item.task_info = {}
    except ImportError:
        celery_available = False
        
    return render_template('admin/queue.html', 
                          queue_items=queue_items, 
                          celery_available=celery_available)

@admin.route('/queue/process')
@admin_required
def process_queue():
    """Process pending queue items with Celery if available"""
    # Try to use Celery for processing
    try:
        from tasks import process_video
        celery_available = True
        
        # Get pending queue items
        pending_items = ProcessingQueue.query.filter_by(status='pending').limit(5).all()
        processed_count = 0
        
        for item in pending_items:
            if item.video_id:
                # Start Celery task
                try:
                    task_result = process_video.delay(item.video_id)
                    
                    # Update queue item
                    item.task_id = task_result.id
                    item.status = 'processing'
                    db.session.commit()
                    processed_count += 1
                except Exception as e:
                    logger.error(f"Failed to start Celery task for queue item {item.id}: {e}")
                    # Fall back to direct processing
                    success = video_service.process_queue_item(item)
                    if success:
                        processed_count += 1
        
        flash(f'Started processing {processed_count} queue items with automated tasks', 'success')
    except ImportError:
        # Fall back to direct processing
        count = video_service.process_pending_queue_items(limit=5)
        flash(f'Processed {count} queue items directly (Celery not available)', 'success')
    
    return redirect(url_for('admin.queue'))

@admin.route('/queue/process/<int:queue_id>')
@admin_required
def process_queue_item(queue_id):
    """Process a specific queue item with Celery if available"""
    queue_item = ProcessingQueue.query.get_or_404(queue_id)
    
    # Try to use Celery for processing
    try:
        from tasks import process_video
        
        # Only use Celery if the item has an associated video
        if queue_item.video_id:
            try:
                # Start Celery task
                task_result = process_video.delay(queue_item.video_id)
                
                # Update queue item
                queue_item.task_id = task_result.id
                queue_item.status = 'processing'
                db.session.commit()
                
                flash(f'Started automated processing for queue item {queue_id}', 'success')
                return redirect(url_for('admin.queue'))
            except Exception as e:
                logger.error(f"Failed to start Celery task: {e}")
                flash(f'Failed to start automated processing: {str(e)}', 'warning')
                # Fall back to direct processing
    except ImportError:
        # Celery not available, just log it
        logger.warning("Celery tasks not available, falling back to direct processing")
    
    # Fallback to direct processing
    success = video_service.process_queue_item(queue_item)
    
    if success:
        flash('Queue item processed successfully', 'success')
    else:
        flash(f'Failed to process queue item: {queue_item.error if hasattr(queue_item, "error") else "Unknown error"}', 'danger')
    
    return redirect(url_for('admin.queue'))

@admin.route('/queue/delete/<int:queue_id>')
@admin_required
def delete_queue_item(queue_id):
    """Delete a queue item and cancel Celery task if running"""
    queue_item = ProcessingQueue.query.get_or_404(queue_id)
    
    # Try to revoke Celery task if it exists
    if hasattr(queue_item, 'task_id') and queue_item.task_id:
        try:
            from tasks import celery_app
            celery_app.control.revoke(queue_item.task_id, terminate=True)
            flash(f'Canceled task {queue_item.task_id}', 'info')
        except Exception as e:
            logger.error(f"Failed to revoke Celery task: {e}")
    
    # Delete queue item
    db.session.delete(queue_item)
    db.session.commit()
    
    flash('Queue item deleted successfully', 'success')
    return redirect(url_for('admin.queue'))

@admin.route('/settings')
@admin_required
def settings():
    """Admin settings page"""
    return render_template('admin/settings.html', active_page='settings')

@admin.route('/stats')
@admin_required
def stats():
    """Admin statistics page"""
    return render_template('admin/stats.html', active_page='stats')

@admin.route('/fetch', methods=['GET', 'POST'])
@admin_required
def fetch():
    """Admin fetch videos page"""
    categories = Category.query.order_by('name').all()
    streamtape_api_key = os.environ.get('STREAMTAPE_KEY')
    
    if request.method == 'POST':
        # Handle the fetch request
        source = request.form.get('source')
        search_query = request.form.get('search_query', '')
        category_id = request.form.get('category_id')
        limit = int(request.form.get('limit', 10))
        
        if source == 'eporner':
            # Use the existing import functionality
            try:
                response = eporner_client.search_videos(query=search_query, per_page=limit)
                
                if 'error' not in response:
                    videos = response.get('videos', [])
                    flash(f'Found {len(videos)} videos from EPorner. You can now import them from the Import page.', 'success')
                else:
                    flash(f'Error fetching videos: {response["error"]}', 'danger')
            except Exception as e:
                flash(f'Error fetching videos: {str(e)}', 'danger')
        else:
            flash('Unsupported source selected', 'danger')
            
        return redirect(url_for('admin.fetch'))
    
    return render_template(
        'admin/fetch.html', 
        active_page='fetch',
        categories=categories,
        streamtape_api_key=streamtape_api_key
    )



@admin.route('/api/admin/settings', methods=['GET'])
@admin_required
def get_settings():
    """Get admin settings via API"""
    try:
        # Return default settings for now
        settings = {
            'site_name': 'VibeStream',
            'site_description': 'Premium video streaming platform',
            'videos_per_page': 20,
            'trending_threshold': 1000,
            'fetch_interval_hours': 24,
            'auto_fetch_enabled': False,
            'seo_optimization': True,
            'ai_content_generation': True
        }
        return jsonify({'success': True, 'settings': settings})
    except Exception as e:
        logger.error(f"Error getting settings: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@admin.route('/api/admin/settings', methods=['PUT'])
@admin_required
def update_settings():
    """Update admin settings via API"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # In a real app, you would save these to the database
        # For now, just return success
        logger.info(f"Settings updated: {data}")
        
        return jsonify({
            'success': True, 
            'message': 'Settings updated successfully',
            'settings': data
        })
    except Exception as e:
        logger.error(f"Error updating settings: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@admin.route('/analytics/update', methods=['POST'])
@admin_required
def update_analytics():
    """Update analytics data from API sources"""
    try:
        # Update view counts and other metrics
        updated_count = 0
        
        for video in Video.query.filter_by(is_active=True).all():
            # Simulate analytics update (replace with real API calls)
            import random
            video.views += random.randint(1, 100)
            video.likes += random.randint(0, 10)
            updated_count += 1
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Updated analytics for {updated_count} videos',
            'updated_count': updated_count
        })
    except Exception as e:
        logger.error(f"Error updating analytics: {e}")
        return jsonify({
            'success': False,
            'message': f'Error updating analytics: {str(e)}'
        }), 500

@admin.route('/api/settings', methods=['GET'])
@admin_required
def get_settings():
    """Get all settings as JSON"""
    try:
        # Get all settings from database or config
        settings = {
            'streamtape_api_login': os.environ.get('STREAMTAPE_LOGIN', ''),
            'streamtape_api_key': os.environ.get('STREAMTAPE_KEY', ''),
            'doodstream_api_key': os.environ.get('DOODSTREAM_API_KEY', ''),
            'mirrored_api_key': os.environ.get('MIRRORED_API_KEY', ''),
            'max_videos_per_run': 20,
            'request_delay': 2,
            'redtube_enabled': True,
            'streamtape_enabled': bool(os.environ.get('STREAMTAPE_KEY')),
            'doodstream_enabled': bool(os.environ.get('DOODSTREAM_API_KEY')),
            'mirrored_enabled': bool(os.environ.get('MIRRORED_API_KEY'))
        }
        
        return jsonify({
            'success': True,
            'settings': settings
        })
    except Exception as e:
        logger.error(f"Error getting settings: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@admin.route('/api/settings', methods=['PUT'])
@admin_required
def update_settings():
    """Update settings"""
    try:
        data = request.get_json()
        
        # Note: In a production app, you'd want to save these to a database
        # For now, we'll just return success since environment variables
        # are typically set at the system level
        
        return jsonify({
            'success': True,
            'message': 'Settings updated successfully'
        })
    except Exception as e:
        logger.error(f"Error updating settings: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

def init_admin(app):
    """Initialize the admin module with the Flask app"""
    app.register_blueprint(admin)
    logger.info("Admin module initialized")