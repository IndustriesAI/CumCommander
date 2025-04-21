"""
VibeStream - Database Models
FastAPI version
"""
from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey, DateTime, Float
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime
import json
import logging

from database import Base, SessionLocal, engine

# Initialize models
def init_db():
    """Create all tables if they don't exist"""
    Base.metadata.create_all(bind=engine)

# Function to get database session
def db():
    """Get database session"""
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()

# User model
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<User {self.username}>"

# Category model
class Category(Base):
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False)
    slug = Column(String(64), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    videos = relationship("Video", back_populates="category")
    
    def __repr__(self):
        return f"<Category {self.name}>"

# Video model
class Video(Base):
    __tablename__ = "videos"
    
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String(50), unique=True, nullable=False)
    source_platform = Column(String(20), nullable=False)
    title = Column(String(256), nullable=False)
    duration = Column(Integer, nullable=False)
    source_url = Column(String(512), nullable=True)
    thumbnail_url = Column(String(512), nullable=False)
    streamtape_url = Column(String(512), nullable=True)
    streamtape_id = Column(String(50), nullable=True)
    embed_code = Column(Text, nullable=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    _tags = Column("tags", Text, nullable=True)  # Stored as JSON string
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)
    is_trending = Column(Boolean, default=False)
    seo_title = Column(String(256), nullable=True)
    seo_description = Column(Text, nullable=True)
    
    # Relationships
    category = relationship("Category", back_populates="videos")
    monetization = relationship("VideoMonetization", back_populates="video", uselist=False)
    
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
class ProcessingQueue(Base):
    __tablename__ = "processing_queue"
    
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String(50), unique=True, nullable=False)
    source_platform = Column(String(20), nullable=False)
    source_url = Column(String(512), nullable=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    error = Column(Text, nullable=True)
    
    # Relationships
    category = relationship("Category")
    
    def __repr__(self):
        return f"<ProcessingQueue {self.id} - {self.source_id}>"

# Setting model
class Setting(Base):
    __tablename__ = "settings"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(64), unique=True, nullable=False)
    value = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<Setting {self.key}>"

# Monetization models
class MonetizationLink(Base):
    __tablename__ = "monetization_links"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False)
    base_url = Column(String(512), nullable=False)
    affiliate_id = Column(String(128), nullable=True)
    utm_source = Column(String(64), nullable=True)
    utm_medium = Column(String(64), nullable=True)
    utm_campaign = Column(String(64), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=True)
    
    # Relationships
    geo_targeting = relationship("GeoTargeting", back_populates="link")
    primary_videos = relationship("VideoMonetization", foreign_keys="VideoMonetization.primary_link_id", back_populates="primary_link")
    secondary_videos = relationship("VideoMonetization", foreign_keys="VideoMonetization.secondary_link_id", back_populates="secondary_link")
    
    def __repr__(self):
        return f"<MonetizationLink {self.name}>"

class GeoTargeting(Base):
    __tablename__ = "geo_targeting"
    
    id = Column(Integer, primary_key=True, index=True)
    country_code = Column(String(2), unique=True, nullable=False)
    link_id = Column(Integer, ForeignKey("monetization_links.id"), nullable=False)
    priority = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    link = relationship("MonetizationLink", back_populates="geo_targeting")
    
    def __repr__(self):
        return f"<GeoTargeting {self.country_code}>"

class VideoMonetization(Base):
    __tablename__ = "video_monetization"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), unique=True, nullable=False)
    monetization_type = Column(String(20), default="default")  # default, ads, links, both, none
    ad_frequency = Column(Integer, nullable=True)  # seconds between ads
    primary_link_id = Column(Integer, ForeignKey("monetization_links.id"), nullable=True)
    secondary_link_id = Column(Integer, ForeignKey("monetization_links.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    video = relationship("Video", back_populates="monetization")
    primary_link = relationship("MonetizationLink", foreign_keys=[primary_link_id], back_populates="primary_videos")
    secondary_link = relationship("MonetizationLink", foreign_keys=[secondary_link_id], back_populates="secondary_videos")
    
    def __repr__(self):
        return f"<VideoMonetization {self.video_id} - {self.monetization_type}>"