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
    
    from flask import current_app
    return render_template('admin/dashboard.html',
                          stats=stats,
                          recent_videos=recent_videos,
                          recent_users=recent_users,
                          recent_payments=recent_payments,
                          config=current_app.config)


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


@bp.route('/import')
@login_required
@admin_required
def import_videos():
    """Video import page"""
    categories = Category.query.filter_by(is_active=True).all()
    recent_videos = Video.query.order_by(Video.created_at.desc()).limit(10).all()
    
    from flask import current_app
    return render_template('admin/import.html', 
                          categories=categories, 
                          recent_videos=recent_videos,
                          config=current_app.config)


@bp.route('/import/eporner', methods=['POST'])
@login_required
@admin_required
def import_eporner():
    """Import videos from EPorner API"""
    try:
        from api_client import EPornerClient
        from datetime import datetime
        import uuid
        
        query = request.form.get('query', '').strip()
        count = int(request.form.get('count', 20))
        order = request.form.get('order', 'top-weekly')
        category = request.form.get('category', '').strip()
        
        client = EPornerClient()
        
        # Fetch videos based on query or trending
        if query:
            response = client.search_videos(query=query, per_page=count, order=order)
        elif category:
            response = client.get_videos_by_category(category=category, per_page=count, order=order)
        else:
            response = client.get_trending_videos(per_page=count, order=order)
        
        if not response or 'videos' not in response:
            flash('No videos found or API error', 'error')
            return redirect(url_for('admin.import_videos'))
        
        imported_count = 0
        for video_data in response['videos']:
            # Check if video already exists
            existing = Video.query.filter_by(source_id=video_data.get('id'), source_type='eporner').first()
            if existing:
                continue
            
            # Create new video record
            video = Video(
                title=video_data.get('title', 'Untitled'),
                description=video_data.get('keywords', ''),
                url=video_data.get('embed', ''),
                thumbnail_url=video_data.get('default_thumb', {}).get('src'),
                duration=video_data.get('length_sec', 0),
                views=video_data.get('views', 0),
                source_id=str(video_data.get('id')),
                source_type='eporner',
                embed_url=video_data.get('embed'),
                created_at=datetime.utcnow()
            )
            
            # Set category if provided
            if category:
                db_category = Category.query.filter_by(name__ilike=f"%{category}%").first()
                if db_category:
                    video.category_id = db_category.id
            
            db.session.add(video)
            imported_count += 1
        
        db.session.commit()
        flash(f'Successfully imported {imported_count} videos from EPorner', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Import failed: {str(e)}', 'error')
    
    return redirect(url_for('admin.import_videos'))


@bp.route('/import/bulk', methods=['POST'])
@login_required
@admin_required
def import_bulk():
    """Bulk import videos from URLs"""
    try:
        from datetime import datetime
        
        urls = request.form.get('urls', '').strip()
        category_id = request.form.get('category_id', type=int)
        is_featured = request.form.get('is_featured') == 'true'
        
        if not urls:
            flash('No URLs provided', 'error')
            return redirect(url_for('admin.import_videos'))
        
        url_list = [url.strip() for url in urls.split('\n') if url.strip()]
        imported_count = 0
        
        for url in url_list:
            # Extract title from URL or use generic
            title = url.split('/')[-1].replace('.mp4', '').replace('.avi', '').replace('-', ' ').title()
            if not title:
                title = f"Video {imported_count + 1}"
            
            # Check if video already exists
            existing = Video.query.filter_by(url=url).first()
            if existing:
                continue
            
            video = Video(
                title=title,
                url=url,
                category_id=category_id,
                is_featured=is_featured,
                source_type='manual',
                created_at=datetime.utcnow()
            )
            
            db.session.add(video)
            imported_count += 1
        
        db.session.commit()
        flash(f'Successfully imported {imported_count} videos', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Bulk import failed: {str(e)}', 'error')
    
    return redirect(url_for('admin.import_videos'))


@bp.route('/import/upload', methods=['POST'])
@login_required
@admin_required
def import_upload():
    """Upload video to hosting providers and import"""
    try:
        from api_client import StreamTapeClient, DoodStreamClient, MirroredToClient
        from datetime import datetime
        
        video_url = request.form.get('video_url', '').strip()
        title = request.form.get('title', '').strip()
        providers = request.form.getlist('providers')
        category_id = request.form.get('category_id', type=int)
        
        if not video_url:
            flash('Video URL is required', 'error')
            return redirect(url_for('admin.import_videos'))
        
        if not title:
            title = video_url.split('/')[-1].replace('.mp4', '').replace('.avi', '').replace('-', ' ').title()
        
        hosted_urls = {}
        
        # Upload to selected providers
        for provider in providers:
            try:
                if provider == 'streamtape':
                    client = StreamTapeClient()
                    result = client.upload_from_url(video_url, folder=None)
                    if result and 'id' in result:
                        hosted_urls['streamtape'] = f"https://streamtape.com/e/{result['id']}"
                
                elif provider == 'doodstream':
                    client = DoodStreamClient()
                    result = client.upload_from_url(video_url, title=title)
                    if result and 'filecode' in result:
                        hosted_urls['doodstream'] = f"https://doodstream.com/e/{result['filecode']}"
                
                elif provider == 'mirrored':
                    client = MirroredToClient()
                    result = client.upload_from_url(video_url, title=title)
                    if result and 'id' in result:
                        hosted_urls['mirrored'] = f"https://mirrored.to/embed/{result['id']}"
                        
            except Exception as e:
                flash(f'Upload to {provider} failed: {str(e)}', 'error')
        
        # Create video record with primary hosted URL
        primary_url = next(iter(hosted_urls.values())) if hosted_urls else video_url
        
        video = Video(
            title=title,
            url=primary_url,
            category_id=category_id,
            source_type='uploaded',
            metadata={'hosted_urls': hosted_urls, 'original_url': video_url},
            created_at=datetime.utcnow()
        )
        
        db.session.add(video)
        db.session.commit()
        
        if hosted_urls:
            flash(f'Video uploaded to {len(hosted_urls)} providers and imported successfully', 'success')
        else:
            flash('Video imported with original URL (upload failed)', 'warning')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Upload and import failed: {str(e)}', 'error')
    
    return redirect(url_for('admin.import_videos'))


@bp.route('/import/optimize', methods=['POST'])
@login_required
@admin_required
def import_optimize():
    """Optimize video content with AI"""
    try:
        from ai_service import AIService
        
        video_id = request.form.get('video_id', type=int)
        optimize_title = request.form.get('optimize_title') == 'true'
        optimize_description = request.form.get('optimize_description') == 'true'
        generate_tags = request.form.get('generate_tags') == 'true'
        
        if not video_id:
            flash('No video selected', 'error')
            return redirect(url_for('admin.import_videos'))
        
        video = Video.query.get_or_404(video_id)
        ai_service = AIService()
        
        if not ai_service.is_available():
            flash('AI service not configured', 'error')
            return redirect(url_for('admin.import_videos'))
        
        # Optimize title
        if optimize_title:
            seo_title = ai_service.generate_seo_title(video.title)
            if seo_title:
                video.seo_title = seo_title
        
        # Generate description
        if optimize_description:
            seo_description = ai_service.generate_seo_description(video.title)
            if seo_description:
                video.seo_description = seo_description
        
        # Generate tags
        if generate_tags:
            tags = ai_service.generate_tags(video.title, video.description)
            if tags:
                # Clear existing tags
                video.tags.clear()
                
                # Add new tags
                for tag_name in tags:
                    tag = Tag.query.filter_by(name=tag_name).first()
                    if not tag:
                        tag = Tag(name=tag_name, slug=tag_name.lower().replace(' ', '-'))
                        db.session.add(tag)
                    video.tags.append(tag)
        
        db.session.commit()
        flash(f'Video "{video.title}" optimized successfully', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'AI optimization failed: {str(e)}', 'error')
    
    return redirect(url_for('admin.import_videos'))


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