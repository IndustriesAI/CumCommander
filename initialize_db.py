"""
VibeStream - Database Initialization Script
This script initializes the database with sample data
"""
from app import app, db
from models import User, Category, Video, Setting, MonetizationLink, GeoTargeting, VideoMonetization
from werkzeug.security import generate_password_hash
import json
from datetime import datetime, timedelta
import random

def create_admin_user():
    """Create admin user"""
    with app.app_context():
        # Check if user exists
        if User.query.filter_by(username="admin").first() is None:
            admin = User(
                username="admin",
                email="admin@vibestream.com",
                password_hash=generate_password_hash("admin123"),
                is_active=True,
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created successfully")
        else:
            print("👉 Admin user already exists")

def create_categories():
    """Create default categories"""
    categories = [
        {"name": "Amateur", "slug": "amateur", "description": "Amateur videos"},
        {"name": "Asian", "slug": "asian", "description": "Asian themed videos"},
        {"name": "Blonde", "slug": "blonde", "description": "Videos featuring blonde performers"},
        {"name": "Brunette", "slug": "brunette", "description": "Videos featuring brunette performers"},
        {"name": "Ebony", "slug": "ebony", "description": "Ebony themed videos"},
        {"name": "Latina", "slug": "latina", "description": "Latina themed videos"}
    ]
    
    with app.app_context():
        # Check if categories exist
        if Category.query.count() == 0:
            for cat_data in categories:
                category = Category(
                    name=cat_data["name"],
                    slug=cat_data["slug"],
                    description=cat_data["description"],
                    is_active=True,
                    created_at=datetime.utcnow()
                )
                db.session.add(category)
            
            db.session.commit()
            print(f"✅ Created {len(categories)} categories")
        else:
            print("👉 Categories already exist")

def create_videos():
    """Create sample videos"""
    sample_videos = [
        {
            "title": "Amateur Couple Enjoying Time Together",
            "source_id": "sample-vid-001",
            "source_platform": "streamtape",
            "duration": 180,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Amateur+Video",
            "category_slug": "amateur",
            "tags": ["amateur", "couple", "homemade"],
            "is_featured": True,
            "is_trending": True
        },
        {
            "title": "Asian Beauty Shows Her Skills",
            "source_id": "sample-vid-002",
            "source_platform": "streamtape",
            "duration": 240,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Asian+Video",
            "category_slug": "asian",
            "tags": ["asian", "beauty", "solo"],
            "is_featured": True,
            "is_trending": False
        },
        {
            "title": "Blonde Bombshell in Action",
            "source_id": "sample-vid-003",
            "source_platform": "streamtape",
            "duration": 300,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Blonde+Video",
            "category_slug": "blonde",
            "tags": ["blonde", "action", "hardcore"],
            "is_featured": False,
            "is_trending": True
        },
        {
            "title": "Brunette Beauty Teases the Camera",
            "source_id": "sample-vid-004",
            "source_platform": "streamtape",
            "duration": 220,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Brunette+Video",
            "category_slug": "brunette",
            "tags": ["brunette", "tease", "solo"],
            "is_featured": False,
            "is_trending": False
        },
        {
            "title": "Ebony Queen Shows Her Moves",
            "source_id": "sample-vid-005",
            "source_platform": "streamtape",
            "duration": 260,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Ebony+Video",
            "category_slug": "ebony",
            "tags": ["ebony", "dance", "solo"],
            "is_featured": False,
            "is_trending": False
        },
        {
            "title": "Latina Sensation in Hot Scene",
            "source_id": "sample-vid-006",
            "source_platform": "streamtape",
            "duration": 290,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Latina+Video",
            "category_slug": "latina",
            "tags": ["latina", "hot", "scene"],
            "is_featured": False,
            "is_trending": False
        }
    ]
    
    with app.app_context():
        # Check if videos exist
        if Video.query.count() == 0:
            for vid_data in sample_videos:
                # Get category
                category = Category.query.filter_by(slug=vid_data["category_slug"]).first()
                if not category:
                    print(f"⚠️ Category {vid_data['category_slug']} not found")
                    continue
                
                # Create random date in the past few days
                days_ago = random.randint(1, 30)
                created_date = datetime.utcnow() - timedelta(days=days_ago)
                
                # Create the video
                video = Video(
                    title=vid_data["title"],
                    source_id=vid_data["source_id"],
                    source_platform=vid_data["source_platform"],
                    duration=vid_data["duration"],
                    thumbnail_url=vid_data["thumbnail_url"],
                    category_id=category.id,
                    _tags=json.dumps(vid_data["tags"]),
                    views=random.randint(100, 5000),
                    likes=random.randint(10, 500),
                    created_at=created_date,
                    processed_at=created_date + timedelta(hours=2),
                    is_active=True,
                    is_featured=vid_data.get("is_featured", False),
                    is_trending=vid_data.get("is_trending", False),
                    seo_title=f"{vid_data['title']} | VibeStream",
                    seo_description=f"Watch {vid_data['title']} and more videos on VibeStream"
                )
                db.session.add(video)
            
            db.session.commit()
            print(f"✅ Created {len(sample_videos)} sample videos")
        else:
            print("👉 Videos already exist")

def create_settings():
    """Create default settings"""
    default_settings = [
        {"key": "site_name", "value": "VibeStream"},
        {"key": "site_description", "value": "Watch the best videos on VibeStream"},
        {"key": "videos_per_page", "value": "12"},
        {"key": "trending_threshold", "value": "1000"},
        {"key": "fetch_interval_hours", "value": "24"}
    ]
    
    with app.app_context():
        # Check if settings exist
        if Setting.query.count() == 0:
            for setting_data in default_settings:
                setting = Setting(
                    key=setting_data["key"],
                    value=setting_data["value"]
                )
                db.session.add(setting)
            
            db.session.commit()
            print(f"✅ Created {len(default_settings)} default settings")
        else:
            print("👉 Settings already exist")

def create_monetization():
    """Create monetization data"""
    # Sample monetization links
    monetization_links = [
        {
            "name": "Primary Partner",
            "base_url": "https://example.com/affiliate",
            "affiliate_id": "vibestream1",
            "utm_source": "vibestream",
            "utm_medium": "website",
            "utm_campaign": "primary"
        },
        {
            "name": "Secondary Partner",
            "base_url": "https://example2.com/affiliate",
            "affiliate_id": "vibestream2",
            "utm_source": "vibestream",
            "utm_medium": "video",
            "utm_campaign": "secondary"
        }
    ]
    
    # Sample geo targeting rules
    geo_rules = [
        {"country_code": "US", "link_name": "Primary Partner", "priority": 100},
        {"country_code": "UK", "link_name": "Secondary Partner", "priority": 90},
        {"country_code": "CA", "link_name": "Primary Partner", "priority": 80},
        {"country_code": "AU", "link_name": "Secondary Partner", "priority": 70}
    ]
    
    with app.app_context():
        # Create monetization links if they don't exist
        if MonetizationLink.query.count() == 0:
            for link_data in monetization_links:
                link = MonetizationLink(
                    name=link_data["name"],
                    base_url=link_data["base_url"],
                    affiliate_id=link_data["affiliate_id"],
                    utm_source=link_data["utm_source"],
                    utm_medium=link_data["utm_medium"],
                    utm_campaign=link_data["utm_campaign"],
                    is_active=True,
                    created_at=datetime.utcnow()
                )
                db.session.add(link)
            
            db.session.commit()
            print(f"✅ Created {len(monetization_links)} monetization links")
        else:
            print("👉 Monetization links already exist")
        
        # Create geo targeting rules if they don't exist
        if GeoTargeting.query.count() == 0:
            for rule_data in geo_rules:
                # Get the link
                link = MonetizationLink.query.filter_by(name=rule_data["link_name"]).first()
                if not link:
                    print(f"⚠️ Monetization link {rule_data['link_name']} not found")
                    continue
                
                rule = GeoTargeting(
                    country_code=rule_data["country_code"],
                    link_id=link.id,
                    priority=rule_data["priority"],
                    is_active=True
                )
                db.session.add(rule)
            
            db.session.commit()
            print(f"✅ Created {len(geo_rules)} geo targeting rules")
        else:
            print("👉 Geo targeting rules already exist")
        
        # Apply monetization to videos if not already done
        if VideoMonetization.query.count() == 0:
            # Get all videos
            videos = Video.query.all()
            
            # Get monetization links
            primary_link = MonetizationLink.query.filter_by(name="Primary Partner").first()
            secondary_link = MonetizationLink.query.filter_by(name="Secondary Partner").first()
            
            if primary_link and secondary_link and videos:
                for video in videos:
                    # Choose random monetization type
                    monetization_type = random.choice(["default", "ads", "links", "both"])
                    
                    # Create video monetization
                    video_mon = VideoMonetization(
                        video_id=video.id,
                        monetization_type=monetization_type,
                        ad_frequency=random.choice([15, 30, 45, 60]),
                        primary_link_id=primary_link.id,
                        secondary_link_id=secondary_link.id,
                        is_active=True
                    )
                    db.session.add(video_mon)
                
                db.session.commit()
                print(f"✅ Applied monetization to {len(videos)} videos")
            else:
                print("⚠️ Monetization links or videos not found")
        else:
            print("👉 Video monetization already exists")

def initialize_database():
    """Initialize database with sample data"""
    print("🚀 Initializing database...")
    
    # Create tables
    with app.app_context():
        db.create_all()
        print("✅ Database tables created")
    
    # Create sample data
    create_admin_user()
    create_categories()
    create_videos()
    create_settings()
    create_monetization()
    
    print("✅ Database initialization complete!")

if __name__ == "__main__":
    initialize_database()