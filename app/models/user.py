"""
User model for authentication and authorization
"""
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from app import db


class User(UserMixin, db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    subscriptions = db.relationship('Subscription', backref='user', lazy='dynamic')
    payments = db.relationship('Payment', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def has_premium_access(self):
        """Check if user has active premium subscription"""
        active_sub = self.subscriptions.filter_by(
            status='active'
        ).first()
        return active_sub is not None
    
    def has_video_access(self, video_id):
        """Check if user has access to specific video"""
        if self.has_premium_access():
            return True
        
        # Check pay-per-view purchases
        ppv_payment = self.payments.filter_by(
            video_id=video_id,
            status='completed'
        ).first()
        return ppv_payment is not None
    
    def ping(self):
        """Update last seen timestamp"""
        self.last_seen = datetime.utcnow()
        db.session.add(self)
    
    def __repr__(self):
        return f'<User {self.username}>'