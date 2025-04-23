import os
import logging
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")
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
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
logger.info(f"Database configured to connect to: {app.config['SQLALCHEMY_DATABASE_URI']}")

# Initialize app with database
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

# For gunicorn
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)