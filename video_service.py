"""
VibeStream - Video Service Module
This module handles video operations including uploads to hosting services
"""
import json
import logging
import os
from urllib.parse import urlparse
from flask import current_app
from models import db, Video, ProcessingQueue
from api_client import EPornerClient, DoodStreamClient, StreamTapeClient, MirroredToClient

# Set up logging
logger = logging.getLogger(__name__)

class VideoService:
    """Service for handling video operations"""
    
    def __init__(self):
        """Initialize the video service with necessary clients"""
        self.eporner_client = EPornerClient()
        self.doodstream_client = DoodStreamClient()
        self.streamtape_client = StreamTapeClient()
        self.mirrored_client = MirroredToClient()
    
    def fetch_video_details(self, source, video_id):
        """
        Fetch video details from the source platform
        
        Args:
            source (str): Source platform (eporner, etc.)
            video_id (str): Video ID on the source platform
            
        Returns:
            dict: Video details
        """
        if source == 'eporner':
            return self.eporner_client.get_video_details(video_id)
        else:
            return {"error": f"Unsupported source platform: {source}"}
    
    def upload_to_hosting(self, video_url, title=None, description=None, hosting_service='mirrored'):
        """
        Upload a video to the specified hosting service
        
        Args:
            video_url (str): URL of the video to upload
            title (str, optional): Title for the video
            description (str, optional): Description for the video
            hosting_service (str): Hosting service to use (mirrored, streamtape, doodstream)
            
        Returns:
            dict: Upload results
        """
        logger.info(f"Uploading video to {hosting_service}: {video_url}")
        
        if hosting_service == 'mirrored':
            return self.mirrored_client.upload_from_url(video_url, title, description)
        elif hosting_service == 'streamtape':
            return self.streamtape_client.upload_from_url(video_url)
        elif hosting_service == 'doodstream':
            return self.doodstream_client.upload_from_url(video_url, title)
        else:
            return {"status": "error", "error": f"Unsupported hosting service: {hosting_service}"}
    
    def create_video_from_source(self, source, video_data, category_id=None, tags=None):
        """
        Create a video entry from source data
        
        Args:
            source (str): Source platform (eporner, etc.)
            video_data (dict): Video data from the source
            category_id (int, optional): Category ID
            tags (list, optional): List of tag names
            
        Returns:
            Video: Created video object
        """
        logger.info(f"Creating video from {source} data")
        
        if source == 'eporner':
            # Extract data from EPorner response
            try:
                video_id = video_data.get('id')
                title = video_data.get('title')
                duration = int(video_data.get('length_sec', 0))
                thumbnail_url = video_data.get('default_thumb', {}).get('src')
                source_url = f"https://www.eporner.com/hd-porn/{video_id}/"
                
                # Upload to Mirrored.to
                upload_result = self.upload_to_hosting(
                    source_url, 
                    title=title,
                    description=f"Imported from EPorner ID: {video_id}",
                    hosting_service='mirrored'
                )
                
                if upload_result.get('status') == 'success':
                    # Create video object
                    video = Video(
                        title=title,
                        duration=duration,
                        thumbnail_url=thumbnail_url,
                        original_source='eporner',
                        original_id=video_id,
                        source_url=source_url,
                        category_id=category_id,
                        # Mirrored.to fields
                        mirrored_id=upload_result.get('file_id'),
                        mirrored_url=upload_result.get('url'),
                        mirrored_embed=upload_result.get('embed_code'),
                        # Set the main video fields
                        video_url=upload_result.get('url'),
                        embed_code=upload_result.get('embed_code')
                    )
                    
                    db.session.add(video)
                    db.session.commit()
                    
                    logger.info(f"Created video {video.id} from {source} ID {video_id}")
                    return video
                else:
                    logger.error(f"Failed to upload to Mirrored.to: {upload_result.get('error')}")
                    return None
                
            except Exception as e:
                logger.error(f"Error creating video from {source} data: {e}")
                return None
        
        elif source == 'url':
            # Direct URL import
            try:
                title = video_data.get('title')
                url = video_data.get('url')
                
                # Extract hostname from URL for source name
                hostname = urlparse(url).netloc
                
                # Upload to Mirrored.to
                upload_result = self.upload_to_hosting(
                    url, 
                    title=title,
                    description=f"Imported from URL: {url}",
                    hosting_service='mirrored'
                )
                
                if upload_result.get('status') == 'success':
                    # Create video object
                    video = Video(
                        title=title,
                        original_source=hostname,
                        source_url=url,
                        category_id=category_id,
                        # Mirrored.to fields
                        mirrored_id=upload_result.get('file_id'),
                        mirrored_url=upload_result.get('url'),
                        mirrored_embed=upload_result.get('embed_code'),
                        # Set the main video fields
                        video_url=upload_result.get('url'),
                        embed_code=upload_result.get('embed_code')
                    )
                    
                    db.session.add(video)
                    db.session.commit()
                    
                    logger.info(f"Created video {video.id} from URL {url}")
                    return video
                else:
                    logger.error(f"Failed to upload to Mirrored.to: {upload_result.get('error')}")
                    return None
                
            except Exception as e:
                logger.error(f"Error creating video from URL: {e}")
                return None
        
        else:
            logger.error(f"Unsupported source platform: {source}")
            return None
    
    def process_queue_item(self, queue_item):
        """
        Process a queue item
        
        Args:
            queue_item (ProcessingQueue): Queue item to process
            
        Returns:
            bool: Success status
        """
        logger.info(f"Processing queue item {queue_item.id}")
        
        try:
            # Update status to processing
            queue_item.status = 'processing'
            db.session.commit()
            
            if queue_item.source == 'eporner':
                # Fetch video details from EPorner
                video_details = self.eporner_client.get_video_details(queue_item.video_id)
                
                if 'error' in video_details:
                    queue_item.status = 'failed'
                    queue_item.error = f"Failed to fetch video details: {video_details['error']}"
                    db.session.commit()
                    return False
                
                # Create video from fetched data
                video = self.create_video_from_source('eporner', video_details)
                
                if video:
                    queue_item.status = 'completed'
                    queue_item.result_video_id = video.id
                    db.session.commit()
                    return True
                else:
                    queue_item.status = 'failed'
                    queue_item.error = "Failed to create video"
                    db.session.commit()
                    return False
            
            elif queue_item.source == 'url':
                # Parse stored metadata
                if queue_item.video_metadata:
                    metadata = json.loads(queue_item.video_metadata)
                else:
                    metadata = {}
                
                # Create video from URL data
                video_data = {
                    'title': metadata.get('title', 'Untitled Video'),
                    'url': queue_item.video_url
                }
                
                video = self.create_video_from_source('url', video_data, 
                                                     category_id=metadata.get('category_id'))
                
                if video:
                    queue_item.status = 'completed'
                    queue_item.result_video_id = video.id
                    db.session.commit()
                    return True
                else:
                    queue_item.status = 'failed'
                    queue_item.error = "Failed to create video from URL"
                    db.session.commit()
                    return False
            
            else:
                queue_item.status = 'failed'
                queue_item.error = f"Unsupported source: {queue_item.source}"
                db.session.commit()
                return False
                
        except Exception as e:
            logger.error(f"Error processing queue item {queue_item.id}: {e}")
            queue_item.status = 'failed'
            queue_item.error = str(e)
            db.session.commit()
            return False
    
    def add_to_queue(self, source, video_id=None, video_url=None, metadata=None):
        """
        Add a video to the processing queue
        
        Args:
            source (str): Source platform (eporner, etc.)
            video_id (str, optional): Video ID on the source platform
            video_url (str, optional): URL to the video
            metadata (dict, optional): Additional metadata
            
        Returns:
            ProcessingQueue: Created queue item
        """
        logger.info(f"Adding video to queue: source={source}, id={video_id}, url={video_url}")
        
        try:
            queue_item = ProcessingQueue(
                source=source,
                video_id=video_id,
                video_url=video_url,
                status='pending',
                video_metadata=json.dumps(metadata) if metadata else None
            )
            
            db.session.add(queue_item)
            db.session.commit()
            
            logger.info(f"Added to queue with ID {queue_item.id}")
            return queue_item
        
        except Exception as e:
            logger.error(f"Error adding to queue: {e}")
            return None
    
    def process_pending_queue_items(self, limit=5):
        """
        Process pending queue items
        
        Args:
            limit (int): Maximum number of items to process
            
        Returns:
            int: Number of successfully processed items
        """
        logger.info(f"Processing up to {limit} pending queue items")
        
        pending_items = ProcessingQueue.query.filter_by(status='pending').limit(limit).all()
        
        success_count = 0
        for item in pending_items:
            if self.process_queue_item(item):
                success_count += 1
        
        logger.info(f"Successfully processed {success_count}/{len(pending_items)} queue items")
        return success_count


# Initialize the video service
video_service = VideoService()