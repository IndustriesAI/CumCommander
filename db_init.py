"""
VibeStream - Database Initialization Script
This script initializes the database with necessary tables and sample data
"""
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
import os
import json
from datetime import datetime, timedelta
import random

from app import app, db
from models import User, Category, Video, Setting, MonetizationLink, GeoTargeting, VideoMonetization

def create_tables():
    """Create all database tables"""
    with app.app_context():
        db.create_all()
        print("✅ Database tables created successfully")

def create_admin():
    """Create admin user if no users exist"""
    with app.app_context():
        if User.query.count() == 0:
            admin = User(
                username="admin",
                email="admin@vibestream.com",
                password_hash=generate_password_hash("adminpassword"),
                is_active=True,
                is_admin=True,
                created_at=datetime.utcnow()
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created successfully")
        else:
            print("👉 Users already exist, skipping admin creation")

def create_categories():
    """Create default categories"""
    categories = [
        {"name": "Amateur", "slug": "amateur", "description": "Amateur videos from various sources"},
        {"name": "Asian", "slug": "asian", "description": "Asian themed videos"},
        {"name": "Blonde", "slug": "blonde", "description": "Videos featuring blonde performers"},
        {"name": "Brunette", "slug": "brunette", "description": "Videos featuring brunette performers"},
        {"name": "Ebony", "slug": "ebony", "description": "Ebony themed videos"},
        {"name": "Latina", "slug": "latina", "description": "Latina themed videos"}
    ]
    
    with app.app_context():
        if Category.query.count() == 0:
            for cat in categories:
                category = Category(
                    name=cat["name"],
                    slug=cat["slug"],
                    description=cat["description"],
                    is_active=True,
                    created_at=datetime.utcnow()
                )
                db.session.add(category)
            
            db.session.commit()
            print(f"✅ {len(categories)} categories created successfully")
        else:
            print("👉 Categories already exist, skipping creation")

def create_sample_videos():
    """Create sample videos for testing"""
    sample_videos = [
        {
            "title": "Sample Video 1",
            "source_id": "sample1",
            "source_platform": "streamtape",
            "duration": 180,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Sample+Video+1",
            "category_slug": "amateur",
            "tags": ["sample", "test", "amateur"]
        },
        {
            "title": "Sample Video 2",
            "source_id": "sample2",
            "source_platform": "streamtape",
            "duration": 240,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Sample+Video+2",
            "category_slug": "asian",
            "tags": ["sample", "test", "asian"]
        },
        {
            "title": "Sample Video 3",
            "source_id": "sample3",
            "source_platform": "streamtape",
            "duration": 300,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Sample+Video+3",
            "category_slug": "blonde",
            "tags": ["sample", "test", "blonde"]
        },
        {
            "title": "Sample Video 4",
            "source_id": "sample4",
            "source_platform": "streamtape",
            "duration": 220,
            "thumbnail_url": "https://via.placeholder.com/640x360.png?text=Sample+Video+4",
            "category_slug": "brunette",
            "tags": ["sample", "test", "brunette"]
        }
    ]
    
    with app.app_context():
        if Video.query.count() == 0:
            for idx, vid in enumerate(sample_videos):
                # Find category by slug
                category = Category.query.filter_by(slug=vid["category_slug"]).first()
                if not category:
                    print(f"⚠️ Category {vid['category_slug']} not found, skipping video")
                    continue
                
                # Create video with random date in the past few days
                days_ago = random.randint(1, 15)
                created_date = datetime.utcnow() - timedelta(days=days_ago)
                
                video = Video(
                    title=vid["title"],
                    source_id=vid["source_id"],
                    source_platform=vid["source_platform"],
                    duration=vid["duration"],
                    thumbnail_url=vid["thumbnail_url"],
                    category_id=category.id,
                    _tags=json.dumps(vid["tags"]),
                    views=random.randint(100, 2000),
                    likes=random.randint(10, 200),
                    created_at=created_date,
                    processed_at=created_date + timedelta(hours=1),
                    is_active=True,
                    is_featured=idx < 2,  # First two videos are featured
                    is_trending=idx == 0,  # First video is trending
                    seo_title=f"Watch {vid['title']} | VibeStream",
                    seo_description=f"Watch {vid['title']} and more videos on VibeStream"
                )
                
                db.session.add(video)
            
            db.session.commit()
            print(f"✅ {len(sample_videos)} sample videos created successfully")
        else:
            print("👉 Videos already exist, skipping sample video creation")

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
        if Setting.query.count() == 0:
            for setting in default_settings:
                db_setting = Setting(
                    key=setting["key"],
                    value=setting["value"]
                )
                db.session.add(db_setting)
            
            db.session.commit()
            print(f"✅ {len(default_settings)} default settings created successfully")
        else:
            print("👉 Settings already exist, skipping creation")

def create_monetization():
    """Create sample monetization links and settings"""
    monetization_links = [
        {
            "name": "Primary Link",
            "base_url": "https://example.com/affiliate",
            "affiliate_id": "vibestream",
            "utm_source": "vibestream",
            "utm_medium": "website",
            "utm_campaign": "primary"
        },
        {
            "name": "Secondary Link",
            "base_url": "https://example2.com/partner",
            "affiliate_id": "vibestream-secondary",
            "utm_source": "vibestream",
            "utm_medium": "video",
            "utm_campaign": "secondary"
        }
    ]
    
    geo_targeting = [
        {"country_code": "US", "link_name": "Primary Link", "priority": 100},
        {"country_code": "GB", "link_name": "Secondary Link", "priority": 90},
        {"country_code": "CA", "link_name": "Primary Link", "priority": 80}
    ]
    
    with app.app_context():
        # Create monetization links
        if MonetizationLink.query.count() == 0:
            for link in monetization_links:
                mon_link = MonetizationLink(
                    name=link["name"],
                    base_url=link["base_url"],
                    affiliate_id=link["affiliate_id"],
                    utm_source=link["utm_source"],
                    utm_medium=link["utm_medium"],
                    utm_campaign=link["utm_campaign"],
                    is_active=True,
                    created_at=datetime.utcnow()
                )
                db.session.add(mon_link)
            
            db.session.commit()
            print(f"✅ {len(monetization_links)} monetization links created successfully")
        else:
            print("👉 Monetization links already exist, skipping creation")
        
        # Create geo targeting rules
        if GeoTargeting.query.count() == 0:
            for geo in geo_targeting:
                link = MonetizationLink.query.filter_by(name=geo["link_name"]).first()
                if not link:
                    print(f"⚠️ Monetization link {geo['link_name']} not found, skipping geo targeting")
                    continue
                
                geo_target = GeoTargeting(
                    country_code=geo["country_code"],
                    link_id=link.id,
                    priority=geo["priority"],
                    is_active=True
                )
                db.session.add(geo_target)
            
            db.session.commit()
            print(f"✅ {len(geo_targeting)} geo targeting rules created successfully")
        else:
            print("👉 Geo targeting rules already exist, skipping creation")
        
        # Apply monetization to videos
        if VideoMonetization.query.count() == 0:
            videos = Video.query.all()
            primary_link = MonetizationLink.query.filter_by(name="Primary Link").first()
            secondary_link = MonetizationLink.query.filter_by(name="Secondary Link").first()
            
            if primary_link and secondary_link:
                for video in videos:
                    video_mon = VideoMonetization(
                        video_id=video.id,
                        monetization_type=random.choice(["default", "ads", "links", "both"]),
                        ad_frequency=random.choice([15, 30, 45, 60]),
                        primary_link_id=primary_link.id,
                        secondary_link_id=secondary_link.id,
                        is_active=True
                    )
                    db.session.add(video_mon)
                
                db.session.commit()
                print(f"✅ {len(videos)} video monetization settings created successfully")
            else:
                print("⚠️ Monetization links not found, skipping video monetization")
        else:
            print("👉 Video monetization settings already exist, skipping creation")

def initialize_database():
    """Run all database initialization functions"""
    print("🚀 Initializing database...")
    create_tables()
    create_admin()
    create_categories()
    create_sample_videos()
    create_settings()
    create_monetization()
    print("✅ Database initialization complete!")

if __name__ == "__main__":
    initialize_database()