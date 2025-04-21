import os
import time
import json
import random
import logging
import requests
from datetime import datetime
from urllib.parse import urljoin, quote
from flask import request
from config import Config
from app import db
from models import Video, ProcessingQueue, Setting, Category

logger = logging.getLogger(__name__)

def get_client_ip():
    """Get client IP address from request"""
    if request.headers.get('X-Forwarded-For'):
        # If behind a proxy, get the real IP
        ip = request.headers.get('X-Forwarded-For').split(',')[0].strip()
    else:
        ip = request.remote_addr or '127.0.0.1'
    return ip

def get_country_from_ip(ip_address):
    """Get country code from IP address using a geo-IP service"""
    # Skip for localhost/private IPs
    if ip_address in ('127.0.0.1', 'localhost') or ip_address.startswith('192.168.') or ip_address.startswith('10.'):
        return 'US'  # Default to US for local development
        
    try:
        # Use free IP API
        response = requests.get(f"https://ipapi.co/{ip_address}/json/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data.get('country_code', 'XX')
    except Exception as e:
        logger.error(f"Error getting country from IP: {str(e)}")
        
    return 'XX'  # Unknown country code

def initialize_monetization_links():
    """Initialize default monetization links"""
    from app import db
    from models import MonetizationLink
    
    # Check if links already exist
    if MonetizationLink.query.count() > 0:
        logger.info("Monetization links already exist, skipping initialization.")
        return
    
    logger.info("Initializing monetization links...")
    
    # Create default monetization links
    default_links = [
        {
            'name': 'Adult Affiliate Network',
            'base_url': 'https://track.adultsiteaffiliate.com/AFFILIATE_ID/click',
            'affiliate_id': 'demo123',
            'tracking_params': json.dumps({
                'offer_id': 'default',
                'source': 'vibestream'
            })
        },
        {
            'name': 'Live Cam Affiliate',
            'base_url': 'https://livecamtracker.com/click',
            'affiliate_id': 'demo456',
            'tracking_params': json.dumps({
                'program': 'livecam',
                'source': 'vibestream'
            })
        },
        {
            'name': 'Dating Affiliate Network',
            'base_url': 'https://datinglead.com/go',
            'affiliate_id': 'demo789',
            'tracking_params': json.dumps({
                'program': 'dating',
                'source': 'vibestream'
            })
        }
    ]
    
    for link_data in default_links:
        link = MonetizationLink(
            name=link_data['name'],
            base_url=link_data['base_url'],
            affiliate_id=link_data['affiliate_id'],
            is_active=True
        )
        link.tracking_params = link_data['tracking_params']
        db.session.add(link)
    
    db.session.commit()
    logger.info(f"Created {len(default_links)} default monetization links.")

def initialize_geo_targeting():
    """Initialize default geographic targeting rules"""
    from app import db
    from models import GeoTargeting, MonetizationLink
    
    # Check if rules already exist
    if GeoTargeting.query.count() > 0:
        logger.info("Geo-targeting rules already exist, skipping initialization.")
        return
    
    # Get links
    links = MonetizationLink.query.all()
    if not links:
        logger.info("No monetization links found, skipping geo-targeting initialization.")
        return
    
    logger.info("Initializing geo-targeting rules...")
    
    # Create default rules for major countries
    countries = [
        ('US', 10),  # United States
        ('GB', 9),   # United Kingdom
        ('CA', 8),   # Canada
        ('AU', 7),   # Australia
        ('DE', 6),   # Germany
        ('FR', 5),   # France
        ('IT', 4),   # Italy
        ('ES', 3),   # Spain
        ('IN', 2),   # India
        ('BR', 1)    # Brazil
    ]
    
    # Distribute countries across available links
    link_count = len(links)
    
    for i, (country_code, priority) in enumerate(countries):
        link = links[i % link_count]  # Cycle through links
        
        rule = GeoTargeting(
            country_code=country_code,
            link_id=link.id,
            priority=priority,
            is_active=True
        )
        
        db.session.add(rule)
    
    db.session.commit()
    logger.info(f"Created {len(countries)} default geo-targeting rules.")

def generate_seo_content_for_videos():
    """Generate SEO-optimized titles and descriptions for existing videos"""
    from app import db
    from models import Video
    from sqlalchemy.exc import ProgrammingError, OperationalError
    
    try:
        # Try to get videos that need SEO content
        try:
            videos = Video.query.filter(
                (Video.seo_title == None) | (Video.seo_description == None)
            ).all()
        except (ProgrammingError, OperationalError) as e:
            # If the columns don't exist yet, skip this step
            logger.warning("SEO columns may not exist yet. Skipping SEO content generation.")
            return
        
        if not videos:
            logger.info("No videos need SEO content generation.")
            return
        
        logger.info(f"Generating SEO content for {len(videos)} videos...")
        
        for video in videos:
            # Check if the video model has the necessary attributes
            if hasattr(video, 'generate_seo_content'):
                video.generate_seo_content()
        
        db.session.commit()
        logger.info("SEO content generation complete.")
    except Exception as e:
        logger.error(f"Error generating SEO content: {str(e)}")
        # Roll back any pending changes
        db.session.rollback()

class RedTubeAPI:
    """Class for interacting with the RedTube API"""
    
    @staticmethod
    def search_videos(category=None, tags=None, page=1, count=20):
        """Search for videos on RedTube"""
        try:
            params = {
                "output": "json",
                "page": page,
                "count": count,
            }
            
            if category:
                params["category"] = category
                
            if tags:
                if isinstance(tags, list):
                    params["tags[]"] = tags
                else:
                    params["tags[]"] = [tags]
            
            url = urljoin(Config.REDTUBE_BASE_URL, "/")
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get("videos", [])
        except Exception as e:
            logger.error(f"Error searching RedTube videos: {str(e)}")
            return []
    
    @staticmethod
    def get_video_details(video_id):
        """Get detailed information for a specific video"""
        try:
            params = {
                "output": "json",
                "id": video_id,
            }
            
            url = urljoin(Config.REDTUBE_BASE_URL, "/")
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get("video", {})
        except Exception as e:
            logger.error(f"Error getting RedTube video details: {str(e)}")
            return {}
    
    @staticmethod
    def get_categories():
        """Get available categories"""
        try:
            params = {
                "output": "json",
                "data": "redtube.Categories.getCategoriesList",
            }
            
            url = urljoin(Config.REDTUBE_BASE_URL, "/")
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get("categories", [])
        except Exception as e:
            logger.error(f"Error getting RedTube categories: {str(e)}")
            return []
    
    @staticmethod
    def get_tags():
        """Get popular tags"""
        try:
            params = {
                "output": "json",
                "data": "redtube.Tags.getTagList",
            }
            
            url = urljoin(Config.REDTUBE_BASE_URL, "/")
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get("tags", [])
        except Exception as e:
            logger.error(f"Error getting RedTube tags: {str(e)}")
            return []

class StreamTapeAPI:
    """Class for interacting with the StreamTape API"""
    
    @staticmethod
    def upload_video(video_url, name=None):
        """Upload a video to StreamTape from a URL"""
        try:
            # First, get an upload link
            upload_url = urljoin(Config.STREAMTAPE_BASE_URL, "/file/ul")
            params = {
                "login": Config.STREAMTAPE_API_LOGIN,
                "key": Config.STREAMTAPE_API_KEY,
            }
            
            if name:
                params["name"] = name
                
            response = requests.get(upload_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            if data.get("status") != 200:
                logger.error(f"Failed to get StreamTape upload URL: {data.get('msg')}")
                return None
            
            # Now upload the video from remote URL
            upload_data = data.get("result", {})
            upload_url = upload_data.get("url")
            
            if not upload_url:
                logger.error("No upload URL provided by StreamTape")
                return None
            
            remote_upload_url = urljoin(Config.STREAMTAPE_BASE_URL, "/remotedl/add")
            remote_params = {
                "login": Config.STREAMTAPE_API_LOGIN,
                "key": Config.STREAMTAPE_API_KEY,
                "url": video_url,
            }
            
            remote_response = requests.get(remote_upload_url, params=remote_params)
            remote_response.raise_for_status()
            
            remote_data = remote_response.json()
            if remote_data.get("status") != 200:
                logger.error(f"Failed to initiate remote upload: {remote_data.get('msg')}")
                return None
            
            # Return the upload result
            return remote_data.get("result", {})
        except Exception as e:
            logger.error(f"Error uploading video to StreamTape: {str(e)}")
            return None
    
    @staticmethod
    def get_upload_status(id):
        """Check the status of a remote upload"""
        try:
            url = urljoin(Config.STREAMTAPE_BASE_URL, "/remotedl/status")
            params = {
                "login": Config.STREAMTAPE_API_LOGIN,
                "key": Config.STREAMTAPE_API_KEY,
                "id": id,
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            if data.get("status") != 200:
                logger.error(f"Failed to get upload status: {data.get('msg')}")
                return None
            
            return data.get("result", {})
        except Exception as e:
            logger.error(f"Error checking upload status: {str(e)}")
            return None
    
    @staticmethod
    def get_video_details(file_id):
        """Get details for a specific video"""
        try:
            url = urljoin(Config.STREAMTAPE_BASE_URL, "/file/info")
            params = {
                "login": Config.STREAMTAPE_API_LOGIN,
                "key": Config.STREAMTAPE_API_KEY,
                "file": file_id,
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            if data.get("status") != 200:
                logger.error(f"Failed to get video details: {data.get('msg')}")
                return None
            
            return data.get("result", {})
        except Exception as e:
            logger.error(f"Error getting video details: {str(e)}")
            return None
    
    @staticmethod
    def get_embed_code(file_id):
        """Get the embed code for a video"""
        try:
            url = urljoin(Config.STREAMTAPE_BASE_URL, "/file/gete")
            params = {
                "login": Config.STREAMTAPE_API_LOGIN,
                "key": Config.STREAMTAPE_API_KEY,
                "file": file_id,
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            if data.get("status") != 200:
                logger.error(f"Failed to get embed code: {data.get('msg')}")
                return None
            
            return data.get("result", {}).get("embed")
        except Exception as e:
            logger.error(f"Error getting embed code: {str(e)}")
            return None

def slugify(text):
    """Convert text to URL-friendly slug"""
    # Replace non-alphanumeric characters with hyphens
    import re
    text = re.sub(r'[^\w\s-]', '', text.lower())
    # Replace whitespace with hyphens
    text = re.sub(r'[\s_-]+', '-', text)
    # Remove leading/trailing hyphens
    text = text.strip('-')
    return text

def process_video_queue():
    """Process the video queue for uploading to StreamTape"""
    logger.info("Processing video queue...")
    
    # Get pending queue items
    queue_items = ProcessingQueue.query.filter_by(status='pending').order_by(
        ProcessingQueue.created_at).limit(Config.MAX_VIDEOS_PER_RUN).all()
    
    if not queue_items:
        logger.info("No pending videos in queue.")
        return
    
    logger.info(f"Found {len(queue_items)} videos to process")
    
    for item in queue_items:
        try:
            # Update status to processing
            item.status = 'processing'
            item.attempts += 1
            item.updated_at = datetime.utcnow()
            db.session.commit()
            
            # Get video details from source platform
            if item.source_platform == 'redtube':
                video_details = RedTubeAPI.get_video_details(item.source_id)
                
                if not video_details:
                    logger.error(f"Failed to get video details for {item.source_id}")
                    item.status = 'failed'
                    item.error = "Failed to get video details"
                    db.session.commit()
                    continue
                
                video_url = video_details.get('video_url')
                if not video_url:
                    logger.error(f"No video URL found for {item.source_id}")
                    item.status = 'failed'
                    item.error = "No video URL found"
                    db.session.commit()
                    continue
                
                # Upload to StreamTape
                upload_result = StreamTapeAPI.upload_video(
                    video_url,
                    name=video_details.get('title', f"Video {item.source_id}")
                )
                
                if not upload_result:
                    logger.error(f"Failed to upload video {item.source_id} to StreamTape")
                    item.status = 'failed'
                    item.error = "Failed to upload to StreamTape"
                    db.session.commit()
                    continue
                
                # Wait for upload to complete
                upload_id = upload_result.get('id')
                if not upload_id:
                    logger.error(f"No upload ID received for {item.source_id}")
                    item.status = 'failed'
                    item.error = "No upload ID received"
                    db.session.commit()
                    continue
                
                # Check upload status (in a real app, this would be handled asynchronously)
                max_checks = 10
                for i in range(max_checks):
                    time.sleep(Config.REQUEST_DELAY * 2)  # Wait longer for upload processing
                    
                    status = StreamTapeAPI.get_upload_status(upload_id)
                    if not status:
                        continue
                    
                    # Check if upload is complete
                    status_data = status.get(upload_id, {})
                    if status_data.get('status') == 'finished':
                        file_id = status_data.get('filecode')
                        if file_id:
                            # Get video details from StreamTape
                            st_details = StreamTapeAPI.get_video_details(file_id)
                            
                            if st_details:
                                # Get embed code
                                embed_code = StreamTapeAPI.get_embed_code(file_id)
                                
                                # Create video record
                                video = Video(
                                    source_id=item.source_id,
                                    source_platform=item.source_platform,
                                    title=video_details.get('title', f"Video {item.source_id}"),
                                    duration=int(video_details.get('duration', 0)),
                                    source_url=video_url,
                                    thumbnail_url=video_details.get('thumb'),
                                    streamtape_url=st_details.get('url'),
                                    streamtape_id=file_id,
                                    embed_code=embed_code,
                                    processed_at=datetime.utcnow()
                                )
                                
                                # Set category
                                categories = video_details.get('categories', [])
                                if categories:
                                    category_name = categories[0].get('category_name')
                                    if category_name:
                                        category = Category.query.filter_by(name=category_name).first()
                                        if not category:
                                            # Create category if it doesn't exist
                                            category = Category(
                                                name=category_name,
                                                slug=slugify(category_name)
                                            )
                                            db.session.add(category)
                                            db.session.commit()
                                        
                                        video.category_id = category.id
                                
                                # Set tags
                                tags = video_details.get('tags', [])
                                tag_names = [tag.get('tag_name') for tag in tags if tag.get('tag_name')]
                                video.set_tags(tag_names)
                                
                                db.session.add(video)
                                
                                # Mark queue item as completed
                                item.status = 'completed'
                                db.session.commit()
                                
                                logger.info(f"Successfully processed video {item.source_id}")
                                break
                    
                    # If we reach max checks and still not complete, mark as failed
                    if i == max_checks - 1:
                        item.status = 'failed'
                        item.error = "Upload timeout"
                        db.session.commit()
                        logger.error(f"Upload timeout for {item.source_id}")
                
            else:
                logger.error(f"Unsupported source platform: {item.source_platform}")
                item.status = 'failed'
                item.error = f"Unsupported source platform: {item.source_platform}"
                db.session.commit()
                continue
                
        except Exception as e:
            logger.error(f"Error processing queue item {item.id}: {str(e)}")
            item.status = 'failed'
            item.error = str(e)
            db.session.commit()
        
        # Respect API rate limits
        time.sleep(Config.REQUEST_DELAY)
    
    logger.info("Finished processing video queue")

def fetch_new_videos():
    """Fetch new videos from RedTube and add them to the queue"""
    logger.info("Fetching new videos...")
    
    # Get random category
    categories = Config.DEFAULT_CATEGORIES
    category = random.choice(categories)
    
    # Search for videos
    videos = RedTubeAPI.search_videos(category=category, count=20)
    
    added_count = 0
    for video in videos:
        video_id = video.get('video_id')
        if not video_id:
            continue
        
        # Check if video already exists or is in queue
        existing_video = Video.query.filter_by(source_id=video_id, source_platform='redtube').first()
        if existing_video:
            continue
        
        existing_queue = ProcessingQueue.query.filter_by(source_id=video_id, source_platform='redtube').first()
        if existing_queue:
            continue
        
        # Add to queue
        queue_item = ProcessingQueue(
            source_id=video_id,
            source_platform='redtube',
            source_url=video.get('url'),
            status='pending'
        )
        db.session.add(queue_item)
        added_count += 1
    
    db.session.commit()
    logger.info(f"Added {added_count} videos to queue")

def initialize_categories():
    """Initialize categories from RedTube API"""
    logger.info("Initializing categories...")
    
    # Fetch categories from RedTube
    categories = RedTubeAPI.get_categories()
    
    added_count = 0
    for cat in categories:
        category_name = cat.get('category')
        if not category_name:
            continue
        
        # Check if category already exists
        existing = Category.query.filter_by(name=category_name).first()
        if existing:
            continue
        
        # Add category
        category = Category(
            name=category_name,
            slug=slugify(category_name)
        )
        db.session.add(category)
        added_count += 1
    
    # Add default categories if they don't exist
    for cat_name in Config.DEFAULT_CATEGORIES:
        slug = slugify(cat_name)
        # Check by both name and slug to avoid duplicates
        existing = Category.query.filter((Category.name == cat_name) | (Category.slug == slug)).first()
        if not existing:
            category = Category(
                name=cat_name,
                slug=slug,
                is_active=True
            )
            db.session.add(category)
            added_count += 1
    
    db.session.commit()
    logger.info(f"Added {added_count} categories")

def initialize_settings():
    """Initialize default settings"""
    logger.info("Initializing settings...")
    
    default_settings = {
        'site_name': 'VibeStream',
        'site_description': 'Video content aggregation platform',
        'videos_per_page': '20',
        'auto_fetch_enabled': 'true',
        'auto_process_enabled': 'true',
        'monetization_enabled': 'true',
        'popular_categories': json.dumps(Config.DEFAULT_CATEGORIES[:5])
    }
    
    for key, value in default_settings.items():
        setting = Setting.query.filter_by(key=key).first()
        if not setting:
            setting = Setting(key=key, value=value)
            db.session.add(setting)
    
    db.session.commit()
    logger.info("Settings initialized")
