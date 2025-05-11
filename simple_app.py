"""
VibeStream - Video Tube Platform
Simplified version for initial deployment
"""
import os
import json
import logging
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

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.urandom(24)  # Generate a secure secret key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vibestream.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'

# Apply proxy fix for proper URL generation
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

# Initialize SQLAlchemy
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Initialize app with database
db.init_app(app)

# Simple video model for basic functionality
class Video(db.Model):
    __tablename__ = "videos"
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    url = db.Column(db.String(1024), nullable=False)
    thumbnail_url = db.Column(db.String(1024))
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    is_featured = db.Column(db.Boolean, default=False)

# Category model
class Category(db.Model):
    __tablename__ = "categories"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)

# Create tables
with app.app_context():
    db.create_all()
    
    # Add sample videos if none exist
    if not db.session.query(Video).first():
        logger.info("Adding sample videos...")
        sample_videos = [
            Video(
                title="Sample Video 1",
                description="This is a sample video for demonstration purposes",
                url="https://www.youtube.com/embed/dQw4w9WgXcQ",
                thumbnail_url="https://img.youtube.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
                views=120,
                likes=15,
                is_featured=True
            ),
            Video(
                title="Sample Video 2",
                description="Another sample video for demonstration purposes",
                url="https://www.youtube.com/embed/jfKfPfyJRdk",
                thumbnail_url="https://img.youtube.com/vi/jfKfPfyJRdk/hqdefault.jpg",
                views=85,
                likes=7,
                is_featured=False
            ),
            Video(
                title="Sample Video 3",
                description="Yet another sample video for demonstration purposes",
                url="https://www.youtube.com/embed/5qap5aO4i9A",
                thumbnail_url="https://img.youtube.com/vi/5qap5aO4i9A/hqdefault.jpg",
                views=210,
                likes=32,
                is_featured=True
            )
        ]
        
        db.session.bulk_save_objects(sample_videos)
        db.session.commit()
        logger.info("Added sample videos")
    
    # Add sample categories if none exist
    if not db.session.query(Category).first():
        logger.info("Adding sample categories...")
        sample_categories = [
            Category(
                name="Entertainment",
                slug="entertainment",
                description="Entertainment videos"
            ),
            Category(
                name="Education",
                slug="education",
                description="Educational videos"
            ),
            Category(
                name="Music",
                slug="music",
                description="Music videos"
            ),
            Category(
                name="Technology",
                slug="technology",
                description="Technology-related videos"
            ),
            Category(
                name="Sports",
                slug="sports",
                description="Sports videos"
            )
        ]
        
        db.session.bulk_save_objects(sample_categories)
        db.session.commit()
        logger.info("Added sample categories")

# Home page route
@app.route('/')
def index():
    featured_videos = db.session.query(Video).filter_by(is_featured=True).limit(3).all()
    recent_videos = db.session.query(Video).order_by(Video.id.desc()).limit(6).all()
    
    return render_template(
        'index.html',
        title="VibeStream - Video Content Platform",
        featured_videos=featured_videos,
        recent_videos=recent_videos
    )

# Videos page route
@app.route('/videos')
def videos():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    offset = (page - 1) * per_page
    
    total_count = db.session.query(Video).count()
    total_pages = (total_count + per_page - 1) // per_page
    
    videos_list = db.session.query(Video).order_by(Video.id.desc()).offset(offset).limit(per_page).all()
    
    return render_template(
        'videos.html',
        title="Videos - VibeStream",
        videos=videos_list,
        page=page,
        total_pages=total_pages
    )

# Video detail page route
@app.route('/video/<int:video_id>')
def video_detail(video_id):
    video = db.session.query(Video).filter_by(id=video_id).first()
    
    if not video:
        flash('Video not found', 'error')
        return redirect(url_for('videos'))
    
    # Increment view count
    video.views += 1
    db.session.commit()
    
    # Get related videos (simple implementation)
    related_videos = db.session.query(Video).filter(Video.id != video_id).order_by(db.func.random()).limit(4).all()
    
    return render_template(
        'video_detail.html',
        title=f"{video.title} - VibeStream",
        video=video,
        related_videos=related_videos
    )

# AJAX route for liking a video
@app.route('/video/<int:video_id>/like', methods=['POST'])
def like_video(video_id):
    video = db.session.query(Video).filter_by(id=video_id).first()
    
    if not video:
        return jsonify({'success': False, 'error': 'Video not found'}), 404
    
    video.likes += 1
    db.session.commit()
    
    return jsonify({
        'success': True,
        'id': video.id,
        'likes': video.likes
    })

# Health check endpoint
@app.route('/health')
def health_check():
    return jsonify({"status": "ok"})

# Premium subscription page route
@app.route('/premium')
def premium():
    """Premium subscription page"""
    return render_template('premium.html', title="Premium Subscription - VibeStream")

# Create Stripe checkout session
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
        
        if checkout_session and checkout_session.url:
            return redirect(checkout_session.url, code=303)
        else:
            return jsonify(error="Failed to create checkout session"), 500
            
    except Exception as e:
        logger.error(f"Error in create_checkout_session: {e}")
        return jsonify(error=str(e)), 500

# Checkout success page
@app.route('/checkout/success')
def checkout_success():
    """Handle successful Stripe checkout"""
    return render_template('checkout_success.html', title="Subscription Successful - VibeStream")

# Checkout cancel page
@app.route('/checkout/cancel')
def checkout_cancel():
    """Handle canceled Stripe checkout"""
    return render_template('checkout_cancel.html', title="Subscription Canceled - VibeStream")

# Stripe webhook endpoint
@app.route('/webhook', methods=['POST'])
def webhook_received():
    """Handle Stripe webhook events"""
    webhook_secret = os.environ.get('STRIPE_WEBHOOK_SECRET')
    
    if not request.data:
        return jsonify(error="No data received"), 400
        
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
        try:
            request_data = json.loads(request.data)
            data = request_data['data']
            event_type = request_data['type']
        except Exception as e:
            return jsonify(error=str(e)), 400
    
    logger.info(f'Webhook received: {event_type}')
    
    # Handle the event
    if event_type == 'checkout.session.completed':
        logger.info('Checkout session completed')
        # Here you would typically update your database to mark the user as premium
        
    return jsonify({'status': 'success'})

# Simple admin dashboard
@app.route('/admin')
def admin_dashboard():
    """Admin dashboard"""
    
    # Get statistics for dashboard
    total_videos = db.session.query(Video).count()
    total_views = db.session.query(db.func.sum(Video.views)).scalar() or 0
    total_likes = db.session.query(db.func.sum(Video.likes)).scalar() or 0
    total_categories = db.session.query(Category).count()
    
    # Get recent videos
    recent_videos = db.session.query(Video).order_by(Video.id.desc()).limit(10).all()
    
    return render_template(
        'admin/dashboard.html',
        active_page='dashboard',
        title="Admin Dashboard - VibeStream",
        total_videos=total_videos,
        total_views=total_views,
        total_likes=total_likes,
        total_categories=total_categories,
        recent_videos=recent_videos,
        streamtape_status=bool(os.environ.get('STREAMTAPE_LOGIN') and os.environ.get('STREAMTAPE_KEY')),
        doodstream_status=bool(os.environ.get('DOODSTREAM_API_KEY')),
        stripe_status=bool(os.environ.get('STRIPE_SECRET_KEY'))
    )

# Admin videos management page
@app.route('/admin/videos')
def admin_videos():
    """Admin videos management"""
    
    page = request.args.get('page', 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page
    
    # Get search and filter parameters
    search_query = request.args.get('search', '')
    
    # Build query
    query = db.session.query(Video)
    
    if search_query:
        query = query.filter(Video.title.like(f'%{search_query}%'))
    
    # Count total for pagination
    total_count = query.count()
    total_pages = (total_count + per_page - 1) // per_page
    
    # Get paginated videos
    videos = query.order_by(Video.id.desc()).offset(offset).limit(per_page).all()
    
    # Get categories for filter dropdown
    categories = db.session.query(Category).all()
    
    return render_template(
        'admin/videos.html',
        active_page='videos',
        title="Manage Videos - VibeStream Admin",
        videos=videos,
        page=page,
        total_pages=total_pages,
        categories=categories,
        search_query=search_query
    )

# Start the server if running directly
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)