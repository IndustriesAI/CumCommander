
"""
User model for authentication and permissions
"""
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from backend.app import db


class User(UserMixin, db.Model):
    """User model for authentication and permissions"""
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<User {self.username}>'
        
    def set_password(self, password):
        """Set user password hash"""
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        """Check password against stored hash"""
        return check_password_hash(self.password_hash, password)
    
    def update_last_login(self):
        """Update last login timestamp"""
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    def get_total_revenue(self):
        """Get total revenue for this user"""
        from .monetization import Revenue
        total = db.session.query(db.func.sum(Revenue.amount)).filter_by(
            user_id=self.id, 
            status='paid'
        ).scalar()
        return total or 0.0
    
    def get_pending_revenue(self):
        """Get pending revenue for this user"""
        from .monetization import Revenue
        total = db.session.query(db.func.sum(Revenue.amount)).filter_by(
            user_id=self.id, 
            status='pending'
        ).scalar()
        return total or 0.0
