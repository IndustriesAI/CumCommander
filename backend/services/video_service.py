"""
Video service for fetching videos from external APIs
"""
import requests
import time
import logging
from datetime import datetime

from backend.app import db
from backend.core.config import Config
from backend.models.video import Video
from backend.models.category import Category
from backend.models.processing_queue import ProcessingQueue

logger = logging.getLogger(__name__)


class RedTubeAPI:
    """Class for interacting with the RedTube API"""
    
    @staticmethod
    def search_videos(category=None, tags=None, page=1, count=20):
        """Search for videos on RedTube"""
        params = {
            'output': 'json',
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
            url = f"{Config.REDTUBE_BASE_URL}/videos"
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('videos', [])
        except Exception as e:
            logger.error(f"Error searching RedTube videos: {str(e)}")
            return []
    
    @staticmethod
    def get_video_details(video_id):
        """Get detailed information for a specific video"""
        params = {
            'output': 'json',
            'id': video_id
        }
        
        try:
            url = f"{Config.REDTUBE_BASE_URL}/videos/details"
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('video', {})
        except Exception as e:
            logger.error(f"Error getting RedTube video details: {str(e)}")
            return {}
    
    @staticmethod
    def get_categories():
        """Get available categories"""
        params = {
            'output': 'json'
        }
        
        try:
            url = f"{Config.REDTUBE_BASE_URL}/categories"
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('categories', [])
        except Exception as e:
            logger.error(f"Error getting RedTube categories: {str(e)}")
            return []
    
    @staticmethod
    def get_tags():
        """Get popular tags"""
        params = {
            'output': 'json'
        }
        
        try:
            url = f"{Config.REDTUBE_BASE_URL}/tags"
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('tags', [])
        except Exception as e:
            logger.error(f"Error getting RedTube tags: {str(e)}")
            return []


def fetch_new_videos(limit=None):
    """Fetch new videos from RedTube and add them to the queue"""
    if limit is None:
        limit = Config.MAX_VIDEOS_PER_RUN
    
    # Get active categories
    categories = Category.query.filter_by(is_active=True).all()
    if not categories:
        # Use default categories if none are in the database
        for category_name in Config.DEFAULT_CATEGORIES:
            category = Category(
                name=category_name,
                slug=category_name.lower().replace(' ', '-')
            )
            db.session.add(category)
        db.session.commit()
        categories = Category.query.all()
    
    # Track videos added to the queue
    videos_added = []
    total_added = 0
    
    # Iterate through categories to find videos
    for category in categories:
        if total_added >= limit:
            break
            
        logger.info(f"Fetching videos for category: {category.name}")
        
        # Get videos for this category
        videos = RedTubeAPI.search_videos(
            category=category.name,
            count=min(limit * 2, 50)  # Fetch more than needed to filter out existing ones
        )
        
        # Delay between API calls
        time.sleep(Config.REQUEST_DELAY)
        
        for video_data in videos:
            # Stop if we've reached the limit
            if total_added >= limit:
                break
                
            # Extract video info
            try:
                video_info = video_data.get('video', {})
                video_id = video_info.get('video_id')
                
                if not video_id:
                    continue
                
                # Check if video already exists or is in queue
                existing_video = Video.query.filter_by(
                    source_id=video_id,
                    source_platform='redtube'
                ).first()
                
                existing_queue = ProcessingQueue.query.filter_by(
                    source_id=video_id,
                    source_platform='redtube'
                ).first()
                
                if existing_video or existing_queue:
                    continue
                
                # Create a new queue item
                queue_item = ProcessingQueue(
                    source_id=video_id,
                    source_platform='redtube',
                    source_url=video_info.get('url')
                )
                
                db.session.add(queue_item)
                videos_added.append({
                    'id': video_id,
                    'title': video_info.get('title'),
                    'duration': video_info.get('duration'),
                    'thumbnail': video_info.get('thumb')
                })
                
                total_added += 1
                
                # Commit every few items to avoid losing all on error
                if total_added % 10 == 0:
                    db.session.commit()
                
            except Exception as e:
                logger.error(f"Error processing video data: {str(e)}")
                continue
    
    # Final commit
    if total_added > 0:
        db.session.commit()
    
    logger.info(f"Added {total_added} videos to the processing queue")
    
    # Update last fetch time
    from backend.models.setting import Setting
    Setting.set('last_fetch_time', datetime.utcnow().isoformat())
    
    return videos_added


def process_video_queue(limit=None):
    """Process the video queue for uploading to StreamTape"""
    if limit is None:
        limit = Config.MAX_VIDEOS_PER_RUN
    
    # Get pending queue items
    queue_items = ProcessingQueue.query.filter_by(
        status='pending'
    ).order_by(
        ProcessingQueue.created_at.asc()
    ).limit(limit).all()
    
    processed_count = 0
    
    for item in queue_items:
        try:
            # Update status
            item.status = 'processing'
            item.updated_at = datetime.utcnow()
            db.session.commit()
            
            # Process based on platform
            if item.source_platform == 'redtube':
                process_redtube_video(item)
            else:
                # Unknown platform
                raise ValueError(f"Unknown platform: {item.source_platform}")
            
            # Mark as completed
            item.status = 'completed'
            item.updated_at = datetime.utcnow()
            db.session.commit()
            
            processed_count += 1
            
            # Delay between processing
            time.sleep(Config.REQUEST_DELAY)
            
        except Exception as e:
            # Mark as failed
            item.status = 'failed'
            item.error = str(e)
            item.updated_at = datetime.utcnow()
            db.session.commit()
            
            logger.error(f"Error processing queue item {item.id}: {str(e)}")
    
    return processed_count


def process_redtube_video(queue_item):
    """Process a RedTube video from the queue"""
    from backend.services.streamtape_service import StreamTapeAPI
    
    # Get video details from RedTube
    video_data = RedTubeAPI.get_video_details(queue_item.source_id)
    
    if not video_data:
        raise ValueError(f"No data returned for video ID: {queue_item.source_id}")
    
    # Check for required fields
    video_id = video_data.get('video_id')
    title = video_data.get('title')
    
    if not video_id or not title:
        raise ValueError("Missing required video data (ID or title)")
    
    # Get or create category
    category = None
    category_name = video_data.get('category')
    if category_name:
        category = Category.query.filter_by(name=category_name).first()
        
        if not category:
            # Create category if it doesn't exist
            from backend.core.utils import slugify
            category = Category(
                name=category_name,
                slug=slugify(category_name)
            )
            db.session.add(category)
            db.session.commit()
    
    # Get existing video or create new one
    video = Video.query.filter_by(
        source_id=video_id,
        source_platform='redtube'
    ).first()
    
    if not video:
        video = Video(
            source_id=video_id,
            source_platform='redtube',
            title=title
        )
    
    # Update video attributes
    video.duration = int(video_data.get('duration', 0))
    video.source_url = video_data.get('url')
    video.thumbnail_url = video_data.get('thumb')
    if category:
        video.category_id = category.id
    
    # Extract tags
    tags = []
    for tag in video_data.get('tags', []):
        tag_name = tag.get('tag_name')
        if tag_name:
            tags.append(tag_name)
    
    video.set_tags(tags)
    
    # Upload to StreamTape if not already done
    if not video.streamtape_id:
        # Upload video to StreamTape
        result = StreamTapeAPI.upload_video(
            video_url=video_data.get('embed_url') or video_data.get('url'),
            name=title
        )
        
        if result and 'id' in result:
            # Save StreamTape info
            video.streamtape_id = result['id']
            
            # Get embed code
            embed_result = StreamTapeAPI.get_embed_code(result['id'])
            if embed_result and 'embed' in embed_result:
                video.embed_code = embed_result['embed']
            
            # Get direct URL
            details = StreamTapeAPI.get_video_details(result['id'])
            if details and 'link' in details:
                video.streamtape_url = details['link']
    
    # Generate SEO content
    video.generate_seo_content()
    
    # Set processed time
    video.processed_at = datetime.utcnow()
    
    # Save video
    db.session.add(video)
    db.session.commit()
    
    return video