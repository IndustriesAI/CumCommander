
"""
VibeStream - Unified Database Initialization
Handles database creation, migration, and sample data population
"""
import os
import sys
import logging
from datetime import datetime, timedelta
import json
import random
from werkzeug.security import generate_password_hash

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import get_config
from app import create_app, db
from app.db.models import *

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/db_init.log', mode='a')
    ]
)
logger = logging.getLogger(__name__)

def ensure_directories():
    """Ensure required directories exist"""
    directories = ['logs', 'uploads', 'instance', 'static/uploads']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"✅ Directory ensured: {directory}")

def validate_environment():
    """Validate environment configuration"""
    config_class = get_config()
    warnings, errors = config_class.validate_config()
    
    if errors:
        logger.error("❌ Configuration errors found:")
        for error in errors:
            logger.error(f"  - {error}")
        return False
    
    if warnings:
        logger.warning("⚠️ Configuration warnings:")
        for warning in warnings:
            logger.warning(f"  - {warning}")
    
    return True

def create_database_tables(app):
    """Create all database tables"""
    with app.app_context():
        try:
            # Drop all tables if they exist (fresh start)
            logger.info("🗄️ Dropping existing tables...")
            db.drop_all()
            
            # Create all tables
            logger.info("🏗️ Creating database tables...")
            db.create_all()
            
            logger.info("✅ Database tables created successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to create database tables: {e}")
            return False

def create_admin_user(app):
    """Create admin user"""
    with app.app_context():
        try:
            # Check if admin user already exists
            admin = User.query.filter_by(username="admin").first()
            if admin:
                logger.info("👉 Admin user already exists")
                return True
            
            # Create admin user
            admin_password = os.environ.get('ADMIN_PASSWORD', 'admin123')
            admin = User(
                username="admin",
                email=os.environ.get('ADMIN_EMAIL', 'admin@vibestream.com'),
                password_hash=generate_password_hash(admin_password),
                is_active=True,
                is_admin=True,
                created_at=datetime.utcnow()
            )
            
            db.session.add(admin)
            db.session.commit()
            
            logger.info(f"✅ Admin user created successfully")
            logger.info(f"   Username: admin")
            logger.info(f"   Password: {admin_password}")
            logger.info(f"   Email: {admin.email}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to create admin user: {e}")
            return False

def create_categories(app):
    """Create default categories"""
    categories_data = [
        {"name": "Amateur", "slug": "amateur", "description": "Amateur videos from real people"},
        {"name": "Asian", "slug": "asian", "description": "Asian themed content"},
        {"name": "Blonde", "slug": "blonde", "description": "Videos featuring blonde performers"},
        {"name": "Brunette", "slug": "brunette", "description": "Videos featuring brunette performers"},
        {"name": "Ebony", "slug": "ebony", "description": "Ebony themed content"},
        {"name": "Latina", "slug": "latina", "description": "Latina themed content"},
        {"name": "MILF", "slug": "milf", "description": "Mature women content"},
        {"name": "Teen", "slug": "teen", "description": "Young adult content (18+)"},
        {"name": "Lesbian", "slug": "lesbian", "description": "Lesbian themed content"},
        {"name": "Anal", "slug": "anal", "description": "Anal themed content"}
    ]
    
    with app.app_context():
        try:
            existing_count = Category.query.count()
            if existing_count > 0:
                logger.info(f"👉 {existing_count} categories already exist")
                return True
            
            for cat_data in categories_data:
                category = Category(
                    name=cat_data["name"],
                    slug=cat_data["slug"],
                    description=cat_data["description"],
                    is_active=True,
                    created_at=datetime.utcnow()
                )
                db.session.add(category)
            
            db.session.commit()
            logger.info(f"✅ Created {len(categories_data)} categories")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to create categories: {e}")
            return False

def create_sample_videos(app):
    """Create sample videos for testing"""
    sample_videos = [
        {
            "title": "Amateur Couple Intimate Moments",
            "source_id": "sample_001",
            "source_platform": "streamtape",
            "duration": 1245,
            "thumbnail_url": "https://via.placeholder.com/640x360/FF6B6B/FFFFFF?text=Amateur+Video",
            "category_slug": "amateur",
            "tags": ["amateur", "couple", "intimate", "real"],
            "description": "Real amateur couple sharing intimate moments"
        },
        {
            "title": "Beautiful Asian Model Showcase",
            "source_id": "sample_002", 
            "source_platform": "streamtape",
            "duration": 1560,
            "thumbnail_url": "https://via.placeholder.com/640x360/4ECDC4/FFFFFF?text=Asian+Beauty",
            "category_slug": "asian",
            "tags": ["asian", "beauty", "model", "solo"],
            "description": "Stunning Asian model in artistic showcase"
        },
        {
            "title": "Blonde Goddess Dance Performance",
            "source_id": "sample_003",
            "source_platform": "streamtape", 
            "duration": 980,
            "thumbnail_url": "https://via.placeholder.com/640x360/FFE66D/FFFFFF?text=Blonde+Dance",
            "category_slug": "blonde",
            "tags": ["blonde", "dance", "performance", "artistic"],
            "description": "Elegant blonde performer in sensual dance"
        }
    ]
    
    with app.app_context():
        try:
            existing_count = Video.query.count()
            if existing_count > 0:
                logger.info(f"👉 {existing_count} videos already exist")
                return True
            
            for vid_data in sample_videos:
                # Find category
                category = Category.query.filter_by(slug=vid_data["category_slug"]).first()
                if not category:
                    logger.warning(f"⚠️ Category {vid_data['category_slug']} not found")
                    continue
                
                # Create video with random stats
                days_ago = random.randint(1, 30)
                created_date = datetime.utcnow() - timedelta(days=days_ago)
                
                video = Video(
                    title=vid_data["title"],
                    description=vid_data["description"],
                    source_id=vid_data["source_id"],
                    source_platform=vid_data["source_platform"],
                    duration=vid_data["duration"],
                    thumbnail_url=vid_data["thumbnail_url"],
                    category_id=category.id,
                    tags=json.dumps(vid_data["tags"]),
                    views=random.randint(500, 10000),
                    likes=random.randint(50, 1000),
                    created_at=created_date,
                    processed_at=created_date + timedelta(hours=1),
                    is_active=True,
                    is_featured=random.choice([True, False]),
                    is_trending=random.choice([True, False])
                )
                
                db.session.add(video)
            
            db.session.commit()
            logger.info(f"✅ Created {len(sample_videos)} sample videos")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to create sample videos: {e}")
            return False

def create_settings(app):
    """Create default application settings"""
    default_settings = [
        {"key": "site_name", "value": "VibeStream"},
        {"key": "site_description", "value": "Premium video streaming platform"},
        {"key": "videos_per_page", "value": "20"},
        {"key": "trending_threshold", "value": "1000"},
        {"key": "fetch_interval_hours", "value": "24"},
        {"key": "auto_seo_enabled", "value": "true"},
        {"key": "monetization_enabled", "value": "true"}
    ]
    
    with app.app_context():
        try:
            existing_count = Setting.query.count()
            if existing_count > 0:
                logger.info(f"👉 {existing_count} settings already exist")
                return True
            
            for setting_data in default_settings:
                setting = Setting(
                    key=setting_data["key"],
                    value=setting_data["value"]
                )
                db.session.add(setting)
            
            db.session.commit()
            logger.info(f"✅ Created {len(default_settings)} default settings")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to create settings: {e}")
            return False

def initialize_database():
    """Main database initialization function"""
    logger.info("🚀 Starting VibeStream database initialization...")
    
    # Ensure directories exist
    ensure_directories()
    
    # Validate environment
    if not validate_environment():
        logger.error("❌ Environment validation failed")
        return False
    
    # Create Flask app
    try:
        app = create_app()
        logger.info("✅ Flask app created successfully")
    except Exception as e:
        logger.error(f"❌ Failed to create Flask app: {e}")
        return False
    
    # Initialize database
    success_steps = []
    
    if create_database_tables(app):
        success_steps.append("Database tables")
    
    if create_admin_user(app):
        success_steps.append("Admin user")
    
    if create_categories(app):
        success_steps.append("Categories")
    
    if create_sample_videos(app):
        success_steps.append("Sample videos")
    
    if create_settings(app):
        success_steps.append("Settings")
    
    # Summary
    if len(success_steps) >= 4:  # At least core components
        logger.info("🎉 Database initialization completed successfully!")
        logger.info(f"✅ Completed: {', '.join(success_steps)}")
        logger.info("")
        logger.info("📊 Next Steps:")
        logger.info("  1. Update API keys in .env file")
        logger.info("  2. Access admin panel at: http://0.0.0.0:5000/admin")
        logger.info("  3. Login with username: admin")
        logger.info("  4. Configure monetization settings")
        logger.info("  5. Start content collection process")
        return True
    else:
        logger.error("❌ Database initialization failed")
        return False

if __name__ == "__main__":
    success = initialize_database()
    sys.exit(0 if success else 1)
