
"""
Backend Models Module
Database models for the VibeStream platform
"""
try:
    from backend.app import db
except ImportError:
    # Fallback for direct imports
    from flask_sqlalchemy import SQLAlchemy
    db = SQLAlchemy()

from .user import User
from .video import Video, VideoMonetization
from .category import Category
from .monetization import (
    MonetizationSettings, ReferralLink, Revenue, 
    MonetizationLink, Conversion, GeoTargeting
)
from .processing_queue import ProcessingQueue
from .setting import Setting

def init_db(app=None):
    """Initialize database tables"""
    try:
        if app:
            with app.app_context():
                db.create_all()
        else:
            db.create_all()
        
        print("✅ Database tables created successfully")
        
        # Create default admin user if it doesn't exist
        try:
            admin_user = User.query.filter_by(username='admin').first()
            if not admin_user:
                admin_user = User(
                    username='admin',
                    email='admin@vibestream.com',
                    is_admin=True
                )
                admin_user.set_password('admin123')
                db.session.add(admin_user)
                db.session.commit()
                print("✅ Default admin user created")
        except Exception as e:
            print(f"⚠️ Admin user creation: {e}")
        
        # Create default settings
        default_settings = [
            ('site_name', 'VibeStream', 'Site name', 'general'),
            ('site_description', 'Premium video streaming platform', 'Site description', 'general'),
            ('max_file_size', '100', 'Max file size in MB', 'video'),
            ('videos_per_page', '20', 'Videos per page', 'general'),
            ('commission_rate', '0.10', 'Default commission rate', 'monetization'),
            ('currency', 'USD', 'Default currency', 'monetization')
        ]
        
        try:
            for key, value, description, category in default_settings:
                if not Setting.query.filter_by(key=key).first():
                    setting = Setting(
                        key=key,
                        value=value,
                        description=description,
                        category=category
                    )
                    db.session.add(setting)
            
            db.session.commit()
            print("✅ Default settings created")
        except Exception as e:
            print(f"⚠️ Settings creation: {e}")
            db.session.rollback()
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
        if 'db' in locals():
            try:
                db.session.rollback()
            except:
                pass
        return False

def get_model_stats():
    """Get statistics for all models"""
    try:
        stats = {
            'users': User.query.count(),
            'videos': Video.query.count(),
            'categories': Category.query.count(),
            'processing_queue': ProcessingQueue.query.count(),
            'monetization_links': MonetizationLink.query.count(),
            'referral_links': ReferralLink.query.count(),
            'revenue_records': Revenue.query.count(),
            'settings': Setting.query.count()
        }
        return stats
    except Exception as e:
        print(f"Error getting model stats: {e}")
        return {}

__all__ = [
    'User', 'Video', 'VideoMonetization', 'Category', 
    'MonetizationSettings', 'ReferralLink', 'Revenue', 
    'MonetizationLink', 'Conversion', 'GeoTargeting',
    'ProcessingQueue', 'Setting', 'init_db', 'get_model_stats', 'db'
]
