"""
Utility functions for the application
"""
import re
import unicodedata
from flask import request
from datetime import datetime

from backend.app import db
from backend.models.monetization import MonetizationLink, GeoTargeting
from backend.models.setting import Setting


def get_client_ip():
    """Get client IP address from request"""
    if 'X-Forwarded-For' in request.headers:
        ip = request.headers['X-Forwarded-For'].split(',')[0].strip()
    else:
        ip = request.remote_addr
    return ip


def get_country_from_ip(ip_address):
    """Get country code from IP address using a geo-IP service"""
    # Basic geocoding - a real implementation would use a geo-IP database or API
    if not ip_address:
        return None
        
    country_map = {
        '127.0.0.1': 'US',
        'localhost': 'US',
    }
    
    # Use a simple mapping for common IPs, return US as default
    return country_map.get(ip_address, 'US')


def initialize_monetization_links():
    """Initialize default monetization links"""
    if MonetizationLink.query.count() == 0:
        # Create a few sample monetization links
        links = [
            {
                'name': 'LiveJasmin',
                'base_url': 'https://www.livejasmin.com/en/',
                'affiliate_id': 'sample-affiliate-id',
                'tracking_params': '{"utm_source": "vibestream", "utm_medium": "referral"}'
            },
            {
                'name': 'Streamate',
                'base_url': 'https://www.streamate.com/',
                'affiliate_id': 'sample-affiliate-id',
                'tracking_params': '{"utm_source": "vibestream", "utm_medium": "referral"}'
            },
            {
                'name': 'Stripchat',
                'base_url': 'https://www.stripchat.com/',
                'affiliate_id': 'sample-affiliate-id',
                'tracking_params': '{"utm_source": "vibestream", "utm_medium": "referral"}'
            }
        ]
        
        for link_data in links:
            link = MonetizationLink(**link_data)
            db.session.add(link)
        
        db.session.commit()


def initialize_geo_targeting():
    """Initialize default geographic targeting rules"""
    if GeoTargeting.query.count() == 0 and MonetizationLink.query.count() > 0:
        links = MonetizationLink.query.all()
        if not links:
            return
            
        # Create some sample targeting rules
        rules = [
            {'country_code': 'US', 'link_id': links[0].id, 'priority': 100},
            {'country_code': 'CA', 'link_id': links[0].id, 'priority': 90},
            {'country_code': 'GB', 'link_id': links[1].id, 'priority': 80},
            {'country_code': 'AU', 'link_id': links[1].id, 'priority': 70},
            {'country_code': 'DE', 'link_id': links[2].id, 'priority': 60},
            {'country_code': 'FR', 'link_id': links[2].id, 'priority': 50},
        ]
        
        for rule_data in rules:
            rule = GeoTargeting(**rule_data)
            db.session.add(rule)
        
        db.session.commit()


def generate_seo_content_for_videos():
    """Generate SEO-optimized titles and descriptions for existing videos"""
    from backend.models.video import Video
    
    # Get videos without SEO content
    videos = Video.query.filter(
        (Video.seo_title == None) | 
        (Video.seo_title == '') | 
        (Video.seo_description == None) | 
        (Video.seo_description == '')
    ).all()
    
    for video in videos:
        video.generate_seo_content()
    
    if videos:
        db.session.commit()


def slugify(text):
    """Convert text to URL-friendly slug"""
    # First, normalize the text (remove accents, convert to lowercase, etc.)
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')
    text = text.lower()
    
    # Replace non-alphanumeric characters with hyphens
    text = re.sub(r'[^a-z0-9]+', '-', text)
    
    # Remove leading/trailing hyphens
    text = text.strip('-')
    
    # Ensure the slug isn't empty
    if not text:
        text = 'video'
    
    return text


def initialize_settings():
    """Initialize default settings"""
    # Create default settings if they don't exist
    defaults = {
        'site_name': ('VibeStream', 'Name of the site'),
        'site_description': ('Adult Content Aggregation Platform', 'Site description for SEO'),
        'videos_per_page': ('24', 'Number of videos to show per page'),
        'enable_monetization': ('true', 'Enable monetization features'),
        'enable_trending': ('true', 'Enable trending videos section'),
        'auto_fetch_videos': ('true', 'Automatically fetch new videos periodically'),
        'fetch_interval_hours': ('24', 'How often to fetch new videos (in hours)'),
        'last_fetch_time': (datetime.utcnow().isoformat(), 'Last time videos were fetched'),
    }
    
    for key, (value, description) in defaults.items():
        if Setting.get(key) is None:
            Setting.set(key, value, description)


def initialize_categories():
    """Initialize categories from config defaults"""
    from backend.models.category import Category
    from backend.core.config import Config
    
    # Check if we have categories
    if Category.query.count() == 0:
        # Create default categories
        for category_name in Config.DEFAULT_CATEGORIES:
            # Create slug
            slug = slugify(category_name)
            
            category = Category(
                name=category_name,
                slug=slug,
                is_active=True
            )
            db.session.add(category)
        
        db.session.commit()