"""
VibeStream - Monetization Tracking Models
This module defines the database models for tracking monetization-related data.
"""
import os
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, 
    ForeignKey, Text, JSON, Enum, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

# Import the database instance from app
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from app import db
except ImportError:
    # Mock db for development/testing without app context
    # This is a placeholder that will be replaced by the real db in production
    class MockDB:
        class Model:
            pass
    db = MockDB()
    print("Warning: Using mock database for development. Please ensure app.db is available in production.")

class MonetizationPlatform(db.Model):
    """Platform for monetization (affiliate networks, ad networks, etc.)"""
    __tablename__ = 'monetization_platforms'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    platform_id = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    website = Column(String(255))
    api_key_name = Column(String(100))  # Name of the environment variable storing the API key
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    links = relationship("MonetizationLink", back_populates="platform")
    campaigns = relationship("MonetizationCampaign", back_populates="platform")

class MonetizationLink(db.Model):
    """Individual monetization links for videos"""
    __tablename__ = 'monetization_links'
    
    id = Column(Integer, primary_key=True)
    # Using UUID for public-facing IDs (security and tracking benefits)
    public_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True)
    video_id = Column(Integer, ForeignKey('videos.id'), nullable=False)
    platform_id = Column(Integer, ForeignKey('monetization_platforms.id'), nullable=False)
    affiliate_id = Column(String(255))  # Affiliate/publisher ID for this link
    campaign_id = Column(Integer, ForeignKey('monetization_campaigns.id'))
    url = Column(String(1024), nullable=False)  # The actual monetized URL
    short_url = Column(String(255))  # Shortened version of the URL
    utm_source = Column(String(100))
    utm_medium = Column(String(100))
    utm_campaign = Column(String(100))
    utm_content = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    video = relationship("Video", back_populates="monetization_links")
    platform = relationship("MonetizationPlatform", back_populates="links")
    campaign = relationship("MonetizationCampaign", back_populates="links")
    clicks = relationship("LinkClick", back_populates="link")
    conversions = relationship("Conversion", back_populates="link")

class MonetizationCampaign(db.Model):
    """Monetization campaigns for tracking and grouping links"""
    __tablename__ = 'monetization_campaigns'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    platform_id = Column(Integer, ForeignKey('monetization_platforms.id'), nullable=False)
    description = Column(Text)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    budget = Column(Float)
    target_cpc = Column(Float)  # Target cost per click
    target_cpa = Column(Float)  # Target cost per acquisition
    is_active = Column(Boolean, default=True)
    settings = Column(JSON)  # Flexible campaign settings
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    platform = relationship("MonetizationPlatform", back_populates="campaigns")
    links = relationship("MonetizationLink", back_populates="campaign")
    geo_targets = relationship("GeoTarget", back_populates="campaign")

class GeoTarget(db.Model):
    """Geographic targeting for monetization campaigns"""
    __tablename__ = 'geo_targets'
    
    id = Column(Integer, primary_key=True)
    campaign_id = Column(Integer, ForeignKey('monetization_campaigns.id'), nullable=False)
    country_code = Column(String(2))  # ISO 3166-1 alpha-2 country code
    region = Column(String(100))  # State/province/region
    city = Column(String(100))
    postal_code = Column(String(20))
    priority = Column(Integer, default=0)  # Higher priority targets override lower ones
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    campaign = relationship("MonetizationCampaign", back_populates="geo_targets")

class LinkClick(db.Model):
    """Tracks clicks on monetization links"""
    __tablename__ = 'link_clicks'
    
    id = Column(Integer, primary_key=True)
    link_id = Column(Integer, ForeignKey('monetization_links.id'), nullable=False)
    session_id = Column(String(100))
    user_id = Column(Integer, ForeignKey('users.id'))
    ip_address = Column(String(45))  # IPv6-compatible
    user_agent = Column(Text)
    referer = Column(String(1024))
    device_type = Column(String(50))  # mobile, desktop, tablet, etc.
    browser = Column(String(100))
    os = Column(String(100))
    country_code = Column(String(2))
    region = Column(String(100))
    city = Column(String(100))
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    link = relationship("MonetizationLink", back_populates="clicks")
    user = relationship("User")

class Conversion(db.Model):
    """Tracks conversions from monetization links"""
    __tablename__ = 'conversions'
    
    id = Column(Integer, primary_key=True)
    link_id = Column(Integer, ForeignKey('monetization_links.id'), nullable=False)
    transaction_id = Column(String(255), unique=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    session_id = Column(String(100))
    amount = Column(Float)  # Transaction amount
    commission = Column(Float)  # Commission earned
    currency = Column(String(3))  # ISO 4217 currency code
    status = Column(Enum('pending', 'approved', 'rejected', 'paid', name='conversion_status'))
    event_metadata = Column(JSON)  # Additional conversion data (previously named 'metadata')
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    link = relationship("MonetizationLink", back_populates="conversions")
    user = relationship("User")

class RevenueReport(db.Model):
    """Aggregated revenue reports"""
    __tablename__ = 'revenue_reports'
    
    id = Column(Integer, primary_key=True)
    platform_id = Column(Integer, ForeignKey('monetization_platforms.id'), nullable=False)
    campaign_id = Column(Integer, ForeignKey('monetization_campaigns.id'))
    report_date = Column(DateTime, nullable=False)
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    revenue = Column(Float, default=0)
    costs = Column(Float, default=0)
    profit = Column(Float, default=0)
    ctr = Column(Float)  # Click-through rate
    cvr = Column(Float)  # Conversion rate
    epc = Column(Float)  # Earnings per click
    source = Column(String(100))  # Where the report data came from
    is_finalized = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    platform = relationship("MonetizationPlatform")
    campaign = relationship("MonetizationCampaign")

class MonetizationSetting(db.Model):
    """Global monetization settings"""
    __tablename__ = 'monetization_settings'
    
    id = Column(Integer, primary_key=True)
    key = Column(String(100), nullable=False, unique=True)
    value = Column(Text)
    description = Column(Text)
    is_public = Column(Boolean, default=False)  # Whether this setting is visible to non-admin users
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)