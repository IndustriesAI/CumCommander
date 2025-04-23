import uuid
from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, DateTime, Text, ARRAY, Float, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from app.db.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True)
    username = Column(String(64), unique=True, index=True)
    password_hash = Column(String(256))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    videos = relationship("Video", back_populates="user")
    subscriptions = relationship("Subscription", back_populates="user")
    email_subscriptions = relationship("EmailSubscription", back_populates="user")
    
class Video(Base):
    __tablename__ = "videos"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    original_title = Column(String(255))
    description = Column(Text)
    original_description = Column(Text)
    source_url = Column(String(1024), nullable=False)
    source_platform = Column(String(64))
    
    # StreamTape integration
    streamtape_file_id = Column(String(256))
    streamtape_embed_url = Column(String(1024))
    streamtape_download_url = Column(String(1024))
    
    # Monetization
    monetized_url = Column(String(1024))
    monetization_status = Column(String(32), default="pending")  # pending, active, rejected
    
    # Video metadata
    duration = Column(Integer)  # in seconds
    thumbnail_url = Column(String(1024))
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    
    # Categories and tags
    categories = Column(ARRAY(String(64)), default=list)
    tags = Column(ARRAY(String(64)), default=list)
    
    # Status and visibility
    is_public = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)
    is_trending = Column(Boolean, default=False)
    processing_status = Column(String(32), default="pending")  # pending, processing, completed, failed
    error_message = Column(Text)
    
    # Relations
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    user = relationship("User", back_populates="videos")
    social_posts = relationship("SocialPost", back_populates="video")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
class SocialPost(Base):
    __tablename__ = "social_posts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    platform = Column(String(64), nullable=False)  # twitter, telegram, etc.
    post_id = Column(String(256))
    post_url = Column(String(1024))
    content = Column(Text)
    status = Column(String(32), default="pending")  # pending, posted, failed
    error_message = Column(Text)
    
    # Engagement metrics
    likes = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    
    # Relations
    video_id = Column(UUID(as_uuid=True), ForeignKey("videos.id"))
    video = relationship("Video", back_populates="social_posts")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
class Subscription(Base):
    __tablename__ = "subscriptions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    plan_name = Column(String(64), nullable=False)
    status = Column(String(32), default="active")  # active, cancelled, expired
    start_date = Column(DateTime(timezone=True), default=datetime.utcnow)
    end_date = Column(DateTime(timezone=True))
    
    # Relations
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    user = relationship("User", back_populates="subscriptions")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
class EmailSubscription(Base):
    __tablename__ = "email_subscriptions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    is_subscribed = Column(Boolean, default=True)
    subscription_source = Column(String(64))  # signup, newsletter, popup, etc.
    
    # Email preferences
    preferences = Column(JSONB, default=lambda: {
        "marketing": True,
        "newsletters": True,
        "product_updates": True,
        "trending_videos": True
    })
    
    # Relations
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    user = relationship("User", back_populates="email_subscriptions")
    campaign_events = relationship("EmailCampaignEvent", back_populates="email_subscription")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
class EmailCampaign(Base):
    __tablename__ = "email_campaigns"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    campaign_type = Column(String(64), nullable=False)  # drip, one-time, promotional
    
    # Campaign status
    is_active = Column(Boolean, default=True)
    start_date = Column(DateTime(timezone=True), default=datetime.utcnow)
    end_date = Column(DateTime(timezone=True))
    
    # Email templates and settings
    templates = Column(JSONB)  # JSON array of template IDs or content
    
    # Drip campaign specific settings
    trigger_event = Column(String(64))  # signup, subscription, etc.
    drip_schedule = Column(JSONB)  # JSON array of days/hours offsets
    
    # Analytics
    total_sent = Column(Integer, default=0)
    open_rate = Column(Float, default=0.0)
    click_rate = Column(Float, default=0.0)
    
    # Relations
    events = relationship("EmailCampaignEvent", back_populates="campaign")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
class EmailCampaignEvent(Base):
    __tablename__ = "email_campaign_events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email_address = Column(String(255), nullable=False)
    event_type = Column(String(64), nullable=False)  # sent, opened, clicked, bounced, unsubscribed
    
    # If clicked, store the URL
    clicked_url = Column(String(1024))
    
    # Additional data
    event_metadata = Column(JSONB)
    
    # Relations
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("email_campaigns.id"))
    campaign = relationship("EmailCampaign", back_populates="events")
    
    email_subscription_id = Column(UUID(as_uuid=True), ForeignKey("email_subscriptions.id"))
    email_subscription = relationship("EmailSubscription", back_populates="campaign_events")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())