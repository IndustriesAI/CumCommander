"""
VibeStream - Video Tube Platform
Main application entry point
"""
import os
import json
import logging
import datetime
import stripe
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Set up Stripe
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info("VibeStream application initialized")

# Initialize database
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "vibestream_secret_key")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Configure database
# Use SQLite for now as PostgreSQL endpoint appears to be disabled
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///vibestream.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
logger.info(f"Database configured to connect to: {app.config['SQLALCHEMY_DATABASE_URI']}")

# Initialize app with database
db.init_app(app)

# Category model
class Category(db.Model):
    __tablename__ = "categories"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

# Simple video model for basic functionality
class Video(db.Model):
    __tablename__ = "simple_videos"
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    url = db.Column(db.String(1024), nullable=False)
    thumbnail_url = db.Column(db.String(1024))
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    is_featured = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    is_premium = db.Column(db.Boolean, default=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id', ondelete='SET NULL'), nullable=True)
    seo_title = db.Column(db.String(255))
    seo_description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    # Relationship to category
    category = db.relationship('Category', backref=db.backref('videos', lazy=True))

# Create tables
with app.app_context():
    db.create_all()
    
    # Add sample data if no videos exist
    if not Video.query.first():
        sample_videos = [
            {
                "title": "Introduction to VibeStream",
                "description": "Learn how to use the VibeStream platform for video content management and discovery.",
                "url": "https://example.com/video1",
                "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Introduction+to+VibeStream", 
                "is_featured": True
            },
            {
                "title": "Content Monetization Strategies",
                "description": "Discover the best ways to monetize your video content using VibeStream's tools.",
                "url": "https://example.com/video2",
                "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Content+Monetization", 
                "is_featured": True
            },
            {
                "title": "Social Media Integration Guide",
                "description": "How to effectively share your videos across multiple social platforms.",
                "url": "https://example.com/video3",
                "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Social+Media+Integration", 
                "is_featured": False
            },
        ]
        
        for video_data in sample_videos:
            video = Video(**video_data)
            db.session.add(video)
        
        db.session.commit()
        logger.info("Added sample videos to database")

# Routes
@app.route('/')
def index():
    featured_videos = Video.query.filter_by(is_featured=True).all()
    latest_videos = Video.query.order_by(Video.id.desc()).limit(6).all()
    return render_template('index.html', 
                           featured_videos=featured_videos, 
                           latest_videos=latest_videos, 
                           title="VibeStream - Video Content Platform")

@app.route('/videos')
def videos():
    all_videos = Video.query.order_by(Video.id.desc()).all()
    return render_template('videos.html', 
                           videos=all_videos, 
                           title="All Videos - VibeStream")

@app.route('/videos/<int:video_id>')
def video_detail(video_id):
    video = Video.query.get_or_404(video_id)
    # Increment view count
    video.views += 1
    db.session.commit()
    return render_template('video_detail.html', 
                           video=video, 
                           title=f"{video.title} - VibeStream")

@app.route('/api/videos')
def api_videos():
    videos = Video.query.all()
    result = [
        {
            'id': video.id,
            'title': video.title,
            'description': video.description,
            'url': video.url,
            'thumbnail_url': video.thumbnail_url,
            'views': video.views,
            'likes': video.likes,
            'is_featured': video.is_featured
        } for video in videos
    ]
    return jsonify(result)

@app.route('/api/videos/<int:video_id>/like', methods=['POST'])
def like_video(video_id):
    video = Video.query.get_or_404(video_id)
    video.likes += 1
    db.session.commit()
    return jsonify({
        'id': video.id,
        'likes': video.likes
    })

@app.route('/health')
def health_check():
    return jsonify({"status": "ok"})

# Admin routes
@app.route('/admin')
def admin_index():
    """Admin index route - redirect to dashboard"""
    # TODO: Add admin authentication check
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard"""
    # TODO: Add admin authentication check
    
    # Get statistics for dashboard
    total_videos = db.session.query(Video).count()
    total_views = db.session.query(db.func.sum(Video.views)).scalar() or 0
    total_likes = db.session.query(db.func.sum(Video.likes)).scalar() or 0
    # TODO: Replace with actual category count
    total_categories = 10
    
    # Get recent videos
    recent_videos = db.session.query(Video).order_by(Video.id.desc()).limit(10).all()
    
    # Check API credentials status
    streamtape_status = bool(os.environ.get('STREAMTAPE_LOGIN') and os.environ.get('STREAMTAPE_KEY'))
    doodstream_status = bool(os.environ.get('DOODSTREAM_API_KEY'))
    stripe_status = bool(os.environ.get('STRIPE_SECRET_KEY'))
    
    return render_template(
        'admin/dashboard.html',
        active_page='dashboard',
        total_videos=total_videos,
        total_views=total_views,
        total_likes=total_likes,
        total_categories=total_categories,
        recent_videos=recent_videos,
        streamtape_status=streamtape_status,
        doodstream_status=doodstream_status,
        stripe_status=stripe_status
    )

@app.route('/admin/videos')
def admin_videos():
    """Admin videos management"""
    # TODO: Add admin authentication check
    
    page = request.args.get('page', 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page
    
    # Get search and filter parameters
    search_query = request.args.get('search', '')
    selected_category = request.args.get('category', type=int)
    status = request.args.get('status', '')
    
    # Build query
    query = db.session.query(Video)
    
    if search_query:
        query = query.filter(Video.title.ilike(f'%{search_query}%'))
    
    if selected_category:
        query = query.filter(Video.category_id == selected_category)
    
    if status == 'featured':
        query = query.filter(Video.is_featured == True)
    elif status == 'active':
        query = query.filter(Video.is_active == True)
    elif status == 'inactive':
        query = query.filter(Video.is_active == False)
    
    # Count total for pagination
    total_count = query.count()
    total_pages = (total_count + per_page - 1) // per_page
    
    # Get paginated videos
    videos = query.order_by(Video.id.desc()).offset(offset).limit(per_page).all()
    
    # TODO: Replace with actual categories
    categories = []
    
    return render_template(
        'admin/videos.html',
        active_page='videos',
        videos=videos,
        page=page,
        total_pages=total_pages,
        search_query=search_query,
        selected_category=selected_category,
        status=status,
        categories=categories
    )

@app.route('/admin/videos/add', methods=['GET', 'POST'])
def admin_video_add():
    """Add new video"""
    # TODO: Add admin authentication check
    
    if request.method == 'POST':
        # Process form submission
        title = request.form.get('title')
        description = request.form.get('description', '')
        url = request.form.get('url')
        thumbnail_url = request.form.get('thumbnail_url')
        category_id = request.form.get('category_id', type=int)
        is_featured = 'is_featured' in request.form
        is_active = 'is_active' in request.form
        is_premium = 'is_premium' in request.form
        
        # Create new video
        video = Video()
        video.title = title
        video.description = description
        video.url = url
        video.thumbnail_url = thumbnail_url
        video.category_id = category_id
        video.is_featured = is_featured
        video.is_active = is_active
        video.is_premium = is_premium
        
        # Handle thumbnail upload
        thumbnail_file = request.files.get('thumbnail')
        if thumbnail_file and thumbnail_file.filename:
            # TODO: Implement file upload and storage
            pass
        
        db.session.add(video)
        db.session.commit()
        
        flash('Video added successfully!', 'success')
        return redirect(url_for('admin_videos'))
    
    # TODO: Replace with actual categories
    categories = []
    
    return render_template(
        'admin/video_form.html',
        active_page='videos',
        video=None,
        categories=categories
    )

@app.route('/admin/videos/edit/<int:video_id>', methods=['GET', 'POST'])
def admin_video_edit(video_id):
    """Edit existing video"""
    # TODO: Add admin authentication check
    
    video = db.session.query(Video).filter_by(id=video_id).first()
    if not video:
        flash('Video not found', 'error')
        return redirect(url_for('admin_videos'))
    
    if request.method == 'POST':
        # Process form submission
        video.title = request.form.get('title')
        video.description = request.form.get('description', '')
        video.url = request.form.get('url')
        video.category_id = request.form.get('category_id', type=int)
        video.is_featured = 'is_featured' in request.form
        video.is_active = 'is_active' in request.form
        video.is_premium = 'is_premium' in request.form
        
        # Update thumbnail URL if provided
        thumbnail_url = request.form.get('thumbnail_url')
        if thumbnail_url:
            video.thumbnail_url = thumbnail_url
        
        # Handle thumbnail upload
        thumbnail_file = request.files.get('thumbnail')
        if thumbnail_file and thumbnail_file.filename:
            # TODO: Implement file upload and storage
            pass
        
        # Handle SEO fields
        video.seo_title = request.form.get('seo_title', '')
        video.seo_description = request.form.get('seo_description', '')
        
        db.session.commit()
        
        flash('Video updated successfully!', 'success')
        return redirect(url_for('admin_videos'))
    
    # TODO: Replace with actual categories
    categories = []
    
    return render_template(
        'admin/video_form.html',
        active_page='videos',
        video=video,
        categories=categories
    )

@app.route('/admin/videos/delete/<int:video_id>')
def admin_video_delete(video_id):
    """Delete video"""
    # TODO: Add admin authentication check
    
    video = db.session.query(Video).filter_by(id=video_id).first()
    if not video:
        flash('Video not found', 'error')
        return redirect(url_for('admin_videos'))
        
    db.session.delete(video)
    db.session.commit()
    
    flash('Video deleted successfully!', 'success')
    return redirect(url_for('admin_videos'))

@app.route('/admin/videos/feature/<int:video_id>', methods=['POST'])
def admin_video_feature(video_id):
    """Toggle video featured status"""
    # TODO: Add admin authentication check
    
    data = request.json
    is_featured = data.get('is_featured', False) if request.json else False
    
    video = db.session.query(Video).filter_by(id=video_id).first()
    if not video:
        return jsonify({'success': False, 'error': 'Video not found'}), 404
        
    video.is_featured = is_featured
    db.session.commit()
    
    return jsonify({'success': True})

@app.route('/admin/import')
def admin_import():
    """Import videos from external sources"""
    # TODO: Add admin authentication check
    
    # Get search parameters
    search_query = request.args.get('q', '')
    source = request.args.get('source', 'eporner')
    page = request.args.get('page', 1, type=int)
    selected_category = request.args.get('category', type=int)
    
    search_results = []
    total_pages = 1
    
    if search_query:
        # TODO: Implement actual search from external API
        # For now, return empty results
        pass
    
    # TODO: Replace with actual categories and import jobs
    categories = []
    import_jobs = []
    
    return render_template(
        'admin/import.html',
        active_page='videos',
        search_query=search_query,
        source=source,
        page=page,
        total_pages=total_pages,
        selected_category=selected_category,
        search_results=search_results,
        categories=categories,
        import_jobs=import_jobs
    )

@app.route('/admin/import', methods=['POST'])
def admin_import_video():
    """Import a specific video"""
    # TODO: Add admin authentication check
    
    video_id = request.form.get('video_id')
    source = request.form.get('source')
    category_id = request.form.get('category_id', type=int)
    
    # TODO: Implement actual import logic
    
    flash('Video import started!', 'success')
    return redirect(url_for('admin_import'))

@app.route('/admin/import/url', methods=['POST'])
def admin_import_url():
    """Import a video from URL"""
    # TODO: Add admin authentication check
    
    url = request.form.get('url')
    providers = request.form.getlist('providers')
    category_id = request.form.get('category_id', type=int)
    
    # TODO: Implement actual URL import logic
    
    flash('Video import from URL started!', 'success')
    return redirect(url_for('admin_import'))

@app.route('/admin/ai/suggest-tags', methods=['POST'])
def admin_ai_suggest_tags():
    """Suggest tags for a video using AI"""
    # TODO: Add admin authentication check
    
    data = request.json
    title = data.get('title', '')
    description = data.get('description', '')
    
    # TODO: Replace with actual AI-powered tag suggestion
    # For now, return some generic tags based on the title
    suggested_tags = []
    
    if title:
        words = title.lower().split()
        for word in words:
            if len(word) > 3 and word not in suggested_tags:
                suggested_tags.append(word)
    
    return jsonify({'success': True, 'tags': suggested_tags[:5]})

# Stripe integration routes
@app.route('/premium')
def premium():
    """Premium subscription page"""
    return render_template('premium.html', title="Premium Subscription - VibeStream")

@app.route('/create-checkout-session', methods=['POST'])
def create_checkout_session():
    """Create a Stripe checkout session for premium subscription"""
    try:
        # Get the proper domain url based on whether this is a deployment or local dev
        YOUR_DOMAIN = os.environ.get('REPLIT_DEV_DOMAIN', 'localhost:5000')
        if 'localhost' in YOUR_DOMAIN:
            YOUR_DOMAIN = 'http://' + YOUR_DOMAIN
        else:
            YOUR_DOMAIN = 'https://' + YOUR_DOMAIN

        # Create price ID - in production, this would come from your database
        prices = stripe.Price.list(
            lookup_keys=['premium_monthly'],
            expand=['data.product']
        )

        price_id = None
        # Check if price exists
        if not prices.data:
            # Create a product and price if they don't exist
            product = stripe.Product.create(
                name="VibeStream Premium",
                description="Full access to premium content and features",
            )
            price = stripe.Price.create(
                product=product.id,
                unit_amount=999,  # $9.99
                currency="usd",
                recurring={"interval": "month"},
                lookup_key="premium_monthly",
            )
            price_id = price.id
        else:
            price_id = prices.data[0].id

        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    'price': price_id,
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url=YOUR_DOMAIN + '/checkout/success',
            cancel_url=YOUR_DOMAIN + '/checkout/cancel',
        )
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        logger.error(f"Error in create_checkout_session: {e}")
        return jsonify(error=str(e)), 500

@app.route('/checkout/success')
def checkout_success():
    """Handle successful Stripe checkout"""
    return render_template('checkout_success.html', title="Subscription Successful - VibeStream")

@app.route('/checkout/cancel')
def checkout_cancel():
    """Handle canceled Stripe checkout"""
    return render_template('checkout_cancel.html', title="Subscription Canceled - VibeStream")

@app.route('/webhook', methods=['POST'])
def webhook_received():
    """Handle Stripe webhook events"""
    webhook_secret = os.environ.get('STRIPE_WEBHOOK_SECRET')
    request_data = json.loads(request.data)

    if webhook_secret:
        # Retrieve the event by verifying the signature using the raw body and secret
        signature = request.headers.get('stripe-signature')
        try:
            event = stripe.Webhook.construct_event(
                payload=request.data, sig_header=signature, secret=webhook_secret)
            data = event['data']
        except Exception as e:
            return jsonify(error=str(e)), 400
        
        # Get the type of webhook event
        event_type = event['type']
    else:
        data = request_data['data']
        event_type = request_data['type']
    
    data_object = data['object']
    
    logger.info(f'Webhook received: {event_type}')
    
    # Handle the event
    if event_type == 'checkout.session.completed':
        logger.info('Checkout session completed')
        # Here you would typically update your database to mark the user as premium
        
    return jsonify({'status': 'success'})

# For gunicorn or running directly
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)