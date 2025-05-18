"""
VibeStream - Minimal Video App
A simplified version of VibeStream using SQLite for data storage
"""
import os
import logging
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set up database
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "vibestream_development_key")

# Use SQLite database
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///minimal.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Initialize database
db.init_app(app)

# Models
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
    is_premium = db.Column(db.Boolean, default=False)
    category_id = db.Column(db.Integer, db.ForeignKey("simple_categories.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Category(db.Model):
    __tablename__ = "simple_categories"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), nullable=False, unique=True)
    videos = db.relationship("Video", backref="category", lazy=True)

# Routes
@app.route("/")
def index():
    """Home page showing featured videos"""
    videos = Video.query.filter_by(is_featured=True).limit(6).all()
    return render_template("index.html", videos=videos, title="Featured Videos")

@app.route("/videos")
def videos():
    """Show all videos"""
    page = request.args.get("page", 1, type=int)
    per_page = 12
    videos = Video.query.order_by(Video.created_at.desc()).paginate(page=page, per_page=per_page)
    return render_template("videos.html", videos=videos, title="All Videos")

@app.route("/videos/<int:video_id>")
def video_detail(video_id):
    """Show video details and increment view count"""
    video = Video.query.get_or_404(video_id)
    # Increment view count
    video.views += 1
    db.session.commit()
    
    # Get related videos
    related_videos = Video.query.filter(
        Video.category_id == video.category_id,
        Video.id != video.id
    ).limit(4).all()
    
    return render_template("video_detail.html", video=video, related_videos=related_videos)

@app.route("/categories/<string:slug>")
def category_videos(slug):
    """Show videos in a specific category"""
    category = Category.query.filter_by(slug=slug).first_or_404()
    page = request.args.get("page", 1, type=int)
    per_page = 12
    videos = Video.query.filter_by(category_id=category.id).paginate(page=page, per_page=per_page)
    return render_template("category_videos.html", category=category, videos=videos)

@app.route("/api/videos")
def api_videos():
    """Return JSON list of videos for API consumption"""
    videos = Video.query.limit(10).all()
    result = []
    for video in videos:
        result.append({
            "id": video.id,
            "title": video.title,
            "url": video.url,
            "thumbnail_url": video.thumbnail_url,
            "views": video.views,
            "likes": video.likes
        })
    return jsonify({"videos": result})

@app.route("/api/videos/<int:video_id>/like", methods=["POST"])
def like_video(video_id):
    """Increment like count for a video"""
    video = Video.query.get_or_404(video_id)
    video.likes += 1
    db.session.commit()
    return jsonify({"success": True, "likes": video.likes})

@app.route("/health")
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "ok", "version": "1.0.0"})

# Add sample data
def add_sample_videos():
    """Add sample videos to the database"""
    logger.info("Adding sample videos...")
    
    # Add categories if they don't exist
    categories = [
        Category(
            name="Music",
            slug="music"
        ),
        Category(
            name="Gaming",
            slug="gaming"
        ),
        Category(
            name="Comedy",
            slug="comedy"
        ),
        Category(
            name="Education",
            slug="education"
        ),
        Category(
            name="Entertainment",
            slug="entertainment"
        )
    ]
    
    # Add each category if it doesn't exist
    for category in categories:
        if not Category.query.filter_by(slug=category.slug).first():
            db.session.add(category)
    
    db.session.commit()
    
    # Get categories from database
    music = Category.query.filter_by(slug="music").first()
    gaming = Category.query.filter_by(slug="gaming").first()
    comedy = Category.query.filter_by(slug="comedy").first()
    
    # Add sample videos if none exist
    if not Video.query.first():
        sample_videos = [
            Video(
                title="Summer Vibes Music Mix 2025",
                description="Enjoy the best summer hits of 2025 in this amazing mix!",
                url="https://www.youtube.com/embed/dQw4w9WgXcQ",
                thumbnail_url="https://picsum.photos/id/1/640/360",
                views=1250,
                likes=342,
                is_featured=True,
                category=music
            ),
            Video(
                title="Epic Gaming Moments - Episode 47",
                description="Watch the most incredible gaming moments from this week's competitions.",
                url="https://www.youtube.com/embed/dQw4w9WgXcQ",
                thumbnail_url="https://picsum.photos/id/2/640/360",
                views=8721,
                likes=1205,
                is_featured=True,
                category=gaming
            ),
            Video(
                title="Stand-up Comedy Special - Laugh Out Loud",
                description="The funniest stand-up comedy moments from our latest show.",
                url="https://www.youtube.com/embed/dQw4w9WgXcQ",
                thumbnail_url="https://picsum.photos/id/3/640/360",
                views=4532,
                likes=876,
                is_featured=True,
                category=comedy
            )
        ]
        
        for video in sample_videos:
            db.session.add(video)
            
        db.session.commit()
        logger.info("Added sample videos")

# Create tables and add sample data with app context
with app.app_context():
    db.create_all()
    add_sample_videos()

# Run the application
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)