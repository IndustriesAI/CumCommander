"""
Crux - Analytics Models
Models for analytics data collection and reporting
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from crux.database import Base


class ViewEvent(Base):
    """Video view event tracking"""
    __tablename__ = "crux_view_events"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String(64), nullable=False)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(255), nullable=True)
    referer = Column(String(255), nullable=True)
    country_code = Column(String(2), nullable=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    
    # Duration watched in seconds
    watch_duration = Column(Integer, default=0)
    
    # Percentage of video watched (0-100)
    watch_percentage = Column(Float, default=0.0)
    
    # If the view was completed (watched > 80%)
    completed = Column(Boolean, default=False)
    
    # Relationships
    video = relationship("Video", back_populates="view_events")
    user = relationship("User", back_populates="view_events")


class EngagementEvent(Base):
    """User engagement event tracking (likes, shares, etc.)"""
    __tablename__ = "crux_engagement_events"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String(64), nullable=False)
    
    # Event type: like, share, comment, etc.
    event_type = Column(String(32), nullable=False)
    
    # Additional event data as JSON
    event_data = Column(JSON, nullable=True)
    
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(255), nullable=True)
    country_code = Column(String(2), nullable=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    
    # Relationships
    video = relationship("Video", back_populates="engagement_events")
    user = relationship("User", back_populates="engagement_events")


class ContentAnalytics(Base):
    """Content performance analytics"""
    __tablename__ = "crux_content_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False, unique=True)
    
    # Performance metrics
    views = Column(Integer, default=0)
    unique_viewers = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    
    # Engagement metrics
    average_watch_duration = Column(Float, default=0.0)
    average_watch_percentage = Column(Float, default=0.0)
    completion_rate = Column(Float, default=0.0)
    
    # Audience metrics
    top_countries = Column(JSON, nullable=True)  # Top 5 countries by views
    
    # Content scores
    engagement_score = Column(Float, default=0.0)
    quality_score = Column(Float, default=0.0)
    monetization_score = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    video = relationship("Video", back_populates="analytics")


class UserAnalytics(Base):
    """User behavior analytics"""
    __tablename__ = "crux_user_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    
    # Activity metrics
    videos_watched = Column(Integer, default=0)
    total_watch_time = Column(Integer, default=0)  # in seconds
    likes_given = Column(Integer, default=0)
    comments_made = Column(Integer, default=0)
    shares_made = Column(Integer, default=0)
    
    # Preference data
    favorite_categories = Column(JSON, nullable=True)  # Top 3 categories
    peak_activity_hours = Column(JSON, nullable=True)  # Hour -> view count mapping
    
    # Engagement scores
    activity_score = Column(Float, default=0.0)
    loyalty_score = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="analytics")