
"""
Video model for storing video metadata
"""
import json
from datetime import datetime

from backend.app import db


class Video(db.Model):
    """Video model for storing video metadata"""
    __tablename__ = 'video'
    
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.String(64), nullable=False)
    source_platform = db.Column(db.String(32), nullable=False)
    title = db.Column(db.String(256), nullable=False)
    duration = db.Column(db.Integer)
    source_url = db.Column(db.String(512))
    thumbnail_url = db.Column(db.String(512))
    streamtape_url = db.Column(db.String(512))
    streamtape_id = db.Column(db.String(64))
    embed_code = db.Column(db.Text)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    tags = db.Column(db.Text)  # JSON string of tags
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    is_trending = db.Column(db.Boolean, default=False)
    seo_title = db.Column(db.String(256))  # SEO optimized title
    seo_description = db.Column(db.Text)   # SEO optimized description
    
    # Relationships
    category = db.relationship('Category', backref='videos')
    monetizations = db.relationship('VideoMonetization', backref='video', lazy='dynamic')
    
    def __repr__(self):
        return f'<Video {self.id}: {self.title}>'
    
    def get_tags(self):
        """Get tags as a list"""
        if not self.tags:
            return []
        try:
            return json.loads(self.tags)
        except json.JSONDecodeError:
            return []
    
    def set_tags(self, tags_list):
        """Set tags from a list"""
        if tags_list:
            self.tags = json.dumps(tags_list)
        else:
            self.tags = None
    
    def get_landing_page_url(self):
        """Get the monetized landing page URL"""
        from flask import url_for
        return url_for('views.watch', video_id=self.id, slug=self.get_slug(), _external=True)
    
    def get_slug(self):
        """Get a URL-friendly slug for the video"""
        import re
        # Simple slugify function
        slug = re.sub(r'[^\w\s-]', '', self.title.lower())
        slug = re.sub(r'[-\s]+', '-', slug)
        return slug.strip('-')
    
    def generate_seo_content(self):
        """Generate SEO-optimized titles and descriptions"""
        category_name = self.category.name if self.category else ""
        tags = self.get_tags()
        tags_text = ", ".join(tags[:5]) if tags else ""
        
        # Generate SEO title
        if not self.seo_title:
            if category_name:
                self.seo_title = f"{self.title} - {category_name} Video"
            else:
                self.seo_title = f"{self.title} - Adult Video"
        
        # Generate SEO description
        if not self.seo_description:
            if tags_text:
                self.seo_description = f"Watch {self.title} featuring {tags_text}. High quality adult video in {category_name} category."
            else:
                self.seo_description = f"Watch {self.title}. High quality adult video in {category_name} category."
    
    def increment_views(self):
        """Increment view count"""
        self.views = (self.views or 0) + 1
        db.session.commit()


class VideoMonetization(db.Model):
    """Model for video-specific monetization settings"""
    __tablename__ = 'video_monetization'
    
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey('video.id'), nullable=False)
    monetization_type = db.Column(db.String(32), default='default') # default, ads, links, both, none
    ad_frequency = db.Column(db.Integer, default=30)  # Seconds between ads
    primary_link_id = db.Column(db.Integer, db.ForeignKey('monetization_links.id'))
    secondary_link_id = db.Column(db.Integer, db.ForeignKey('monetization_links.id'))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    primary_link = db.relationship('MonetizationLink', foreign_keys=[primary_link_id])
    secondary_link = db.relationship('MonetizationLink', foreign_keys=[secondary_link_id])
    
    def __repr__(self):
        return f'<VideoMonetization {self.id} for Video {self.video_id}>'
