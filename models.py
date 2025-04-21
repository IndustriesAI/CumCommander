"""
VibeStream - Database Models
"""
from app import db
from datetime import datetime
from flask_login import UserMixin
import json
import logging
from sqlalchemy.dialects.postgresql import JSON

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
    
    # Analytics relationships
    view_events = db.relationship("ViewEvent", back_populates="user", lazy="dynamic")
    engagement_events = db.relationship("EngagementEvent", back_populates="user", lazy="dynamic")
    analytics = db.relationship("UserAnalytics", back_populates="user", uselist=False)
    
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
    
    # Analytics relationships
    view_events = db.relationship("ViewEvent", back_populates="video", lazy="dynamic")
    engagement_events = db.relationship("EngagementEvent", back_populates="video", lazy="dynamic")
    analytics = db.relationship("ContentAnalytics", back_populates="video", uselist=False)
    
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
    title = db.Column(db.String(256), nullable=True)
    duration = db.Column(db.Integer, nullable=True)
    thumbnail_url = db.Column(db.String(512), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    processed_at = db.Column(db.DateTime, nullable=True)
    priority = db.Column(db.Integer, default=1)
    retries = db.Column(db.Integer, default=0)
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
    
    # Commission settings
    commission_type = db.Column(db.String(20), default="percentage")  # percentage, fixed
    commission_rate = db.Column(db.Numeric(10, 2), default=0)
    commission_fixed = db.Column(db.Numeric(10, 2), default=0)
    currency = db.Column(db.String(3), default="USD")
    
    # Tracking settings
    tracking_domain = db.Column(db.String(255), nullable=True)
    tracking_parameter = db.Column(db.String(50), default="aff_id")
    network_name = db.Column(db.String(100), nullable=True)
    api_key = db.Column(db.String(255), nullable=True)
    
    # Performance metrics
    click_count = db.Column(db.Integer, default=0)
    conversion_count = db.Column(db.Integer, default=0)
    total_earnings = db.Column(db.Numeric(10, 2), default=0)
    
    # Relationships
    geo_targeting = db.relationship("GeoTargeting", back_populates="link")
    primary_videos = db.relationship("VideoMonetization", foreign_keys="VideoMonetization.primary_link_id", back_populates="primary_link")
    secondary_videos = db.relationship("VideoMonetization", foreign_keys="VideoMonetization.secondary_link_id", back_populates="secondary_link")
    clicks = db.relationship("MonetizationClick", back_populates="link", lazy="dynamic")
    
    def __repr__(self):
        return f"<MonetizationLink {self.name}>"
        
    def generate_tracking_url(self, click_id, extra_params=None):
        """Generate a tracking URL with click_id"""
        from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse
        
        # Parse the base URL
        parsed_url = urlparse(self.base_url)
        query_params = dict(parse_qsl(parsed_url.query))
        
        # Add tracking parameters
        query_params[self.tracking_parameter] = self.affiliate_id or ""
        query_params["click_id"] = click_id
        
        # Add UTM parameters if available
        if self.utm_source:
            query_params["utm_source"] = self.utm_source
        if self.utm_medium:
            query_params["utm_medium"] = self.utm_medium
        if self.utm_campaign:
            query_params["utm_campaign"] = self.utm_campaign
            
        # Add any extra parameters
        if extra_params and isinstance(extra_params, dict):
            query_params.update(extra_params)
            
        # Rebuild the URL
        url_parts = list(parsed_url)
        url_parts[4] = urlencode(query_params)
        
        return urlunparse(url_parts)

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
    
    # Display settings
    display_mode = db.Column(db.String(20), default="standard")  # standard, popup, overlay, sidebar
    display_timing = db.Column(db.String(20), default="immediate")  # immediate, delayed, end, interval
    display_delay = db.Column(db.Integer, default=0)  # seconds to delay showing
    
    # Targeting settings
    country_targeting = db.Column(db.Boolean, default=False)
    included_countries = db.Column(db.String(512), nullable=True)  # Comma-separated country codes
    excluded_countries = db.Column(db.String(512), nullable=True)  # Comma-separated country codes
    
    # Performance metrics
    impression_count = db.Column(db.Integer, default=0)
    click_count = db.Column(db.Integer, default=0)
    conversion_count = db.Column(db.Integer, default=0)
    total_earnings = db.Column(db.Numeric(10, 2), default=0)
    
    # Relationships
    video = db.relationship("Video", back_populates="monetization")
    primary_link = db.relationship("MonetizationLink", foreign_keys=[primary_link_id], back_populates="primary_videos")
    secondary_link = db.relationship("MonetizationLink", foreign_keys=[secondary_link_id], back_populates="secondary_videos")
    
    def __repr__(self):
        return f"<VideoMonetization {self.video_id} - {self.monetization_type}>"
        
    @property
    def included_country_list(self):
        """Return included countries as a list"""
        if not self.included_countries:
            return []
        return [c.strip() for c in self.included_countries.split(',') if c.strip()]
    
    @property
    def excluded_country_list(self):
        """Return excluded countries as a list"""
        if not self.excluded_countries:
            return []
        return [c.strip() for c in self.excluded_countries.split(',') if c.strip()]
    
    def should_display_for_country(self, country_code):
        """Check if monetization should be shown for the given country"""
        if not self.country_targeting:
            return True
            
        if not country_code:
            return True
            
        if self.excluded_country_list and country_code in self.excluded_country_list:
            return False
            
        if self.included_country_list and country_code not in self.included_country_list:
            return False
            
        return True


# Analytics models
class ViewEvent(db.Model):
    """Video view event tracking"""
    __tablename__ = "crux_view_events"
    
    id = db.Column(db.Integer, primary_key=True, index=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    session_id = db.Column(db.String(64), nullable=False)
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(255), nullable=True)
    referer = db.Column(db.String(255), nullable=True)
    country_code = db.Column(db.String(2), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Duration watched in seconds
    watch_duration = db.Column(db.Integer, default=0)
    
    # Percentage of video watched (0-100)
    watch_percentage = db.Column(db.Float, default=0.0)
    
    # If the view was completed (watched > 80%)
    completed = db.Column(db.Boolean, default=False)
    
    # Relationships
    video = db.relationship("Video", back_populates="view_events")
    user = db.relationship("User", back_populates="view_events")
    
    def __repr__(self):
        return f"<ViewEvent {self.id} - Video {self.video_id}>"


class EngagementEvent(db.Model):
    """User engagement event tracking (likes, shares, etc.)"""
    __tablename__ = "crux_engagement_events"
    
    id = db.Column(db.Integer, primary_key=True, index=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    session_id = db.Column(db.String(64), nullable=False)
    
    # Event type: like, share, comment, etc.
    event_type = db.Column(db.String(32), nullable=False)
    
    # Additional event data as JSON
    event_data = db.Column(JSON, nullable=True)
    
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(255), nullable=True)
    country_code = db.Column(db.String(2), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    video = db.relationship("Video", back_populates="engagement_events")
    user = db.relationship("User", back_populates="engagement_events")
    
    def __repr__(self):
        return f"<EngagementEvent {self.id} - {self.event_type}>"


class ContentAnalytics(db.Model):
    """Content performance analytics"""
    __tablename__ = "crux_content_analytics"
    
    id = db.Column(db.Integer, primary_key=True, index=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id"), nullable=False, unique=True)
    
    # Performance metrics
    views = db.Column(db.Integer, default=0)
    unique_viewers = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    shares = db.Column(db.Integer, default=0)
    comments = db.Column(db.Integer, default=0)
    
    # Engagement metrics
    average_watch_duration = db.Column(db.Float, default=0.0)
    average_watch_percentage = db.Column(db.Float, default=0.0)
    completion_rate = db.Column(db.Float, default=0.0)
    
    # Audience metrics
    top_countries = db.Column(JSON, nullable=True)  # Top 5 countries by views
    
    # Content scores
    engagement_score = db.Column(db.Float, default=0.0)
    quality_score = db.Column(db.Float, default=0.0)
    monetization_score = db.Column(db.Float, default=0.0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    video = db.relationship("Video", back_populates="analytics")
    
    def __repr__(self):
        return f"<ContentAnalytics - Video {self.video_id}>"


class UserAnalytics(db.Model):
    """User behavior analytics"""
    __tablename__ = "crux_user_analytics"
    
    id = db.Column(db.Integer, primary_key=True, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    
    # Activity metrics
    videos_watched = db.Column(db.Integer, default=0)
    total_watch_time = db.Column(db.Integer, default=0)  # in seconds
    likes_given = db.Column(db.Integer, default=0)
    comments_made = db.Column(db.Integer, default=0)
    shares_made = db.Column(db.Integer, default=0)
    
    # Preference data
    favorite_categories = db.Column(JSON, nullable=True)  # Top 3 categories
    peak_activity_hours = db.Column(JSON, nullable=True)  # Hour -> view count mapping
    
    # Engagement scores
    activity_score = db.Column(db.Float, default=0.0)
    loyalty_score = db.Column(db.Float, default=0.0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = db.relationship("User", back_populates="analytics")
    
    def __repr__(self):
        return f"<UserAnalytics - User {self.user_id}>"