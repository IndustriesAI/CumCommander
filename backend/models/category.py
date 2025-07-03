
"""
Category model for organizing videos
"""
from datetime import datetime

from backend.app import db


class Category(db.Model):
    """Category model for organizing videos"""
    __tablename__ = 'category'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    slug = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Category {self.name}>'
    
    @classmethod
    def get_active_categories(cls):
        """Get all active categories"""
        return cls.query.filter_by(is_active=True).order_by(cls.name).all()
    
    def get_video_count(self):
        """Get count of active videos in this category"""
        from .video import Video
        return Video.query.filter_by(category_id=self.id, is_active=True).count()
    
    def create_slug(self):
        """Create URL-friendly slug from name"""
        import re
        slug = re.sub(r'[^\w\s-]', '', self.name.lower())
        slug = re.sub(r'[-\s]+', '-', slug)
        self.slug = slug.strip('-')
