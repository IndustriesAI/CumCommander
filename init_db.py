"""
VibeStream - Database Initialization Script
This script populates the database with initial categories and settings
"""
import os
import json
from app import app
from models import db, Category, Setting, MonetizationLink, GeoTargeting
from utils import slugify

# Default categories to add
DEFAULT_CATEGORIES = [
    {"name": "Amateur", "description": "Real people, real passion."},
    {"name": "Asian", "description": "Videos featuring Asian performers."},
    {"name": "Blonde", "description": "Videos featuring blonde performers."},
    {"name": "Brunette", "description": "Videos featuring brunette performers."},
    {"name": "Ebony", "description": "Videos featuring Ebony performers."},
    {"name": "Latina", "description": "Videos featuring Latina performers."},
    {"name": "Lesbian", "description": "Videos featuring lesbian content."},
    {"name": "MILF", "description": "Mature performers that you know and love."},
    {"name": "Teen", "description": "Young adult performers (18+)."},
    {"name": "Anal", "description": "Videos featuring anal content."},
]

# Default monetization links
DEFAULT_MONETIZATION_LINKS = [
    {
        "name": "Premium Site 1",
        "base_url": "https://example1.com/join",
        "affiliate_id": "aff123",
        "tracking_params": json.dumps({
            "utm_source": "vibestream",
            "utm_medium": "video",
            "utm_campaign": "v1"
        })
    },
    {
        "name": "Premium Site 2",
        "base_url": "https://example2.com/signup",
        "affiliate_id": "vs456",
        "tracking_params": json.dumps({
            "src": "vs",
            "promo": "main"
        })
    },
    {
        "name": "Dating Site",
        "base_url": "https://datingexample.com/register",
        "affiliate_id": "dating789",
        "tracking_params": json.dumps({
            "utm_source": "vibestream",
            "utm_medium": "banner",
            "utm_campaign": "dating"
        })
    }
]

# Default geo targeting rules
DEFAULT_GEO_TARGETING = [
    {"country_code": "US", "link_name": "Premium Site 1", "priority": 10},
    {"country_code": "GB", "link_name": "Premium Site 1", "priority": 9},
    {"country_code": "CA", "link_name": "Premium Site 1", "priority": 8},
    {"country_code": "AU", "link_name": "Premium Site 1", "priority": 7},
    {"country_code": "DE", "link_name": "Premium Site 2", "priority": 10},
    {"country_code": "FR", "link_name": "Premium Site 2", "priority": 9},
    {"country_code": "IT", "link_name": "Premium Site 2", "priority": 8},
    {"country_code": "ES", "link_name": "Premium Site 2", "priority": 7}
]

def initialize_categories():
    """Initialize default categories if they don't exist"""
    with app.app_context():
        existing_count = Category.query.count()
        if existing_count > 0:
            print(f"Database already has {existing_count} categories. Skipping initialization.")
            return
        
        for category_data in DEFAULT_CATEGORIES:
            category = Category(
                name=category_data["name"],
                description=category_data["description"],
                slug=slugify(category_data["name"]),
                is_active=True
            )
            db.session.add(category)
        
        db.session.commit()
        print(f"Added {len(DEFAULT_CATEGORIES)} default categories.")

def initialize_monetization_links():
    """Initialize default monetization links if they don't exist"""
    with app.app_context():
        existing_count = MonetizationLink.query.count()
        if existing_count > 0:
            print(f"Database already has {existing_count} monetization links. Skipping initialization.")
            return
        
        for link_data in DEFAULT_MONETIZATION_LINKS:
            link = MonetizationLink(
                name=link_data["name"],
                base_url=link_data["base_url"],
                affiliate_id=link_data["affiliate_id"],
                tracking_params=link_data["tracking_params"],
                is_active=True
            )
            db.session.add(link)
        
        db.session.commit()
        print(f"Added {len(DEFAULT_MONETIZATION_LINKS)} default monetization links.")

def initialize_geo_targeting():
    """Initialize default geo targeting rules if they don't exist"""
    with app.app_context():
        existing_count = GeoTargeting.query.count()
        if existing_count > 0:
            print(f"Database already has {existing_count} geo targeting rules. Skipping initialization.")
            return
        
        # Get all monetization links by name
        links = {link.name: link for link in MonetizationLink.query.all()}
        
        for geo_data in DEFAULT_GEO_TARGETING:
            if geo_data["link_name"] in links:
                geo = GeoTargeting(
                    country_code=geo_data["country_code"],
                    link_id=links[geo_data["link_name"]].id,
                    priority=geo_data["priority"],
                    is_active=True
                )
                db.session.add(geo)
            else:
                print(f"Warning: Monetization link '{geo_data['link_name']}' not found for geo targeting.")
        
        db.session.commit()
        print(f"Added {len(DEFAULT_GEO_TARGETING)} default geo targeting rules.")

def initialize_settings():
    """Initialize default settings if they don't exist"""
    with app.app_context():
        settings = [
            {
                "key": "site_name",
                "value": "VibeStream",
                "description": "Name of the website"
            },
            {
                "key": "site_description",
                "value": "Discover and watch high-quality videos",
                "description": "Meta description for the website"
            },
            {
                "key": "videos_per_page",
                "value": "24",
                "description": "Number of videos to display per page"
            },
            {
                "key": "trending_threshold",
                "value": "1000",
                "description": "Minimum view count for a video to be considered trending"
            },
            {
                "key": "fetch_interval_hours",
                "value": "12",
                "description": "How often to fetch new videos in hours"
            }
        ]
        
        for setting_data in settings:
            existing = Setting.query.filter_by(key=setting_data["key"]).first()
            if not existing:
                setting = Setting(
                    key=setting_data["key"],
                    value=setting_data["value"],
                    description=setting_data["description"]
                )
                db.session.add(setting)
        
        db.session.commit()
        print("Settings initialized.")

if __name__ == "__main__":
    # Create all tables if they don't exist
    with app.app_context():
        db.create_all()
    
    # Initialize data
    initialize_categories()
    initialize_monetization_links()
    initialize_geo_targeting()
    initialize_settings()
    
    print("Database initialization complete.")