"""
Simple Flask application for development and testing.
This version strips out complex dependencies for easier debugging.
"""
import os
import logging
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")
logger.info("VibeStream application started")

# Create Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "vibestream_secret_key")

# Set up API routes
try:
    from api_routes import api
    app.register_blueprint(api)
    logger.info("API routes registered")
except ImportError as e:
    logger.warning(f"Could not import API routes: {e}")

# Configure upload folder
app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'uploads')

# Sample data
videos = [
    {
        "id": 1,
        "title": "Introduction to VibeStream",
        "description": "Learn how to use the VibeStream platform for video content management and discovery.",
        "url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Introduction+to+VibeStream", 
        "views": 1250,
        "likes": 85,
        "is_featured": True
    },
    {
        "id": 2,
        "title": "Content Monetization Strategies",
        "description": "Discover the best ways to monetize your video content using VibeStream's tools.",
        "url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Content+Monetization", 
        "views": 980,
        "likes": 67,
        "is_featured": True
    },
    {
        "id": 3,
        "title": "Social Media Integration Guide",
        "description": "How to effectively share your videos across multiple social platforms.",
        "url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Social+Media+Integration", 
        "views": 540,
        "likes": 23,
        "is_featured": False
    },
    {
        "id": 4,
        "title": "Advanced Analytics Dashboard",
        "description": "Understanding your audience through comprehensive analytics.",
        "url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Advanced+Analytics", 
        "views": 875,
        "likes": 42,
        "is_featured": False
    },
    {
        "id": 5,
        "title": "Email Marketing Campaigns",
        "description": "Building effective email drip campaigns for your video content.",
        "url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Email+Marketing", 
        "views": 1100,
        "likes": 75,
        "is_featured": True
    },
    {
        "id": 6,
        "title": "User Engagement Techniques",
        "description": "Strategies to increase viewer engagement and retention.",
        "url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "thumbnail_url": "https://via.placeholder.com/640x360.png?text=User+Engagement", 
        "views": 790,
        "likes": 38,
        "is_featured": False
    }
]

# Routes
@app.route('/')
def index():
    featured_videos = [v for v in videos if v["is_featured"]]
    latest_videos = videos[:6]  # Just get first 6 for demo
    return render_template('index.html', 
                          featured_videos=featured_videos, 
                          latest_videos=latest_videos, 
                          title="VibeStream - Video Content Platform")

@app.route('/videos')
def videos_page():
    all_videos = videos
    return render_template('videos.html', 
                          videos=all_videos, 
                          title="All Videos - VibeStream")

@app.route('/videos/<int:video_id>')
def video_detail(video_id):
    video = next((v for v in videos if v["id"] == video_id), None)
    if not video:
        flash("Video not found", "error")
        return redirect(url_for('index'))
    
    # Increment view count (just for demo)
    video["views"] += 1
    return render_template('video_detail.html', 
                          video=video, 
                          title=f"{video['title']} - VibeStream")

@app.route('/api/videos')
def api_videos():
    return jsonify(videos)

@app.route('/api/videos/<int:video_id>/like', methods=['POST'])
def like_video(video_id):
    video = next((v for v in videos if v["id"] == video_id), None)
    if not video:
        return jsonify({"error": "Video not found"}), 404
    
    video["likes"] += 1
    return jsonify({
        'id': video["id"],
        'likes': video["likes"]
    })

@app.route('/health')
def health_check():
    return jsonify({"status": "ok"})

# Start the app
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)