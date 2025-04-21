"""
VibeStream - Database Models
"""
from app import db
from datetime import datetime
from flask_login import UserMixin
import json
import logging

# User model
class User(db.Model, UserMixin):
    __tablename__ = "users"
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f"<User {self.username}>"

# Category model
class Category(db.Model):
    __tablename__ = "categories"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    slug = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    videos = db.relationship("Video", back_populates="category")
    
    def __repr__(self):
        return f"<Category {self.name}>"

# Video model
class Video(db.Model):
    __tablename__ = "videos"
    
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.String(50), unique=True, nullable=False)
    source_platform = db.Column(db.String(20), nullable=False)
    title = db.Column(db.String(256), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    source_url = db.Column(db.String(512), nullable=True)
    thumbnail_url = db.Column(db.String(512), nullable=False)
    streamtape_url = db.Column(db.String(512), nullable=True)
    streamtape_id = db.Column(db.String(50), nullable=True)
    embed_code = db.Column(db.Text, nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    _tags = db.Column("tags", db.Text, nullable=True)  # Stored as JSON string
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    is_trending = db.Column(db.Boolean, default=False)
    seo_title = db.Column(db.String(256), nullable=True)
    seo_description = db.Column(db.Text, nullable=True)
    
    # Relationships
    category = db.relationship("Category", back_populates="videos")
    monetization = db.relationship("VideoMonetization", back_populates="video", uselist=False)
    
    @property
    def tags(self):
        """Get tags as list"""
        if self._tags:
            try:
                return json.loads(self._tags)
            except json.JSONDecodeError:
                logging.error(f"Error decoding tags for video {self.id}: {self._tags}")
                return []
        return []
    
    @tags.setter
    def tags(self, value):
        """Set tags from list"""
        if value is None:
            self._tags = None
        else:
            self._tags = json.dumps(value)
    
    def __repr__(self):
        return f"<Video {self.id} - {self.title}>"

# Processing Queue model
class ProcessingQueue(db.Model):
    __tablename__ = "processing_queue"
    
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.String(50), unique=True, nullable=False)
    source_platform = db.Column(db.String(20), nullable=False)
    source_url = db.Column(db.String(512), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default="pending")  # pending, processing, completed, failed
    error = db.Column(db.Text, nullable=True)
    
    # Relationships
    category = db.relationship("Category")
    
    def __repr__(self):
        return f"<ProcessingQueue {self.id} - {self.source_id}>"

# Setting model
class Setting(db.Model):
    __tablename__ = "settings"
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(64), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=True)
    
    def __repr__(self):
        return f"<Setting {self.key}>"

# Monetization models
class MonetizationLink(db.Model):
    __tablename__ = "monetization_links"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    base_url = db.Column(db.String(512), nullable=False)
    affiliate_id = db.Column(db.String(128), nullable=True)
    utm_source = db.Column(db.String(64), nullable=True)
    utm_medium = db.Column(db.String(64), nullable=True)
    utm_campaign = db.Column(db.String(64), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    geo_targeting = db.relationship("GeoTargeting", back_populates="link")
    primary_videos = db.relationship("VideoMonetization", foreign_keys="VideoMonetization.primary_link_id", back_populates="primary_link")
    secondary_videos = db.relationship("VideoMonetization", foreign_keys="VideoMonetization.secondary_link_id", back_populates="secondary_link")
    
    def __repr__(self):
        return f"<MonetizationLink {self.name}>"

class GeoTargeting(db.Model):
    __tablename__ = "geo_targeting"
    
    id = db.Column(db.Integer, primary_key=True)
    country_code = db.Column(db.String(2), unique=True, nullable=False)
    link_id = db.Column(db.Integer, db.ForeignKey("monetization_links.id"), nullable=False)
    priority = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    link = db.relationship("MonetizationLink", back_populates="geo_targeting")
    
    def __repr__(self):
        return f"<GeoTargeting {self.country_code}>"

class VideoMonetization(db.Model):
    __tablename__ = "video_monetization"
    
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id"), unique=True, nullable=False)
    monetization_type = db.Column(db.String(20), default="default")  # default, ads, links, both, none
    ad_frequency = db.Column(db.Integer, nullable=True)  # seconds between ads
    primary_link_id = db.Column(db.Integer, db.ForeignKey("monetization_links.id"), nullable=True)
    secondary_link_id = db.Column(db.Integer, db.ForeignKey("monetization_links.id"), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    video = db.relationship("Video", back_populates="monetization")
    primary_link = db.relationship("MonetizationLink", foreign_keys=[primary_link_id], back_populates="primary_videos")
    secondary_link = db.relationship("MonetizationLink", foreign_keys=[secondary_link_id], back_populates="secondary_videos")
    
    def __repr__(self):
        return f"<VideoMonetization {self.video_id} - {self.monetization_type}>"