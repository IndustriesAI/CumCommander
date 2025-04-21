"""
Monetization related models
"""
import json
from datetime import datetime
from urllib.parse import urlencode

from backend.app import db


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
    
    def __repr__(self):
        return f'<MonetizationLink {self.name}>'
    
    def get_tracking_params(self):
        """Get tracking parameters as a dict"""
        if not self.tracking_params:
            return {}
        return json.loads(self.tracking_params)
    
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
    
    # Relationships
    video = db.relationship('Video')
    link = db.relationship('MonetizationLink')
    
    def __repr__(self):
        return f'<Conversion {self.tracking_id}>'


class GeoTargeting(db.Model):
    """Model for geographic targeting rules"""
    id = db.Column(db.Integer, primary_key=True)
    country_code = db.Column(db.String(2), nullable=False)
    link_id = db.Column(db.Integer, db.ForeignKey('monetization_link.id'))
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