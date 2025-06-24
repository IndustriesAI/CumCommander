"""
Monetization and payment models
"""
from datetime import datetime
from app import db


class Subscription(db.Model):
    """User subscription model"""
    __tablename__ = 'subscriptions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Stripe data
    stripe_subscription_id = db.Column(db.String(255), unique=True)
    stripe_customer_id = db.Column(db.String(255))
    stripe_price_id = db.Column(db.String(255))
    
    # Subscription details
    plan_type = db.Column(db.String(50), nullable=False)  # premium_monthly, premium_yearly, vip_monthly
    status = db.Column(db.String(20), default='active')  # active, canceled, past_due, unpaid
    current_period_start = db.Column(db.DateTime)
    current_period_end = db.Column(db.DateTime)
    cancel_at_period_end = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def is_active(self):
        """Check if subscription is currently active"""
        if self.status != 'active':
            return False
        
        if self.current_period_end and self.current_period_end < datetime.utcnow():
            return False
        
        return True
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'plan_type': self.plan_type,
            'status': self.status,
            'current_period_end': self.current_period_end.isoformat() if self.current_period_end else None,
            'cancel_at_period_end': self.cancel_at_period_end,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Subscription {self.plan_type}:{self.status}>'


class Payment(db.Model):
    """Payment transactions model"""
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    video_id = db.Column(db.Integer, db.ForeignKey('videos.id'), nullable=True)  # For pay-per-view
    
    # Stripe data
    stripe_payment_intent_id = db.Column(db.String(255), unique=True)
    stripe_checkout_session_id = db.Column(db.String(255), unique=True)
    
    # Payment details
    payment_type = db.Column(db.String(20), nullable=False)  # subscription, pay_per_view
    amount = db.Column(db.Integer, nullable=False)  # Amount in cents
    currency = db.Column(db.String(3), default='usd')
    status = db.Column(db.String(20), default='pending')  # pending, completed, failed, refunded
    
    # Metadata
    description = db.Column(db.String(255))
    payment_metadata = db.Column(db.JSON)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Relationships
    video = db.relationship('Video', backref='payments')
    
    def complete_payment(self):
        """Mark payment as completed"""
        self.status = 'completed'
        self.completed_at = datetime.utcnow()
        db.session.add(self)
    
    def fail_payment(self):
        """Mark payment as failed"""
        self.status = 'failed'
        self.completed_at = datetime.utcnow()
        db.session.add(self)
    
    def get_amount_display(self):
        """Get formatted amount for display"""
        return f"${self.amount / 100:.2f}"
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'payment_type': self.payment_type,
            'amount': self.amount,
            'currency': self.currency,
            'status': self.status,
            'description': self.description,
            'payment_metadata': self.payment_metadata,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    def __repr__(self):
        return f'<Payment {self.payment_type}:${self.amount/100:.2f}>'


class Settings(db.Model):
    """Application settings model"""
    __tablename__ = 'settings'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text)
    description = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @staticmethod
    def get_setting(key, default=None):
        """Get setting value by key"""
        setting = Settings.query.filter_by(key=key).first()
        return setting.value if setting else default
    
    @staticmethod
    def set_setting(key, value, description=None):
        """Set setting value"""
        setting = Settings.query.filter_by(key=key).first()
        if setting:
            setting.value = value
            if description:
                setting.description = description
        else:
            setting = Settings(key=key, value=value, description=description)
        
        db.session.add(setting)
        return setting
    
    def __repr__(self):
        return f'<Settings {self.key}={self.value}>'