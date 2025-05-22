"""
VibeStream - Database Models
This module defines SQLAlchemy models for the application
"""
import datetime
from dataclasses import dataclass
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

# Initialize SQLAlchemy
db = SQLAlchemy()

# Association table for video-tag relationship
video_tags = db.Table('video_tags',
    db.Column('video_id', db.Integer, db.ForeignKey('video.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tag.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    """User model for authentication and user management"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    def set_password(self, password):
        """Hash the password for secure storage"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify a password against the stored hash"""
        return check_password_hash(self.password_hash, password)


class Video(db.Model):
    """Video model for storing video information"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    slug = db.Column(db.String(250), unique=True)
    duration = db.Column(db.Integer)  # Duration in seconds
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    thumbnail_url = db.Column(db.String(500))
    video_url = db.Column(db.String(500))
    embed_code = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    is_premium = db.Column(db.Boolean, default=False)
    is_trending = db.Column(db.Boolean, default=False)
    original_source = db.Column(db.String(100))  # Where the video was imported from
    original_id = db.Column(db.String(100))      # Original ID from the source
    source_url = db.Column(db.String(500))       # URL to the original source
    
    # Hosting provider specific fields
    streamtape_id = db.Column(db.String(100))    # StreamTape file ID
    streamtape_url = db.Column(db.String(500))   # StreamTape file URL
    
    doodstream_id = db.Column(db.String(100))    # DoodStream file ID
    doodstream_url = db.Column(db.String(500))   # DoodStream file URL
    
    mirrored_id = db.Column(db.String(100))      # Mirrored.to file ID
    mirrored_url = db.Column(db.String(500))     # Mirrored.to file URL
    mirrored_embed = db.Column(db.Text)          # Mirrored.to embed code
    
    # SEO fields
    seo_title = db.Column(db.String(200))
    seo_description = db.Column(db.Text)
    tags_json = db.Column(db.Text)  # JSON string of tags
    
    # Processing status flags
    is_processing = db.Column(db.Boolean, default=False)
    is_uploaded = db.Column(db.Boolean, default=False)
    is_seo_optimized = db.Column(db.Boolean, default=False)
    is_monetized = db.Column(db.Boolean, default=False)
    
    # Processing metadata
    processed_at = db.Column(db.DateTime)
    monetized_at = db.Column(db.DateTime)
    upload_results = db.Column(db.Text)  # JSON string of upload results
    monetized_links = db.Column(db.Text)  # JSON string of monetized links
    
    # Related database objects
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    tags = db.relationship('Tag', secondary=video_tags, lazy='subquery',
                          backref=db.backref('videos', lazy=True))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, 
                           onupdate=datetime.datetime.utcnow)
    
    def __repr__(self):
        return f'<Video {self.title}>'
    
    def increment_views(self):
        """Increment the view count for this video"""
        self.views += 1
        db.session.commit()
        return self.views


class Category(db.Model):
    """Category model for organizing videos"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    videos = db.relationship('Video', backref='category', lazy=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    def __repr__(self):
        return f'<Category {self.name}>'


class Tag(db.Model):
    """Tag model for categorizing videos"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    slug = db.Column(db.String(70), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    def __repr__(self):
        return f'<Tag {self.name}>'


class ProcessingQueue(db.Model):
    """Queue for processing video imports"""
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(50), nullable=False)  # eporner, streamtape, etc.
    video_id = db.Column(db.String(100))  # ID of the video in the source system
    video_url = db.Column(db.String(500))  # URL to the video
    status = db.Column(db.String(50), default='pending')  # pending, processing, completed, failed
    error = db.Column(db.Text)  # Error message if status is 'failed'
    result_video_id = db.Column(db.Integer, db.ForeignKey('video.id'))
    result_video = db.relationship('Video', foreign_keys=[result_video_id])
    video_metadata = db.Column(db.Text)  # JSON string with video metadata
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, 
                           onupdate=datetime.datetime.utcnow)
    
    def __repr__(self):
        return f'<ProcessingQueue {self.id}: {self.status}>'


class Setting(db.Model):
    """Application settings"""
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, 
                           onupdate=datetime.datetime.utcnow)
    
    def __repr__(self):
        return f'<Setting {self.key}>'


# Function to create default categories
def create_default_categories():
    """Initialize the database with default categories"""
    default_categories = [
        {'name': 'Featured', 'slug': 'featured', 'description': 'Featured videos'},
        {'name': 'Popular', 'slug': 'popular', 'description': 'Popular videos'},
        {'name': 'Newest', 'slug': 'newest', 'description': 'Recently added videos'},
        {'name': 'Amateur', 'slug': 'amateur', 'description': 'Amateur videos'},
        {'name': 'Anal', 'slug': 'anal', 'description': 'Anal videos'},
        {'name': 'Asian', 'slug': 'asian', 'description': 'Asian videos'},
        {'name': 'Big Tits', 'slug': 'big-tits', 'description': 'Big Tits videos'},
        {'name': 'Blonde', 'slug': 'blonde', 'description': 'Blonde videos'},
        {'name': 'Blowjob', 'slug': 'blowjob', 'description': 'Blowjob videos'},
        {'name': 'Brunette', 'slug': 'brunette', 'description': 'Brunette videos'},
        {'name': 'Compilation', 'slug': 'compilation', 'description': 'Compilation videos'},
        {'name': 'Creampie', 'slug': 'creampie', 'description': 'Creampie videos'},
        {'name': 'Cumshot', 'slug': 'cumshot', 'description': 'Cumshot videos'},
        {'name': 'Lesbian', 'slug': 'lesbian', 'description': 'Lesbian videos'},
        {'name': 'Masturbation', 'slug': 'masturbation', 'description': 'Masturbation videos'},
        {'name': 'MILF', 'slug': 'milf', 'description': 'MILF videos'},
        {'name': 'POV', 'slug': 'pov', 'description': 'POV videos'},
        {'name': 'Pornstar', 'slug': 'pornstar', 'description': 'Pornstar videos'},
        {'name': 'Teen', 'slug': 'teen', 'description': 'Teen videos'},
        {'name': 'Threesome', 'slug': 'threesome', 'description': 'Threesome videos'},
    ]
    
    for cat_data in default_categories:
        # Check if category already exists
        existing = Category.query.filter_by(slug=cat_data['slug']).first()
        if not existing:
            # Create new category
            category = Category(
                name=cat_data['name'],
                slug=cat_data['slug'],
                description=cat_data['description'],
                is_active=True
            )
            db.session.add(category)
    
    db.session.commit()
    return True


# Function to create default admin user
def create_admin_user(username='admin', password='admin123', email='admin@example.com'):
    """Create the default admin user if it doesn't exist"""
    # Check if admin user exists
    admin = User.query.filter_by(username=username).first()
    if not admin:
        admin = User(
            username=username,
            email=email,
            is_admin=True
        )
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        return True
    return False