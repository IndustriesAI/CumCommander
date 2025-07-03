
"""
Monetization related models
"""
import json
from datetime import datetime
from urllib.parse import urlencode

from backend.app import db


class MonetizationSettings(db.Model):
    """Global monetization settings"""
    __tablename__ = 'monetization_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(64), unique=True, nullable=False)
    value = db.Column(db.Text)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<MonetizationSettings {self.key}>'
    
    @classmethod
    def get(cls, key, default=None):
        """Get setting value by key"""
        setting = cls.query.filter_by(key=key, is_active=True).first()
        if setting:
            return setting.value
        return default
    
    @classmethod
    def set(cls, key, value, description=None):
        """Set setting value"""
        setting = cls.query.filter_by(key=key).first()
        if not setting:
            setting = cls(key=key, description=description)
        
        setting.value = value
        setting.updated_at = datetime.utcnow()
        db.session.add(setting)
        db.session.commit()
        return setting


class ReferralLink(db.Model):
    """Model for referral link tracking"""
    __tablename__ = 'referral_links'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    code = db.Column(db.String(32), unique=True, nullable=False)
    clicks = db.Column(db.Integer, default=0)
    conversions = db.Column(db.Integer, default=0)
    commission_rate = db.Column(db.Float, default=0.1)  # 10% default
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='referral_links')
    
    def __repr__(self):
        return f'<ReferralLink {self.code}>'
    
    def increment_clicks(self):
        """Increment click count"""
        self.clicks += 1
        db.session.commit()
    
    def increment_conversions(self):
        """Increment conversion count"""
        self.conversions += 1
        db.session.commit()


class Revenue(db.Model):
    """Model for tracking revenue"""
    __tablename__ = 'revenue'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    video_id = db.Column(db.Integer, db.ForeignKey('video.id'))
    referral_id = db.Column(db.Integer, db.ForeignKey('referral_links.id'))
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(3), default='USD')
    revenue_type = db.Column(db.String(32), nullable=False)  # ad, subscription, referral, ppv
    status = db.Column(db.String(16), default='pending')  # pending, paid, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    paid_at = db.Column(db.DateTime)
    
    # Relationships
    user = db.relationship('User', backref='revenue_records')
    video = db.relationship('Video', backref='revenue_records')
    referral = db.relationship('ReferralLink', backref='revenue_records')
    
    def __repr__(self):
        return f'<Revenue ${self.amount} - {self.revenue_type}>'
    
    def mark_as_paid(self):
        """Mark revenue as paid"""
        self.status = 'paid'
        self.paid_at = datetime.utcnow()
        db.session.commit()


class MonetizationLink(db.Model):
    """Model for storing monetized outbound links"""
    __tablename__ = 'monetization_links'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    base_url = db.Column(db.String(512), nullable=False)
    affiliate_id = db.Column(db.String(128))
    tracking_params = db.Column(db.Text)  # JSON string of URL parameters
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<MonetizationLink {self.name}>'
    
    def get_tracking_params(self):
        """Get tracking parameters as a dict"""
        if not self.tracking_params:
            return {}
        try:
            return json.loads(self.tracking_params)
        except json.JSONDecodeError:
            return {}
    
    def set_tracking_params(self, params_dict):
        """Set tracking parameters from a dict"""
        if params_dict:
            self.tracking_params = json.dumps(params_dict)
        else:
            self.tracking_params = None
    
    def get_redirect_url(self, source_video_id=None, campaign=None):
        """Generate a redirect URL with tracking parameters"""
        from flask import url_for
        
        # Generate a tracking ID for this redirect
        import uuid
        tracking_id = str(uuid.uuid4()).replace('-', '')[:16]
        
        # Create the redirect URL through our tracking system
        redirect_url = url_for('monetization.redirect_link', 
                             tracking_id=tracking_id, 
                             _external=True)
        
        # Store the conversion data
        conversion = Conversion(
            tracking_id=tracking_id,
            video_id=source_video_id,
            link_id=self.id,
            campaign=campaign,
            event_type='click'
        )
        db.session.add(conversion)
        db.session.commit()
        
        return redirect_url


class Conversion(db.Model):
    """Model for tracking link conversions"""
    __tablename__ = 'conversions'
    
    id = db.Column(db.Integer, primary_key=True)
    tracking_id = db.Column(db.String(32), nullable=False)
    video_id = db.Column(db.Integer, db.ForeignKey('video.id'))
    link_id = db.Column(db.Integer, db.ForeignKey('monetization_links.id'))
    ip_address = db.Column(db.String(45))  # IPv6 compatible
    user_agent = db.Column(db.String(256))
    referrer = db.Column(db.String(512))
    country_code = db.Column(db.String(2))
    campaign = db.Column(db.String(64))
    event_type = db.Column(db.String(16), default='click')  # click, conversion
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    video = db.relationship('Video')
    link = db.relationship('MonetizationLink')
    
    def __repr__(self):
        return f'<Conversion {self.tracking_id}>'


class GeoTargeting(db.Model):
    """Model for geographic targeting rules"""
    __tablename__ = 'geo_targeting'
    
    id = db.Column(db.Integer, primary_key=True)
    country_code = db.Column(db.String(2), nullable=False)
    link_id = db.Column(db.Integer, db.ForeignKey('monetization_links.id'))
    priority = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    link = db.relationship('MonetizationLink')
    
    def __repr__(self):
        return f'<GeoTargeting {self.country_code} -> {self.link_id}>'
    
    @classmethod
    def get_link_for_country(cls, country_code):
        """Get the best monetization link for a specific country"""
        if not country_code:
            return None
            
        # Find the highest priority targeting rule for this country
        rule = cls.query.filter_by(
            country_code=country_code, 
            is_active=True
        ).order_by(cls.priority.desc()).first()
        
        if rule and rule.link and rule.link.is_active:
            return rule.link
            
        # Fallback to any active link
        return MonetizationLink.query.filter_by(is_active=True).first()
