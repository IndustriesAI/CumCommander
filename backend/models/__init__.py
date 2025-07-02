
"""
Backend Models Module
Database models for the VibeStream platform
"""
from .user import User
from .video import Video
from .category import Category
from .monetization import MonetizationSettings, ReferralLink, Revenue
from .processing_queue import ProcessingQueue
from .setting import Setting

# Import the database instance
from backend.app import db

def init_db():
    """Initialize database tables"""
    try:
        db.create_all()
        print("✅ Database tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
        return False

__all__ = [
    'User', 'Video', 'Category', 'MonetizationSettings', 
    'ReferralLink', 'Revenue', 'ProcessingQueue', 'Setting',
    'init_db', 'db'
]
