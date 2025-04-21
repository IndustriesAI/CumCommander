"""
Crux - Content Collector
Fetches content from various sources and adds to processing queue
"""
import logging
import asyncio
import aiohttp
import json
import time
from datetime import datetime
from typing import List, Dict, Any, Optional

from sqlalchemy.orm import Session
from sqlalchemy import desc

from crux.config import crux_config
from crux.database import get_db_session
from models import Video, Category, ProcessingQueue, Setting

# Configure logger
logger = logging.getLogger('crux.collectors.content')


class RedTubeAPI:
    """RedTube API client for fetching videos"""
    
    def __init__(self):
        self.base_url = crux_config.REDTUBE_BASE_URL
        self.delay = crux_config.REQUEST_DELAY
        self.session = None
    
    async def initialize(self):
        """Initialize the API client"""
        self.session = aiohttp.ClientSession()
    
    async def close(self):
        """Close the API client"""
        if self.session:
            await self.session.close()
    
    async def fetch_videos(self, category: str, page: int = 1, count: int = 10) -> List[Dict[Any, Any]]:
        """
        Fetch videos from RedTube API
        
        Args:
            category: Category to fetch
            page: Page number
            count: Number of videos to fetch
            
        Returns:
            List of video data
        """
        if not self.session:
            await self.initialize()
        
        params = {
            'data': 'redtube.Videos.searchVideos',
            'output': 'json',
            'search': category,
            'thumbsize': 'big',
            'page': page,
            'count': count
        }
        
        try:
            # Respect rate limiting
            await asyncio.sleep(self.delay)
            
            logger.info(f"Fetching videos for category: {category}, page: {page}")
            async with self.session.get(self.base_url, params=params) as response:
                response.raise_for_status()
                data = await response.json()
                
                if 'videos' not in data:
                    logger.warning(f"No videos found for category: {category}")
                    return []
                
                return data['videos']
        except aiohttp.ClientError as e:
            logger.error(f"Error fetching videos from RedTube: {e}")
            return []
        except json.JSONDecodeError as e:
            logger.error(f"Error decoding JSON response: {e}")
            return []


class StreamTapeAPI:
    """StreamTape API client for uploading videos"""
    
    def __init__(self):
        self.base_url = crux_config.STREAMTAPE_BASE_URL
        self.login = crux_config.STREAMTAPE_LOGIN
        self.key = crux_config.STREAMTAPE_KEY
        self.delay = crux_config.REQUEST_DELAY
        self.session = None
    
    async def initialize(self):
        """Initialize the API client"""
        self.session = aiohttp.ClientSession()
    
    async def close(self):
        """Close the API client"""
        if self.session:
            await self.session.close()
    
    async def get_upload_url(self) -> Optional[Dict[str, str]]:
        """
        Get upload URL from StreamTape
        
        Returns:
            Dictionary with upload URL and server details, or None on error
        """
        if not self.session:
            await self.initialize()
        
        url = f"{self.base_url}/file/ul"
        params = {
            'login': self.login,
            'key': self.key
        }
        
        try:
            # Respect rate limiting
            await asyncio.sleep(self.delay)
            
            async with self.session.get(url, params=params) as response:
                response.raise_for_status()
                data = await response.json()
                
                if data.get('status') != 200:
                    logger.error(f"Error getting upload URL: {data.get('msg')}")
                    return None
                
                result = data.get('result', {})
                return {
                    'url': result.get('url'),
                    'server': result.get('server')
                }
        except Exception as e:
            logger.error(f"Error getting upload URL: {e}")
            return None


async def add_to_queue(video_data: Dict[Any, Any], category_id: int, db: Session) -> bool:
    """
    Add a video to the processing queue
    
    Args:
        video_data: Video data from external API
        category_id: Category ID for the video
        db: Database session
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Check if video already exists
        existing_video = db.query(Video).filter(Video.source_id == video_data.get('video_id')).first()
        if existing_video:
            logger.info(f"Video already exists: {video_data.get('video_id')}")
            return False
        
        # Check if video is already in queue
        existing_queue = db.query(ProcessingQueue).filter(
            ProcessingQueue.source_id == video_data.get('video_id')
        ).first()
        if existing_queue:
            logger.info(f"Video already in queue: {video_data.get('video_id')}")
            return False
        
        # Create queue entry
        queue_entry = ProcessingQueue(
            source_id=video_data.get('video_id'),
            source_url=video_data.get('url', ''),
            source_platform='redtube',
            title=video_data.get('title', ''),
            duration=int(video_data.get('duration', 0)),
            thumbnail_url=video_data.get('thumb', ''),
            category_id=category_id,
            status='pending',
            priority=1,
            created_at=datetime.now()
        )
        
        db.add(queue_entry)
        db.commit()
        logger.info(f"Added video to queue: {video_data.get('video_id')}")
        return True
    except Exception as e:
        db.rollback()
        logger.error(f"Error adding video to queue: {e}")
        return False


async def fetch_new_videos() -> None:
    """
    Fetch new videos from configured sources and add to processing queue
    """
    db = get_db_session()
    try:
        # Get categories
        categories = db.query(Category).filter(Category.is_active == True).all()
        if not categories:
            logger.warning("No active categories found, using default categories")
            # Initialize default categories
            for category_name in crux_config.DEFAULT_CATEGORIES:
                category = Category(
                    name=category_name.capitalize(),
                    slug=category_name.lower(),
                    description=f"{category_name.capitalize()} videos",
                    is_active=True
                )
                db.add(category)
            db.commit()
            categories = db.query(Category).filter(Category.is_active == True).all()
        
        # Get settings
        settings = {}
        db_settings = db.query(Setting).all()
        for setting in db_settings:
            settings[setting.key] = setting.value
        
        # Fetch videos for each category
        redtube_api = RedTubeAPI()
        videos_added = 0
        max_videos = crux_config.MAX_VIDEOS_PER_RUN
        
        await redtube_api.initialize()
        
        for category in categories:
            if videos_added >= max_videos:
                break
                
            # Fetch videos
            category_name = category.slug
            videos = await redtube_api.fetch_videos(category_name, page=1, count=5)
            
            for video in videos:
                if videos_added >= max_videos:
                    break
                    
                # Add to queue
                video_data = video.get('video', {})
                success = await add_to_queue(video_data, category.id, db)
                if success:
                    videos_added += 1
        
        await redtube_api.close()
        logger.info(f"Added {videos_added} videos to processing queue")
    
    except Exception as e:
        logger.error(f"Error fetching new videos: {e}")
    finally:
        db.close()