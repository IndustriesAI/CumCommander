"""
VibeStream - Video Tube Platform
Complete application with database integration and API fetching
"""
import os
import json
import logging
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from sqlalchemy import or_

# Import models
from models import db, Video, Category, Tag, User, ProcessingQueue, Setting, video_tags
# Import API clients
from api_client import EPornerClient, DoodStreamClient, StreamTapeClient
from tubecorporate_client import TubeCorporateClient

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info("VibeStream application initialized")

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "vibestream_development_key")

# Use SQLite database
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///vibestream.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Max content size for uploads (50MB)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

# Initialize database
db.init_app(app)

# Initialize API clients
eporner_client = EPornerClient()
doodstream_client = DoodStreamClient()
streamtape_client = StreamTapeClient()
tubecorporate_client = TubeCorporateClient()

# Helper functions
def get_setting(key, default=None):
    """Get setting from database"""
    setting = Setting.query.filter_by(key=key).first()
    return setting.value if setting else default

def set_setting(key, value, description=None):
    """Set setting in database"""
    setting = Setting.query.filter_by(key=key).first()
    if setting:
        setting.value = value
        if description:
            setting.description = description
    else:
        setting = Setting(key=key, value=value, description=description)
        db.session.add(setting)
    db.session.commit()
    return setting

def slugify(text):
    """Create a URL-friendly slug from text"""
    import re
    from unidecode import unidecode
    text = unidecode(text).lower()
    return re.sub(r'[^a-z0-9]+', '-', text).strip('-')

def create_or_get_tag(name):
    """Create a new tag or get existing one"""
    tag = Tag.query.filter_by(name=name).first()
    if not tag:
        slug = slugify(name)
        tag = Tag(name=name, slug=slug)
        db.session.add(tag)
        db.session.commit()
    return tag

# Frontend routes
@app.route("/")
def index():
    """Home page showing featured and latest videos"""
    featured_videos = Video.query.filter_by(is_featured=True, is_active=True).limit(6).all()
    latest_videos = Video.query.filter_by(is_active=True).order_by(Video.created_at.desc()).limit(12).all()
    
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        "index.html", 
        featured_videos=featured_videos, 
        latest_videos=latest_videos,
        categories=categories
    )

@app.route("/videos")
def videos():
    """Show all videos"""
    page = request.args.get("page", 1, type=int)
    per_page = int(get_setting("videos_per_page", "12"))
    
    query = Video.query.filter_by(is_active=True)
    
    # Filter by category if provided
    category_slug = request.args.get("category")
    if category_slug:
        category = Category.query.filter_by(slug=category_slug, is_active=True).first_or_404()
        query = query.filter_by(category_id=category.id)
    
    # Filter by search term if provided
    search = request.args.get("search")
    if search:
        query = query.filter(
            or_(
                Video.title.ilike(f"%{search}%"),
                Video.description.ilike(f"%{search}%")
            )
        )
    
    # Sort results
    sort = request.args.get("sort", "newest")
    if sort == "newest":
        query = query.order_by(Video.created_at.desc())
    elif sort == "oldest":
        query = query.order_by(Video.created_at.asc())
    elif sort == "views":
        query = query.order_by(Video.views.desc())
    elif sort == "likes":
        query = query.order_by(Video.likes.desc())
    
    # Paginate results
    videos = query.paginate(page=page, per_page=per_page)
    
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        "videos.html", 
        videos=videos,
        categories=categories,
        category_slug=category_slug,
        search=search,
        sort=sort
    )

@app.route("/videos/<int:video_id>")
def video_detail(video_id):
    """Show video details and increment view count"""
    video = Video.query.filter_by(id=video_id, is_active=True).first_or_404()
    
    # Increment view count
    video.views += 1
    db.session.commit()
    
    # Get related videos
    related_videos = []
    if video.category_id:
        related_videos = Video.query.filter(
            Video.category_id == video.category_id,
            Video.id != video.id,
            Video.is_active == True
        ).limit(4).all()
    
    # If not enough related videos by category, add some by tags
    if len(related_videos) < 4 and video.tags:
        tag_ids = [tag.id for tag in video.tags]
        tag_related = Video.query.join(video_tags).filter(
            video_tags.c.tag_id.in_(tag_ids),
            Video.id != video.id,
            Video.id.notin_([v.id for v in related_videos]),
            Video.is_active == True
        ).limit(4 - len(related_videos)).all()
        related_videos.extend(tag_related)
    
    # If still not enough related videos, add some recent ones
    if len(related_videos) < 4:
        recent_videos = Video.query.filter(
            Video.id != video.id,
            Video.id.notin_([v.id for v in related_videos]),
            Video.is_active == True
        ).order_by(Video.created_at.desc()).limit(4 - len(related_videos)).all()
        related_videos.extend(recent_videos)
    
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        "video_detail.html", 
        video=video, 
        related_videos=related_videos,
        categories=categories
    )

@app.route("/categories/<string:slug>")
def category_videos(slug):
    """Show videos in a specific category"""
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    page = request.args.get("page", 1, type=int)
    per_page = int(get_setting("videos_per_page", "12"))
    
    videos = Video.query.filter_by(
        category_id=category.id, 
        is_active=True
    ).order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        "category_videos.html", 
        category=category, 
        videos=videos,
        categories=categories
    )

@app.route("/tags/<string:slug>")
def tag_videos(slug):
    """Show videos with a specific tag"""
    tag = Tag.query.filter_by(slug=slug).first_or_404()
    
    page = request.args.get("page", 1, type=int)
    per_page = int(get_setting("videos_per_page", "12"))
    
    videos = Video.query.join(video_tags).join(Tag).filter(
        Tag.id == tag.id,
        Video.is_active == True
    ).order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        "tag_videos.html", 
        tag=tag, 
        videos=videos,
        categories=categories
    )

@app.route("/search")
def search():
    """Search for videos"""
    query = request.args.get("q", "")
    if not query:
        return redirect(url_for("videos"))
    
    page = request.args.get("page", 1, type=int)
    per_page = int(get_setting("videos_per_page", "12"))
    
    videos = Video.query.filter(
        Video.is_active == True,
        or_(
            Video.title.ilike(f"%{query}%"),
            Video.description.ilike(f"%{query}%")
        )
    ).order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template(
        "search.html", 
        query=query, 
        videos=videos,
        categories=categories
    )

# API routes
@app.route("/api/videos", methods=["GET"])
def api_videos():
    """Return JSON list of videos for API consumption"""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    
    query = Video.query.filter_by(is_active=True)
    
    # Filter by category if provided
    category_id = request.args.get("category_id", type=int)
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    # Filter by search term if provided
    search = request.args.get("search")
    if search:
        query = query.filter(
            or_(
                Video.title.ilike(f"%{search}%"),
                Video.description.ilike(f"%{search}%")
            )
        )
    
    # Sort results
    sort = request.args.get("sort", "newest")
    if sort == "newest":
        query = query.order_by(Video.created_at.desc())
    elif sort == "oldest":
        query = query.order_by(Video.created_at.asc())
    elif sort == "views":
        query = query.order_by(Video.views.desc())
    elif sort == "likes":
        query = query.order_by(Video.likes.desc())
    
    # Paginate results
    paginated_videos = query.paginate(page=page, per_page=per_page)
    
    result = {
        "videos": [video.to_dict() for video in paginated_videos.items],
        "page": page,
        "per_page": per_page,
        "total": paginated_videos.total,
        "pages": paginated_videos.pages,
        "has_prev": paginated_videos.has_prev,
        "has_next": paginated_videos.has_next
    }
    
    return jsonify(result)

@app.route("/api/videos/<int:video_id>", methods=["GET"])
def api_video_detail(video_id):
    """Return JSON details for a specific video"""
    video = Video.query.filter_by(id=video_id, is_active=True).first_or_404()
    return jsonify(video.to_dict())

@app.route("/api/videos/<int:video_id>/like", methods=["POST"])
def like_video(video_id):
    """Increment like count for a video"""
    video = Video.query.filter_by(id=video_id, is_active=True).first_or_404()
    video.likes += 1
    db.session.commit()
    return jsonify({"success": True, "likes": video.likes})

@app.route("/api/categories", methods=["GET"])
def api_categories():
    """Return JSON list of categories"""
    categories = Category.query.filter_by(is_active=True).all()
    return jsonify({
        "categories": [category.to_dict() for category in categories]
    })

@app.route("/api/tags", methods=["GET"])
def api_tags():
    """Return JSON list of tags"""
    tags = Tag.query.all()
    return jsonify({
        "tags": [tag.to_dict() for tag in tags]
    })

# Health check endpoint
@app.route("/health")
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "ok", "version": "1.0.0"})

# Admin routes
def admin_required(f):
    """Admin authorization decorator"""
    def decorated_function(*args, **kwargs):
        # Check if user is logged in and is admin
        user_id = request.cookies.get("user_id")
        if not user_id:
            return redirect(url_for("admin_login"))
        
        user = User.query.filter_by(id=user_id, is_active=True, is_admin=True).first()
        if not user:
            return redirect(url_for("admin_login"))
        
        return f(*args, **kwargs)
    
    decorated_function.__name__ = f.__name__
    return decorated_function

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Admin login page"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        user = User.query.filter_by(username=username, is_active=True).first()
        
        if user and check_password_hash(user.password_hash, password):
            # Check if user is admin
            if not user.is_admin:
                flash("You do not have admin privileges", "danger")
                return render_template("admin/login.html")
            
            # Create a response with cookies
            response = redirect(url_for("admin_dashboard"))
            response.set_cookie("user_id", str(user.id))
            return response
        
        flash("Invalid username or password", "danger")
    
    return render_template("admin/login.html")

@app.route("/admin/logout")
def admin_logout():
    """Admin logout"""
    response = redirect(url_for("admin_login"))
    response.delete_cookie("user_id")
    return response

@app.route("/admin")
@admin_required
def admin_index():
    """Admin index route - redirect to dashboard"""
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    # Get stats
    video_count = Video.query.count()
    category_count = Category.query.count()
    tag_count = Tag.query.count()
    queue_count = ProcessingQueue.query.count()
    pending_count = ProcessingQueue.query.filter_by(status="pending").count()
    
    # Get recent videos
    recent_videos = Video.query.order_by(Video.created_at.desc()).limit(5).all()
    
    # Get pending queue items
    pending_queue = ProcessingQueue.query.filter_by(status="pending").order_by(ProcessingQueue.created_at.desc()).limit(5).all()
    
    return render_template(
        "admin/dashboard.html", 
        video_count=video_count,
        category_count=category_count,
        tag_count=tag_count,
        queue_count=queue_count,
        pending_count=pending_count,
        recent_videos=recent_videos,
        pending_queue=pending_queue
    )

@app.route("/admin/videos")
@admin_required
def admin_videos():
    """Admin videos management"""
    page = request.args.get("page", 1, type=int)
    per_page = 20
    
    # Get filter parameters
    category_id = request.args.get("category_id", type=int)
    is_featured = request.args.get("is_featured", type=int)
    is_premium = request.args.get("is_premium", type=int)
    is_active = request.args.get("is_active", type=int, default=1)
    search = request.args.get("search", "")
    
    # Build query
    query = Video.query
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if is_featured is not None:
        query = query.filter_by(is_featured=bool(is_featured))
    
    if is_premium is not None:
        query = query.filter_by(is_premium=bool(is_premium))
    
    if is_active is not None:
        query = query.filter_by(is_active=bool(is_active))
    
    if search:
        query = query.filter(
            or_(
                Video.title.ilike(f"%{search}%"),
                Video.description.ilike(f"%{search}%")
            )
        )
    
    # Paginate results
    videos = query.order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    
    # Get categories for filter
    categories = Category.query.all()
    
    return render_template(
        "admin/videos.html", 
        videos=videos,
        categories=categories,
        category_id=category_id,
        is_featured=is_featured,
        is_premium=is_premium,
        is_active=is_active,
        search=search
    )

@app.route("/admin/videos/edit/<int:video_id>", methods=["GET", "POST"])
@admin_required
def admin_edit_video(video_id):
    """Admin edit video"""
    video = Video.query.get_or_404(video_id)
    
    if request.method == "POST":
        # Update video
        video.title = request.form.get("title")
        video.description = request.form.get("description", "")
        video.category_id = request.form.get("category_id", type=int)
        video.is_featured = "is_featured" in request.form
        video.is_premium = "is_premium" in request.form
        video.is_active = "is_active" in request.form
        
        # Update thumbnail if provided
        thumbnail_url = request.form.get("thumbnail_url")
        if thumbnail_url:
            video.thumbnail_url = thumbnail_url
        
        # Update tags
        tags_input = request.form.get("tags", "")
        if tags_input:
            # Clear existing tags
            video.tags = []
            
            # Add new tags
            tag_names = [t.strip() for t in tags_input.split(",") if t.strip()]
            for tag_name in tag_names:
                tag = create_or_get_tag(tag_name)
                video.tags.append(tag)
        
        db.session.commit()
        flash("Video updated successfully", "success")
        return redirect(url_for("admin_videos"))
    
    # Get categories for select
    categories = Category.query.all()
    
    # Get tags as comma-separated string
    tags = ", ".join([tag.name for tag in video.tags])
    
    return render_template(
        "admin/edit_video.html", 
        video=video,
        categories=categories,
        tags=tags
    )

@app.route("/admin/videos/delete/<int:video_id>", methods=["POST"])
@admin_required
def admin_delete_video(video_id):
    """Admin delete video"""
    video = Video.query.get_or_404(video_id)
    
    # Remove video
    db.session.delete(video)
    db.session.commit()
    
    flash("Video deleted successfully", "success")
    return redirect(url_for("admin_videos"))

@app.route("/admin/categories")
@admin_required
def admin_categories():
    """Admin categories management"""
    categories = Category.query.order_by(Category.name).all()
    return render_template("admin/categories.html", categories=categories)

@app.route("/admin/categories/add", methods=["GET", "POST"])
@admin_required
def admin_add_category():
    """Admin add category"""
    if request.method == "POST":
        name = request.form.get("name")
        slug = request.form.get("slug") or slugify(name)
        description = request.form.get("description", "")
        is_active = "is_active" in request.form
        
        # Check if slug exists
        existing = Category.query.filter_by(slug=slug).first()
        if existing:
            flash("A category with this slug already exists", "danger")
            return render_template("admin/add_category.html", form=request.form)
        
        # Create category
        category = Category(
            name=name,
            slug=slug,
            description=description,
            is_active=is_active
        )
        
        db.session.add(category)
        db.session.commit()
        
        flash("Category added successfully", "success")
        return redirect(url_for("admin_categories"))
    
    return render_template("admin/add_category.html")

@app.route("/admin/categories/edit/<int:category_id>", methods=["GET", "POST"])
@admin_required
def admin_edit_category(category_id):
    """Admin edit category"""
    category = Category.query.get_or_404(category_id)
    
    if request.method == "POST":
        name = request.form.get("name")
        slug = request.form.get("slug") or slugify(name)
        description = request.form.get("description", "")
        is_active = "is_active" in request.form
        
        # Check if slug exists and is not this category
        existing = Category.query.filter(Category.slug == slug, Category.id != category_id).first()
        if existing:
            flash("A category with this slug already exists", "danger")
            return render_template("admin/edit_category.html", category=category)
        
        # Update category
        category.name = name
        category.slug = slug
        category.description = description
        category.is_active = is_active
        
        db.session.commit()
        
        flash("Category updated successfully", "success")
        return redirect(url_for("admin_categories"))
    
    return render_template("admin/edit_category.html", category=category)

@app.route("/admin/categories/delete/<int:category_id>", methods=["POST"])
@admin_required
def admin_delete_category(category_id):
    """Admin delete category"""
    category = Category.query.get_or_404(category_id)
    
    # Check if category has videos
    if category.videos:
        flash("Cannot delete category with associated videos", "danger")
        return redirect(url_for("admin_categories"))
    
    # Remove category
    db.session.delete(category)
    db.session.commit()
    
    flash("Category deleted successfully", "success")
    return redirect(url_for("admin_categories"))

@app.route("/admin/tags")
@admin_required
def admin_tags():
    """Admin tags management"""
    tags = Tag.query.order_by(Tag.name).all()
    return render_template("admin/tags.html", tags=tags)

@app.route("/admin/tags/delete/<int:tag_id>", methods=["POST"])
@admin_required
def admin_delete_tag(tag_id):
    """Admin delete tag"""
    tag = Tag.query.get_or_404(tag_id)
    
    # Remove tag from all videos
    tag.videos = []
    
    # Remove tag
    db.session.delete(tag)
    db.session.commit()
    
    flash("Tag deleted successfully", "success")
    return redirect(url_for("admin_tags"))

@app.route("/admin/fetch", methods=["GET", "POST"])
@admin_required
def admin_fetch():
    """Admin fetch videos from external sources"""
    if request.method == "POST":
        source = request.form.get("source")
        search_term = request.form.get("search_term", "")
        category = request.form.get("category")
        count = int(request.form.get("count", "10"))
        
        # Check if source is supported
        if source == "eporner":
            # Fetch videos from EPorner
            results = eporner_client.search_videos(query=search_term, per_page=count)
            
            videos_added = 0
            category_obj = None
            
            if category:
                category_obj = Category.query.get(category)
            
            if "videos" in results:
                for video_data in results.get("videos", []):
                    # Check if video already exists
                    existing = Video.query.filter_by(external_id=video_data.get("id"), source="eporner").first()
                    if not existing:
                        # Create new video
                        video = Video(
                            external_id=video_data.get("id"),
                            source="eporner",
                            title=video_data.get("title", ""),
                            description=video_data.get("description", ""),
                            duration=video_data.get("length_sec", 0),
                            url=f"https://www.eporner.com/video-{video_data.get('id')}/",
                            embed_url=f"https://www.eporner.com/embed/{video_data.get('id')}/",
                            thumbnail_url=video_data.get("default_thumb", {}).get("src", ""),
                            views=video_data.get("views", 0),
                            likes=0,
                            is_featured=False,
                            is_premium=False,
                            is_active=True,
                            category=category_obj
                        )
                        
                        # Add tags
                        for tag_name in video_data.get("tags", []):
                            tag = create_or_get_tag(tag_name)
                            video.tags.append(tag)
                        
                        db.session.add(video)
                        videos_added += 1
            
            db.session.commit()
            
            flash(f"Added {videos_added} videos from EPorner", "success")
            return redirect(url_for("admin_videos"))
        
        flash("Unsupported source", "danger")
    
    categories = Category.query.all()
    return render_template("admin/fetch.html", categories=categories)

@app.route("/admin/queue")
@admin_required
def admin_queue():
    """Admin processing queue"""
    page = request.args.get("page", 1, type=int)
    per_page = 20
    
    # Get filter parameters
    status = request.args.get("status")
    source = request.args.get("source")
    
    # Build query
    query = ProcessingQueue.query
    
    if status:
        query = query.filter_by(status=status)
    
    if source:
        query = query.filter_by(source=source)
    
    # Paginate results
    queue_items = query.order_by(ProcessingQueue.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return render_template(
        "admin/queue.html", 
        queue_items=queue_items,
        status=status,
        source=source
    )

@app.route("/admin/queue/delete/<int:queue_id>", methods=["POST"])
@admin_required
def admin_delete_queue_item(queue_id):
    """Admin delete queue item"""
    queue_item = ProcessingQueue.query.get_or_404(queue_id)
    
    # Remove queue item
    db.session.delete(queue_item)
    db.session.commit()
    
    flash("Queue item deleted successfully", "success")
    return redirect(url_for("admin_queue"))

@app.route("/admin/settings", methods=["GET", "POST"])
@admin_required
def admin_settings():
    """Admin settings"""
    if request.method == "POST":
        # Update settings
        settings = {
            "site_name": request.form.get("site_name", "VibeStream"),
            "site_description": request.form.get("site_description", "Video Streaming Platform"),
            "videos_per_page": request.form.get("videos_per_page", "12"),
            "allow_registration": "allow_registration" in request.form,
            "enable_premium": "enable_premium" in request.form,
            "enable_ads": "enable_ads" in request.form
        }
        
        for key, value in settings.items():
            set_setting(key, value)
        
        flash("Settings updated successfully", "success")
        return redirect(url_for("admin_settings"))
    
    # Get current settings
    settings = {
        "site_name": get_setting("site_name", "VibeStream"),
        "site_description": get_setting("site_description", "Video Streaming Platform"),
        "videos_per_page": get_setting("videos_per_page", "12"),
        "allow_registration": get_setting("allow_registration", "0") == "1",
        "enable_premium": get_setting("enable_premium", "0") == "1",
        "enable_ads": get_setting("enable_ads", "0") == "1"
    }
    
    return render_template("admin/settings.html", settings=settings)

@app.route("/admin/tubecorporate")
@admin_required
def admin_tubecorporate():
    """Admin TubeCorporate integration page"""
    categories = Category.query.all()
    return render_template("admin/tubecorporate.html", categories=categories)

@app.route("/admin/tubecorporate/pipeline")
@admin_required
def admin_tubecorporate_pipeline():
    """TubeCorporate to Mirrored.to pipeline management"""
    return render_template("admin/tubecorporate_pipeline.html")

# Initialize database and admin user
def init_db():
    """Initialize database with required data"""
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Create admin user if no users exist
        if not User.query.first():
            admin_user = User(
                username="admin",
                email="admin@vibestream.com",
                password_hash=generate_password_hash("admin123"),
                is_active=True,
                is_admin=True
            )
            db.session.add(admin_user)
            db.session.commit()
            logger.info("Created admin user")
        
        # Create default categories if none exist
        if not Category.query.first():
            default_categories = [
                {"name": "Music", "slug": "music", "description": "Music videos and concerts"},
                {"name": "Gaming", "slug": "gaming", "description": "Gaming videos and let's plays"},
                {"name": "Comedy", "slug": "comedy", "description": "Funny videos and stand-up comedy"},
                {"name": "Education", "slug": "education", "description": "Educational and how-to videos"},
                {"name": "Entertainment", "slug": "entertainment", "description": "General entertainment videos"}
            ]
            
            for cat_data in default_categories:
                category = Category(**cat_data)
                db.session.add(category)
            
            db.session.commit()
            logger.info("Created default categories")
        
        # Create default settings if none exist
        if not Setting.query.first():
            default_settings = [
                {"key": "site_name", "value": "VibeStream", "description": "Site name"},
                {"key": "site_description", "value": "Video Streaming Platform", "description": "Site description"},
                {"key": "videos_per_page", "value": "12", "description": "Videos per page"},
                {"key": "allow_registration", "value": "1", "description": "Allow user registration"},
                {"key": "enable_premium", "value": "0", "description": "Enable premium features"},
                {"key": "enable_ads", "value": "0", "description": "Enable advertisements"}
            ]
            
            for setting_data in default_settings:
                setting = Setting(**setting_data)
                db.session.add(setting)
            
            db.session.commit()
            logger.info("Created default settings")

# Register TubeCorporate API routes
from api_routes_tubecorporate import register_routes
register_routes(app)

# Initialize database
init_db()

# Application entry point for Gunicorn
application = app

# Run directly
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)