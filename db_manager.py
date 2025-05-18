"""
VibeStream - Database Management Module
Handles database initialization, migrations, and maintenance
"""
import os
import logging
from datetime import datetime
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

# Setup logging
logger = logging.getLogger(__name__)

# Base declarative model class
class Base(DeclarativeBase):
    pass

# Initialize SQLAlchemy with the base model class
db = SQLAlchemy(model_class=Base)

# Models
class Video(db.Model):
    """Video model for storing video information"""
    __tablename__ = "videos"
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    url = db.Column(db.String(1024), nullable=False)
    thumbnail_url = db.Column(db.String(1024))
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    duration = db.Column(db.Integer, default=0)  # Duration in seconds
    is_featured = db.Column(db.Boolean, default=False)
    is_premium = db.Column(db.Boolean, default=False)
    source_id = db.Column(db.String(100))  # ID from original source
    source_type = db.Column(db.String(50))  # e.g., "eporner", "streamtape", etc.
    embed_url = db.Column(db.String(1024))  # URL for embedded player
    download_url = db.Column(db.String(1024))  # Direct download URL if available
    tags = db.Column(db.String(255))  # Comma-separated tags
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Category(db.Model):
    """Category model for organizing videos"""
    __tablename__ = "categories"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), nullable=False, unique=True)
    videos = db.relationship("Video", backref="category", lazy=True)

def init_db(app):
    """Initialize the database with the Flask app context"""
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Initialize default categories
        init_categories()
        
        logger.info("Database initialized successfully")

def init_categories():
    """Add default categories if they don't exist"""
    logger.info("Initializing categories...")
    
    # Default categories
    default_categories = [
        {"name": "Amateur", "slug": "amateur"},
        {"name": "Anal", "slug": "anal"},
        {"name": "Asian", "slug": "asian"},
        {"name": "BBW", "slug": "bbw"},
        {"name": "Big Ass", "slug": "big-ass"},
        {"name": "Big Tits", "slug": "big-tits"},
        {"name": "Blonde", "slug": "blonde"},
        {"name": "Blowjob", "slug": "blowjob"},
        {"name": "Brunette", "slug": "brunette"},
        {"name": "Compilation", "slug": "compilation"},
        {"name": "Cumshot", "slug": "cumshot"},
        {"name": "Ebony", "slug": "ebony"},
        {"name": "Fetish", "slug": "fetish"},
        {"name": "Hardcore", "slug": "hardcore"},
        {"name": "HD", "slug": "hd"},
        {"name": "Interracial", "slug": "interracial"},
        {"name": "Latina", "slug": "latina"},
        {"name": "Lesbian", "slug": "lesbian"},
        {"name": "MILF", "slug": "milf"},
        {"name": "Masturbation", "slug": "masturbation"},
        {"name": "Mature", "slug": "mature"},
        {"name": "POV", "slug": "pov"},
        {"name": "Pornstar", "slug": "pornstar"},
        {"name": "Reality", "slug": "reality"},
        {"name": "Redhead", "slug": "redhead"},
        {"name": "Solo", "slug": "solo"},
        {"name": "Squirt", "slug": "squirt"},
        {"name": "Teen", "slug": "teen"},
        {"name": "Threesome", "slug": "threesome"},
        {"name": "Toys", "slug": "toys"}
    ]
    
    # Add each category if it doesn't exist
    for cat_data in default_categories:
        if not Category.query.filter_by(slug=cat_data["slug"]).first():
            category = Category(name=cat_data["name"], slug=cat_data["slug"])
            db.session.add(category)
    
    db.session.commit()
    logger.info("Categories initialized")

def get_stats():
    """Get database statistics"""
    stats = {
        "video_count": Video.query.count(),
        "category_count": Category.query.count(),
        "featured_count": Video.query.filter_by(is_featured=True).count(),
        "premium_count": Video.query.filter_by(is_premium=True).count()
    }
    return stats

def clear_database():
    """Clear all data in the database (for testing only)"""
    db.session.query(Video).delete()
    db.session.query(Category).delete()
    db.session.commit()
    logger.warning("Database cleared")