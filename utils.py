import logging
import json
import uuid
import time
import requests
from flask import request
from datetime import datetime
from models import db, Video, Category, ProcessingQueue, Setting, MonetizationLink, GeoTargeting

logger = logging.getLogger(__name__)

def get_client_ip():
    """Get client IP address from request"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    return request.remote_addr

def get_country_from_ip(ip_address):
    """Get country code from IP address using a geo-IP service"""
    # This would normally call a geo-IP service
    # For demo purposes, return a default country code
    return "US"

def initialize_monetization_links():
    """Initialize default monetization links"""
    # Check if we already have links
    if MonetizationLink.query.count() > 0:
        return
    
    # Create some default monetization links
    default_links = [
        {
            'name': 'Adult Site 1',
            'base_url': 'https://example.com/redirect?ref=AFFILIATE_ID',
            'affiliate_id': 'demo1',
            'tracking_params': {
                'utm_source': 'vibestream',
                'utm_medium': 'referral'
            }
        },
        {
            'name': 'Adult Site 2',
            'base_url': 'https://example2.com/join?ref=AFFILIATE_ID',
            'affiliate_id': 'demo2',
            'tracking_params': {
                'utm_source': 'vibestream',
                'utm_medium': 'referral'
            }
        }
    ]
    
    for link_data in default_links:
        link = MonetizationLink(
            name=link_data['name'],
            base_url=link_data['base_url'],
            affiliate_id=link_data['affiliate_id'],
            is_active=True
        )
        link.set_tracking_params(link_data['tracking_params'])
        db.session.add(link)
    
    db.session.commit()
    logger.info(f"Initialized {len(default_links)} default monetization links")

def initialize_geo_targeting():
    """Initialize default geographic targeting rules"""
    # Check if we already have geo targeting rules
    if GeoTargeting.query.count() > 0:
        return
    
    # Get first monetization link
    link = MonetizationLink.query.first()
    if not link:
        return
    
    # Create some default geo targeting rules
    default_rules = [
        {'country_code': 'US', 'priority': 100},
        {'country_code': 'CA', 'priority': 90},
        {'country_code': 'GB', 'priority': 80},
        {'country_code': 'AU', 'priority': 70}
    ]
    
    for rule_data in default_rules:
        rule = GeoTargeting(
            country_code=rule_data['country_code'],
            link_id=link.id,
            priority=rule_data['priority'],
            is_active=True
        )
        db.session.add(rule)
    
    db.session.commit()
    logger.info(f"Initialized {len(default_rules)} default geo-targeting rules")

def generate_seo_content_for_videos():
    """Generate SEO-optimized titles and descriptions for existing videos"""
    videos = Video.query.filter(
        (Video.seo_title.is_(None)) | (Video.seo_description.is_(None))
    ).all()
    
    count = 0
    for video in videos:
        video.generate_seo_content()
        count += 1
    
    if count > 0:
        db.session.commit()
        logger.info(f"Generated SEO content for {count} videos")

class RedTubeAPI:
    """Class for interacting with the RedTube API"""
    
    @staticmethod
    def search_videos(category=None, tags=None, page=1, count=20):
        """Search for videos on RedTube"""
        from config import Config
        import requests
        
        logger.info(f"Searching RedTube videos: category={category}, page={page}, count={count}")
        
        # Build API URL
        api_url = f"{Config.REDTUBE_BASE_URL}/?data=redtube.Videos.searchVideos"
        
        # Build parameters
        params = {
            'output': 'json',
            'thumbsize': 'medium',
            'page': page,
            'count': count
        }
        
        if category:
            params['category'] = category
            
        if tags:
            if isinstance(tags, list):
                params['tags[]'] = tags
            else:
                params['tags[]'] = [tags]
        
        try:
            # Make API request
            response = requests.get(api_url, params=params, timeout=10)
            response.raise_for_status()  # Raise exception for 4XX/5XX responses
            
            data = response.json()
            
            # Check if videos exist in response
            if not data or 'videos' not in data:
                logger.error(f"No videos found in API response for category {category}")
                return {'videos': [], 'count': 0, 'page': page, 'total_pages': 0}
            
            # Process videos
            videos = []
            for video_data in data['videos']:
                video = video_data.get('video', {})
                if not video:
                    continue
                
                # Extract relevant data
                videos.append({
                    'id': video.get('video_id', ''),
                    'title': video.get('title', ''),
                    'duration': int(video.get('duration', '0')),
                    'url': video.get('url', ''),
                    'thumbnail': video.get('thumb', ''),
                    'category': video.get('category', ''),
                    'tags': video.get('tags', []),
                    'views': int(video.get('views', '0')),
                    'rating': float(video.get('rating', '0'))
                })
            
            return {
                'videos': videos,
                'count': len(videos),
                'page': page,
                'total_pages': data.get('count', 1) // count + 1  # Estimate total pages
            }
            
        except Exception as e:
            logger.exception(f"Error fetching videos from RedTube API: {e}")
            # Return empty result on error
            return {'videos': [], 'count': 0, 'page': page, 'total_pages': 0}
    
    @staticmethod
    def get_video_details(video_id):
        """Get detailed information for a specific video"""
        from config import Config
        import requests
        
        logger.info(f"Fetching video details for ID {video_id}")
        
        # Build API URL
        api_url = f"{Config.REDTUBE_BASE_URL}/?data=redtube.Videos.getVideoById"
        
        # Build parameters
        params = {
            'video_id': video_id,
            'output': 'json',
            'thumbsize': 'medium'
        }
        
        try:
            # Make API request
            response = requests.get(api_url, params=params, timeout=10)
            response.raise_for_status()  # Raise exception for 4XX/5XX responses
            
            data = response.json()
            
            # Check if video exists in response
            if not data or 'video' not in data:
                logger.error(f"Video {video_id} not found in API response")
                return None
            
            video = data['video']
            
            # Extract relevant data
            return {
                'id': video.get('video_id', ''),
                'title': video.get('title', ''),
                'duration': int(video.get('duration', '0')),
                'url': video.get('url', ''),
                'thumbnail': video.get('thumb', ''),
                'category': video.get('category', ''),
                'tags': video.get('tags', []),
                'views': int(video.get('views', '0')),
                'rating': float(video.get('rating', '0'))
            }
            
        except Exception as e:
            logger.exception(f"Error fetching video details from RedTube API: {e}")
            return None
    
    @staticmethod
    def get_categories():
        """Get available categories"""
        from config import Config
        import requests
        
        logger.info("Fetching categories from RedTube API")
        
        # Build API URL
        api_url = f"{Config.REDTUBE_BASE_URL}/?data=redtube.Categories.getCategoriesList"
        
        # Build parameters
        params = {
            'output': 'json'
        }
        
        try:
            # Make API request
            response = requests.get(api_url, params=params, timeout=10)
            response.raise_for_status()  # Raise exception for 4XX/5XX responses
            
            data = response.json()
            
            # Check if categories exist in response
            if not data or 'categories' not in data:
                logger.error("No categories found in API response")
                return Config.DEFAULT_CATEGORIES
            
            # Extract category names
            categories = []
            for category in data['categories']:
                if 'category' in category:
                    categories.append(category['category'].lower())
            
            if not categories:
                logger.warning("No categories found, using defaults")
                return Config.DEFAULT_CATEGORIES
                
            return categories
            
        except Exception as e:
            logger.exception(f"Error fetching categories from RedTube API: {e}")
            return Config.DEFAULT_CATEGORIES
    
    @staticmethod
    def get_tags():
        """Get popular tags"""
        from config import Config
        import requests
        
        logger.info("Fetching tags from RedTube API")
        
        # Build API URL
        api_url = f"{Config.REDTUBE_BASE_URL}/?data=redtube.Tags.getTagList"
        
        # Build parameters
        params = {
            'output': 'json'
        }
        
        try:
            # Make API request
            response = requests.get(api_url, params=params, timeout=10)
            response.raise_for_status()  # Raise exception for 4XX/5XX responses
            
            data = response.json()
            
            # Check if tags exist in response
            if not data or 'tags' not in data:
                logger.error("No tags found in API response")
                return ["amateur", "blonde", "brunette", "teen", "milf", "anal", "threesome"]
            
            # Extract tag names
            tags = []
            for tag in data['tags']:
                if 'tag' in tag and 'tag_name' in tag['tag']:
                    tags.append(tag['tag']['tag_name'].lower())
            
            if not tags:
                logger.warning("No tags found, using defaults")
                return ["amateur", "blonde", "brunette", "teen", "milf", "anal", "threesome"]
                
            return tags
            
        except Exception as e:
            logger.exception(f"Error fetching tags from RedTube API: {e}")
            return ["amateur", "blonde", "brunette", "teen", "milf", "anal", "threesome"]

class StreamTapeAPI:
    """Class for interacting with the StreamTape API"""
    
    @staticmethod
    def upload_video(video_url, name=None):
        """Upload a video to StreamTape from a URL"""
        from config import Config
        import requests
        
        logger.info(f"Uploading video to StreamTape: {video_url}")
        
        # Build API URL for remote upload
        api_url = f"{Config.STREAMTAPE_BASE_URL}/remotedl/add"
        
        # Set up parameters with authentication
        params = {
            'login': Config.STREAMTAPE_API_LOGIN,
            'key': Config.STREAMTAPE_API_KEY,
            'url': video_url
        }
        
        if name:
            params['name'] = name
        
        try:
            # Make API request
            response = requests.get(api_url, params=params, timeout=30)
            response.raise_for_status()  # Raise exception for 4XX/5XX responses
            
            data = response.json()
            
            # Check response status
            if not data or data.get('status') != 200:
                error_msg = data.get('msg', 'Unknown error') if data else 'Empty response'
                logger.error(f"StreamTape upload failed: {error_msg}")
                return None
            
            # Return the result
            return data
            
        except Exception as e:
            logger.exception(f"Error uploading video to StreamTape: {e}")
            return None
    
    @staticmethod
    def get_upload_status(id):
        """Check the status of a remote upload"""
        from config import Config
        import requests
        
        logger.info(f"Checking upload status for ID: {id}")
        
        # Build API URL
        api_url = f"{Config.STREAMTAPE_BASE_URL}/remotedl/status"
        
        # Set up parameters with authentication
        params = {
            'login': Config.STREAMTAPE_API_LOGIN,
            'key': Config.STREAMTAPE_API_KEY,
            'id': id
        }
        
        try:
            # Make API request
            response = requests.get(api_url, params=params, timeout=10)
            response.raise_for_status()  # Raise exception for 4XX/5XX responses
            
            data = response.json()
            
            # Check response status
            if not data or data.get('status') != 200:
                error_msg = data.get('msg', 'Unknown error') if data else 'Empty response'
                logger.error(f"StreamTape status check failed: {error_msg}")
                return None
            
            # Return the result
            return data
            
        except Exception as e:
            logger.exception(f"Error checking upload status on StreamTape: {e}")
            return None
    
    @staticmethod
    def get_video_details(file_id):
        """Get details for a specific video"""
        from config import Config
        import requests
        
        logger.info(f"Getting video details for file ID: {file_id}")
        
        # Build API URL
        api_url = f"{Config.STREAMTAPE_BASE_URL}/file/info"
        
        # Set up parameters with authentication
        params = {
            'login': Config.STREAMTAPE_API_LOGIN,
            'key': Config.STREAMTAPE_API_KEY,
            'file': file_id
        }
        
        try:
            # Make API request
            response = requests.get(api_url, params=params, timeout=10)
            response.raise_for_status()  # Raise exception for 4XX/5XX responses
            
            data = response.json()
            
            # Check response status
            if not data or data.get('status') != 200:
                error_msg = data.get('msg', 'Unknown error') if data else 'Empty response'
                logger.error(f"StreamTape file info failed: {error_msg}")
                return None
            
            # Return the result
            return data
            
        except Exception as e:
            logger.exception(f"Error getting video details from StreamTape: {e}")
            return None
    
    @staticmethod
    def get_embed_code(file_id):
        """Get the embed code for a video"""
        from config import Config
        
        logger.info(f"Generating embed code for file ID: {file_id}")
        
        # StreamTape doesn't have a specific API for embed codes
        # We can construct it based on their standard embed format
        embed = f'<iframe src="https://streamtape.com/e/{file_id}/" width="100%" height="100%" frameborder="0" allowfullscreen></iframe>'
        
        # Return in the same format as their API responses for consistency
        return {
            'status': 200,
            'msg': 'OK',
            'result': {
                'id': file_id,
                'embed': embed
            }
        }

def slugify(text):
    """Convert text to URL-friendly slug"""
    import re
    from urllib.parse import quote
    
    # Convert to lowercase
    text = text.lower()
    
    # Replace spaces with hyphens
    text = text.replace(' ', '-')
    
    # Remove non-word characters (everything except numbers and letters)
    text = re.sub(r'[^\w\s-]', '', text)
    
    # Remove multiple dashes
    text = re.sub(r'[-\s]+', '-', text)
    
    # URL encode
    return quote(text.strip('-'))

def process_video_queue():
    """Process the video queue for uploading to StreamTape"""
    # Get pending queue items
    queue_items = ProcessingQueue.query.filter_by(status='pending').limit(
        int(Setting.get('max_queue_process', '5'))
    ).all()
    
    logger.info(f"Processing {len(queue_items)} queue items")
    
    for item in queue_items:
        try:
            # Update status to processing
            item.status = 'processing'
            item.attempts += 1
            db.session.commit()
            
            # Check if video already exists
            existing_video = Video.query.filter_by(
                source_id=item.source_id,
                source_platform=item.source_platform
            ).first()
            
            if existing_video:
                logger.info(f"Video already exists: {item.source_id}")
                item.status = 'completed'
                db.session.commit()
                continue
            
            # Get video details from source platform
            video_details = None
            if item.source_platform == 'redtube':
                video_details = RedTubeAPI.get_video_details(item.source_id)
            
            if not video_details:
                logger.error(f"Failed to get video details: {item.source_id}")
                item.status = 'failed'
                item.error = "Failed to get video details from source platform"
                db.session.commit()
                continue
            
            # Upload to StreamTape
            upload_result = StreamTapeAPI.upload_video(
                item.source_url or video_details['url'],
                name=video_details['title']
            )
            
            if not upload_result or upload_result.get('status') != 200:
                logger.error(f"Failed to upload video: {item.source_id}")
                item.status = 'failed'
                item.error = "Failed to upload video to StreamTape"
                db.session.commit()
                continue
            
            # Get embed code
            embed_result = StreamTapeAPI.get_embed_code(upload_result['result']['id'])
            
            # Create video record
            category = Category.query.filter_by(
                name=video_details.get('category', '').capitalize()
            ).first()
            
            new_video = Video(
                source_id=item.source_id,
                source_platform=item.source_platform,
                title=video_details['title'],
                duration=video_details['duration'],
                source_url=video_details['url'],
                thumbnail_url=video_details['thumbnail'],
                streamtape_url=upload_result['result']['url'],
                streamtape_id=upload_result['result']['id'],
                embed_code=embed_result['result']['embed'] if embed_result and embed_result.get('status') == 200 else None,
                category_id=category.id if category else None,
                is_active=True,
                processed_at=datetime.utcnow()
            )
            
            # Set tags
            if 'tags' in video_details:
                new_video.set_tags(video_details['tags'])
            
            # Generate SEO content
            new_video.generate_seo_content()
            
            db.session.add(new_video)
            
            # Update queue item
            item.status = 'completed'
            db.session.commit()
            
            logger.info(f"Successfully processed video: {item.source_id}")
            
        except Exception as e:
            logger.exception(f"Error processing queue item {item.id}: {e}")
            item.status = 'failed'
            item.error = str(e)
            db.session.commit()
    
    return len(queue_items)

def fetch_new_videos():
    """Fetch new videos from RedTube and add them to the queue"""
    from config import Config
    
    # Get settings
    max_videos = int(Setting.get('max_videos_per_run', Config.MAX_VIDEOS_PER_RUN))
    
    # Get categories
    categories = Category.query.filter_by(is_active=True).all()
    category_names = [c.name.lower() for c in categories]
    
    # If no categories, use defaults
    if not category_names:
        category_names = Config.DEFAULT_CATEGORIES
    
    logger.info(f"Fetching new videos for categories: {category_names}")
    
    videos_added = 0
    
    # Process each category
    for category in category_names:
        if videos_added >= max_videos:
            break
        
        # Search videos
        search_result = RedTubeAPI.search_videos(
            category=category,
            page=1,
            count=max_videos - videos_added
        )
        
        if not search_result or 'videos' not in search_result:
            logger.error(f"Failed to search videos for category: {category}")
            continue
        
        # Add videos to queue
        for video_data in search_result['videos']:
            # Check if already in queue or database
            existing_queue = ProcessingQueue.query.filter_by(
                source_id=video_data['id'],
                source_platform='redtube'
            ).first()
            
            existing_video = Video.query.filter_by(
                source_id=video_data['id'],
                source_platform='redtube'
            ).first()
            
            if existing_queue or existing_video:
                logger.debug(f"Video already exists: {video_data['id']}")
                continue
            
            # Add to queue
            queue_item = ProcessingQueue(
                source_id=video_data['id'],
                source_platform='redtube',
                source_url=video_data['url']
            )
            
            db.session.add(queue_item)
            videos_added += 1
            
            # Respect API rate limits
            time.sleep(Config.REQUEST_DELAY)
    
    db.session.commit()
    logger.info(f"Added {videos_added} videos to the queue")
    
    return videos_added

def initialize_categories():
    """Initialize categories from RedTube API"""
    # Check if we already have categories
    if Category.query.count() > 0:
        return
    
    # Get categories from API
    api_categories = RedTubeAPI.get_categories()
    
    # Create categories
    for category_name in api_categories:
        category = Category(
            name=category_name.capitalize(),
            slug=slugify(category_name),
            is_active=True
        )
        db.session.add(category)
    
    db.session.commit()
    logger.info(f"Initialized {len(api_categories)} categories")

def initialize_settings():
    """Initialize default settings"""
    default_settings = {
        'site_name': 'VibeStream',
        'site_description': 'Adult Content Aggregation Platform',
        'videos_per_page': '20',
        'max_videos_per_run': '10',
        'max_queue_process': '5',
        'monetization_enabled': 'true',
        'monetization_type': 'both',
        'ad_refresh_rate': '60'
    }
    
    for key, value in default_settings.items():
        if not Setting.get(key):
            Setting.set(key, value)
    
    logger.info("Initialized default settings")