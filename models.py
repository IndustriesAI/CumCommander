import json
import uuid
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy

# Create a single SQLAlchemy instance to be used across the app
db = SQLAlchemy()

def init_db():
    """Initialize the database with required tables"""
    db.create_all()

class User(UserMixin, db.Model):
    """User model for authentication and permissions"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Video(db.Model):
    """Video model for storing video metadata"""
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
    
    category = db.relationship('Category', backref='videos')
    monetizations = db.relationship('VideoMonetization', backref='video', lazy='dynamic')
    
    def get_tags(self):
        """Get tags as a list"""
        if self.tags:
            return json.loads(self.tags)
        return []
    
    def set_tags(self, tags_list):
        """Set tags from a list"""
        self.tags = json.dumps(tags_list)
    
    def get_slug(self):
        """Get URL-friendly slug for the video title"""
        from urllib.parse import quote
        return quote(self.title.lower().replace(' ', '-'))
        
    def get_landing_page_url(self):
        """Get the monetized landing page URL"""
        return f"/watch/{self.id}/{self.get_slug()}"
    
    def generate_seo_content(self):
        """Generate SEO-optimized titles and descriptions"""
        if not self.seo_title:
            # Create SEO title based on original title and category
            category_name = self.category.name if self.category else ""
            self.seo_title = f"{self.title} - {category_name} Video"
            
        if not self.seo_description:
            # Generate a basic SEO description
            tags = ", ".join(self.get_tags()[:5]) if self.get_tags() else ""
            duration_mins = self.duration // 60 if self.duration else 0
            self.seo_description = f"Watch this {duration_mins}-minute {tags} video. High-quality content featuring {self.title}."

class Category(db.Model):
    """Category model for organizing videos"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    slug = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ProcessingQueue(db.Model):
    """Queue for video processing tasks"""
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.String(64), nullable=False)
    source_platform = db.Column(db.String(32), nullable=False)
    source_url = db.Column(db.String(512))
    status = db.Column(db.String(32), default='pending')  # pending, processing, completed, failed
    error = db.Column(db.Text)
    attempts = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Setting(db.Model):
    """System settings"""
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(64), unique=True, nullable=False)
    value = db.Column(db.Text)
    description = db.Column(db.Text)
    
    @classmethod
    def get(cls, key, default=None):
        """Get setting value by key"""
        setting = cls.query.filter_by(key=key).first()
        if setting:
            return setting.value
        return default
    
    @classmethod
    def set(cls, key, value, description=None):
        """Set setting value"""
        setting = cls.query.filter_by(key=key).first()
        if setting:
            setting.value = value
            if description:
                setting.description = description
        else:
            setting = cls(key=key, value=value, description=description)
            db.session.add(setting)
        db.session.commit()

class MonetizationLink(db.Model):
    """Model for storing monetized outbound links"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    base_url = db.Column(db.String(512), nullable=False)
    affiliate_id = db.Column(db.String(128))
    tracking_params = db.Column(db.Text)  # JSON string of URL parameters
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_tracking_params(self):
        """Get tracking parameters as a dict"""
        if self.tracking_params:
            return json.loads(self.tracking_params)
        return {}
    
    def set_tracking_params(self, params_dict):
        """Set tracking parameters from a dict"""
        self.tracking_params = json.dumps(params_dict)
    
    def get_redirect_url(self, source_video_id=None, campaign=None):
        """Generate a redirect URL with tracking parameters"""
        from urllib.parse import urlencode
        
        # Base tracking parameters
        params = self.get_tracking_params()
        
        # Add dynamic parameters
        if source_video_id:
            params['src'] = str(source_video_id)
        if campaign:
            params['campaign'] = campaign
            
        params['tid'] = str(uuid.uuid4())[:8]  # Add tracking ID
        
        # Construct URL with affiliate ID and tracking parameters
        base = self.base_url
        if '?' in base:
            url = f"{base}&{urlencode(params)}"
        else:
            url = f"{base}?{urlencode(params)}"
            
        if self.affiliate_id:
            if 'AFFILIATE_ID' in url:
                url = url.replace('AFFILIATE_ID', self.affiliate_id)
            else:
                url += f"&aid={self.affiliate_id}"
                
        return url

class VideoMonetization(db.Model):
    """Model for video-specific monetization settings"""
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey('video.id'), nullable=False)
    monetization_type = db.Column(db.String(32), default='default') # default, ads, links, both, none
    ad_frequency = db.Column(db.Integer, default=30)  # Seconds between ads
    primary_link_id = db.Column(db.Integer, db.ForeignKey('monetization_link.id'))
    secondary_link_id = db.Column(db.Integer, db.ForeignKey('monetization_link.id'))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    primary_link = db.relationship('MonetizationLink', foreign_keys=[primary_link_id])
    secondary_link = db.relationship('MonetizationLink', foreign_keys=[secondary_link_id])

class Conversion(db.Model):
    """Model for tracking link conversions"""
    id = db.Column(db.Integer, primary_key=True)
    tracking_id = db.Column(db.String(32), nullable=False)
    video_id = db.Column(db.Integer, db.ForeignKey('video.id'))
    link_id = db.Column(db.Integer, db.ForeignKey('monetization_link.id'))
    ip_address = db.Column(db.String(45))  # IPv6 compatible
    user_agent = db.Column(db.String(256))
    referrer = db.Column(db.String(512))
    country_code = db.Column(db.String(2))
    campaign = db.Column(db.String(64))
    event_type = db.Column(db.String(16), default='click')  # click, conversion
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    video = db.relationship('Video')
    link = db.relationship('MonetizationLink')

class GeoTargeting(db.Model):
    """Model for geographic targeting rules"""
    id = db.Column(db.Integer, primary_key=True)
    country_code = db.Column(db.String(2), nullable=False)
    link_id = db.Column(db.Integer, db.ForeignKey('monetization_link.id'))
    priority = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    link = db.relationship('MonetizationLink')
    
    @classmethod
    def get_link_for_country(cls, country_code):
        """Get the best monetization link for a specific country"""
        rule = cls.query.filter_by(
            country_code=country_code, 
            is_active=True
        ).order_by(cls.priority.desc()).first()
        
        if rule and rule.link.is_active:
            return rule.link
        return None
