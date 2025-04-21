"""
Security utilities for the VibeStream application
"""
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import current_user

from backend.app import login_manager
from backend.models.user import User


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login"""
    return User.query.get(int(user_id))


def verify_admin_access():
    """
    Verify if a user has admin access.
    In demo mode, automatically grant admin privileges.
    """
    from backend.core.config import Config
    from backend.app import db
    
    if not current_user.is_authenticated:
        return False
        
    # In demo mode, automatically make users admins
    if Config.DEMO_MODE and not current_user.is_admin:
        current_user.is_admin = True
        db.session.commit()
    
    return current_user.is_admin


def hash_password(password):
    """Generate a secure hash of a password"""
    return generate_password_hash(password)


def check_password(hashed_password, password):
    """Check if a password matches the stored hash"""
    return check_password_hash(hashed_password, password)