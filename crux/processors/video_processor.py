"""
Crux - Video Processor
Processes videos in the queue and uploads to StreamTape
"""
import logging
import asyncio
import aiohttp
import json
import time
from datetime import datetime
from typing import List, Dict, Any, Optional
import traceback
from tenacity import retry, stop_after_attempt, wait_exponential

from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from crux.config import crux_config
from crux.database import get_db_session
from crux.collectors.content_collector import StreamTapeAPI
from models import Video, ProcessingQueue, Category

# Configure logger
logger = logging.getLogger('crux.processors.video')


class VideoProcessor:
    """Process videos in the queue and upload to StreamTape"""
    
    def __init__(self, db: Session):
        self.db = db
        self.streamtape_api = StreamTapeAPI()
    
    async def initialize(self):
        """Initialize processor"""
        await self.streamtape_api.initialize()
    
    async def close(self):
        """Close processor"""
        await self.streamtape_api.close()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def download_video(self, url: str) -> Optional[bytes]:
        """
        Download video from source URL
        
        Args:
            url: Video source URL
            
        Returns:
            Video data or None if error
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=300) as response:
                    if response.status != 200:
                        logger.error(f"Error downloading video from {url}: HTTP {response.status}")
                        return None
                    
                    # Stream the response to avoid loading entire video into memory
                    data = await response.read()
                    return data
        except Exception as e:
            logger.error(f"Error downloading video from {url}: {e}")
            raise  # Retry
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def upload_to_streamtape(self, video_data: bytes, title: str) -> Optional[Dict[str, Any]]:
        """
        Upload video to StreamTape
        
        Args:
            video_data: Video binary data
            title: Video title
            
        Returns:
            Dictionary with StreamTape file info or None if error
        """
        try:
            # Get upload URL
            upload_info = await self.streamtape_api.get_upload_url()
            if not upload_info:
                logger.error("Failed to get StreamTape upload URL")
                return None
            
            # Prepare upload
            upload_url = upload_info.get('url')
            if not upload_url:
                logger.error("Invalid StreamTape upload URL")
                return None
            
            # Upload file
            async with aiohttp.ClientSession() as session:
                form_data = aiohttp.FormData()
                form_data.add_field(
                    'file',
                    video_data,
                    filename=f"{title}.mp4",
                    content_type='video/mp4'
                )
                
                async with session.post(upload_url, data=form_data) as response:
                    if response.status != 200:
                        logger.error(f"Error uploading to StreamTape: HTTP {response.status}")
                        return None
                    
                    result = await response.json()
                    if result.get('status') != 200:
                        logger.error(f"Error uploading to StreamTape: {result.get('msg')}")
                        return None
                    
                    return result.get('result')
        except Exception as e:
            logger.error(f"Error uploading to StreamTape: {e}")
            raise  # Retry
    
    async def get_embed_code(self, file_id: str) -> Optional[str]:
        """
        Get embed code for StreamTape video
        
        Args:
            file_id: StreamTape file ID
            
        Returns:
            Embed code or None if error
        """
        try:
            url = f"{crux_config.STREAMTAPE_BASE_URL}/file/gete"
            params = {
                'login': crux_config.STREAMTAPE_LOGIN,
                'key': crux_config.STREAMTAPE_KEY,
                'file': file_id
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        logger.error(f"Error getting embed code: HTTP {response.status}")
                        return None
                    
                    result = await response.json()
                    if result.get('status') != 200:
                        logger.error(f"Error getting embed code: {result.get('msg')}")
                        return None
                    
                    return result.get('result', {}).get('embed')
        except Exception as e:
            logger.error(f"Error getting embed code: {e}")
            return None
    
    async def process_queue_item(self, queue_item: ProcessingQueue) -> bool:
        """
        Process a single queue item
        
        Args:
            queue_item: Queue item to process
            
        Returns:
            True if successful, False otherwise
        """
        # Update status to processing
        queue_item.status = 'processing'
        queue_item.started_at = datetime.now()
        self.db.commit()
        
        try:
            # Download video
            logger.info(f"Downloading video: {queue_item.source_id}")
            video_data = await self.download_video(queue_item.source_url)
            if not video_data:
                logger.error(f"Failed to download video: {queue_item.source_id}")
                queue_item.status = 'failed'
                queue_item.error = 'Failed to download video'
                self.db.commit()
                return False
            
            # Upload to StreamTape
            logger.info(f"Uploading video to StreamTape: {queue_item.source_id}")
            upload_result = await self.upload_to_streamtape(video_data, queue_item.title)
            if not upload_result:
                logger.error(f"Failed to upload video to StreamTape: {queue_item.source_id}")
                queue_item.status = 'failed'
                queue_item.error = 'Failed to upload to StreamTape'
                self.db.commit()
                return False
            
            # Get StreamTape info
            file_id = upload_result.get('filecode')
            file_url = upload_result.get('url')
            if not file_id or not file_url:
                logger.error(f"Invalid StreamTape response: {upload_result}")
                queue_item.status = 'failed'
                queue_item.error = 'Invalid StreamTape response'
                self.db.commit()
                return False
            
            # Get embed code
            embed_code = await self.get_embed_code(file_id)
            
            # Create video entry
            video = Video(
                title=queue_item.title,
                source_id=queue_item.source_id,
                source_platform=queue_item.source_platform,
                source_url=queue_item.source_url,
                streamtape_id=file_id,
                streamtape_url=file_url,
                embed_code=embed_code,
                duration=queue_item.duration,
                thumbnail_url=queue_item.thumbnail_url,
                category_id=queue_item.category_id,
                views=0,
                likes=0,
                is_active=True,
                is_featured=False,
                is_trending=False,
                seo_title=queue_item.title,
                seo_description=f"Watch {queue_item.title} on VibeStream",
                created_at=datetime.now()
            )
            
            self.db.add(video)
            
            # Update queue item
            queue_item.status = 'completed'
            queue_item.completed_at = datetime.now()
            
            self.db.commit()
            logger.info(f"Successfully processed video: {queue_item.source_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error processing queue item {queue_item.id}: {e}")
            logger.error(traceback.format_exc())
            
            # Update status to failed
            queue_item.status = 'failed'
            queue_item.error = str(e)
            self.db.commit()
            
            return False


async def process_video_queue() -> None:
    """
    Process videos in the queue
    """
    db = get_db_session()
    try:
        # Get pending queue items
        queue_items = db.query(ProcessingQueue).filter(
            or_(
                ProcessingQueue.status == 'pending',
                ProcessingQueue.status == 'failed'
            )
        ).order_by(
            desc(ProcessingQueue.priority),
            desc(ProcessingQueue.created_at)
        ).limit(5).all()
        
        if not queue_items:
            logger.info("No pending videos in queue")
            return
        
        # Process queue items
        processor = VideoProcessor(db)
        await processor.initialize()
        
        for item in queue_items:
            await processor.process_queue_item(item)
        
        await processor.close()
        
    except Exception as e:
        logger.error(f"Error processing video queue: {e}")
        logger.error(traceback.format_exc())
    finally:
        db.close()