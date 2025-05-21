"""
VibeStream - Celery Tasks Module
This module defines Celery tasks for automating video processing
"""
import os
import time
from datetime import datetime
import json
import logging

from celery import Celery, chain

from models import db, Video, Category, Tag, ProcessingQueue
from ai_service import ai_service
from api_client import StreamTapeClient, DoodStreamClient, MirroredToClient

# Set up logging
logger = logging.getLogger(__name__)

# Initialize Celery
celery_app = Celery(
    "vibestream",
    broker=os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0"),
    backend=os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
)

# Configure Celery
celery_app.conf.task_routes = {
    "tasks.process_video": {"queue": "videos"},
    "tasks.upload_to_hosting": {"queue": "videos"},
    "tasks.generate_seo_metadata": {"queue": "ai"},
    "tasks.create_monetized_links": {"queue": "monetization"},
}

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_time_limit=3600,  # 1 hour
    task_soft_time_limit=3000,  # 50 minutes
)


@celery_app.task(bind=True)
def process_video(self, video_id: int) -> dict:
    """
    Main task to process a video through the entire pipeline:
    1. Upload to hosting providers
    2. Generate SEO metadata
    3. Create monetized links
    """
    # Create a workflow chain
    workflow = chain(
        upload_to_hosting.s(video_id),
        generate_seo_metadata.s(),
        create_monetized_links.s()
    )
    
    # Execute the workflow
    result = workflow.apply_async()
    return {"task_id": result.id, "video_id": video_id, "status": "processing"}


@celery_app.task(bind=True)
def upload_to_hosting(self, video_id: int) -> dict:
    """Upload video to hosting providers (StreamTape, DoodStream, Mirrored.to)"""
    from app import app
    with app.app_context():
        try:
            # Get video from database
            video = Video.query.get(video_id)
            if not video:
                raise ValueError(f"Video with ID {video_id} not found")

            # Mark video as processing
            video.is_processing = True
            db.session.commit()
            
            # Get or update queue item
            queue_item = ProcessingQueue.query.filter_by(
                video_id=video_id, 
                status='pending'
            ).first()
            
            if not queue_item:
                queue_item = ProcessingQueue(
                    video_id=video_id,
                    status='processing',
                    task_id=self.request.id
                )
                db.session.add(queue_item)
            else:
                queue_item.status = 'processing'
                queue_item.task_id = self.request.id
                
            db.session.commit()
            
            # Initialize hosting clients
            streamtape_client = StreamTapeClient(
                login=os.environ.get("STREAMTAPE_LOGIN"),
                key=os.environ.get("STREAMTAPE_KEY")
            )
            
            doodstream_client = DoodStreamClient(
                api_key=os.environ.get("DOODSTREAM_API_KEY")
            )
            
            mirrored_client = MirroredToClient(
                api_key=os.environ.get("MIRRORED_API_KEY")
            )
            
            # Upload to hosting services
            video_url = video.source_url
            results = {}
            
            # Upload to StreamTape if credentials available
            if os.environ.get("STREAMTAPE_LOGIN") and os.environ.get("STREAMTAPE_KEY"):
                try:
                    streamtape_result = streamtape_client.upload_from_url(video_url)
                    if streamtape_result and streamtape_result.get('success'):
                        results['streamtape'] = {
                            'file_id': streamtape_result.get('file_code'),
                            'file_url': streamtape_result.get('file_url'),
                            'status': 'success'
                        }
                        
                        # Update video with StreamTape information
                        video.streamtape_id = streamtape_result.get('file_code')
                        video.streamtape_url = streamtape_result.get('file_url')
                except Exception as e:
                    logger.error(f"StreamTape upload failed: {e}")
                    results['streamtape'] = {'status': 'failed', 'error': str(e)}
            
            # Upload to DoodStream if credentials available
            if os.environ.get("DOODSTREAM_API_KEY"):
                try:
                    doodstream_result = doodstream_client.upload_from_url(
                        video_url, 
                        title=video.title
                    )
                    if doodstream_result and doodstream_result.get('success'):
                        results['doodstream'] = {
                            'file_id': doodstream_result.get('file_code'),
                            'file_url': doodstream_result.get('file_url'),
                            'status': 'success'
                        }
                        
                        # Update video with DoodStream information
                        video.doodstream_id = doodstream_result.get('file_code')
                        video.doodstream_url = doodstream_result.get('file_url')
                except Exception as e:
                    logger.error(f"DoodStream upload failed: {e}")
                    results['doodstream'] = {'status': 'failed', 'error': str(e)}
            
            # Upload to Mirrored.to if credentials available
            if os.environ.get("MIRRORED_API_KEY"):
                try:
                    mirrored_result = mirrored_client.upload_from_url(
                        video_url,
                        title=video.title,
                        description=video.description or f"Watch {video.title}"
                    )
                    if mirrored_result and mirrored_result.get('success'):
                        results['mirrored'] = {
                            'file_id': mirrored_result.get('file_id'),
                            'file_url': mirrored_result.get('file_url'),
                            'embed_code': mirrored_result.get('embed_code'),
                            'status': 'success'
                        }
                        
                        # Update video with Mirrored.to information
                        video.mirrored_id = mirrored_result.get('file_id')
                        video.mirrored_url = mirrored_result.get('file_url')
                        video.embed_code = mirrored_result.get('embed_code')
                except Exception as e:
                    logger.error(f"Mirrored.to upload failed: {e}")
                    results['mirrored'] = {'status': 'failed', 'error': str(e)}
            
            # Update video status
            video.is_uploaded = True
            video.upload_results = json.dumps(results)
            video.is_processing = False
            video.processed_at = datetime.utcnow()
            
            # Update queue item
            queue_item.status = 'completed'
            queue_item.results = json.dumps(results)
            queue_item.completed_at = datetime.utcnow()
            
            db.session.commit()
            
            return {
                "video_id": video_id,
                "results": results,
                "status": "uploaded"
            }
        except Exception as e:
            logger.error(f"Video upload failed: {e}")
            
            # Update video and queue status on failure
            try:
                video = Video.query.get(video_id)
                if video:
                    video.is_processing = False
                    video.upload_error = str(e)
                
                queue_item = ProcessingQueue.query.filter_by(
                    video_id=video_id, 
                    task_id=self.request.id
                ).first()
                
                if queue_item:
                    queue_item.status = 'failed'
                    queue_item.error = str(e)
                    queue_item.completed_at = datetime.utcnow()
                
                db.session.commit()
            except Exception as inner_e:
                logger.error(f"Error updating failure status: {inner_e}")
            
            raise e


@celery_app.task(bind=True)
def generate_seo_metadata(self, upload_result: dict) -> dict:
    """Generate SEO optimized metadata using AI service"""
    from app import app
    with app.app_context():
        video_id = upload_result.get("video_id")
        try:
            # Get video from database
            video = Video.query.get(video_id)
            if not video:
                raise ValueError(f"Video with ID {video_id} not found")
            
            # Check if AI service is available
            if not ai_service.is_available():
                logger.warning("AI service not available, skipping SEO optimization")
                return {
                    **upload_result,
                    "seo_optimized": False,
                    "reason": "AI service not available"
                }
            
            # Generate SEO title and description
            original_title = video.original_title or video.title
            seo_title = ai_service.generate_seo_title(original_title)
            seo_description = ai_service.generate_seo_description(original_title)
            
            # Generate tags
            tag_names = ai_service.generate_tags(
                title=original_title,
                description=video.description or ""
            )
            
            # Update video with SEO metadata
            video.title = seo_title
            video.seo_title = seo_title
            video.seo_description = seo_description
            video.is_seo_optimized = True
            
            # Add tags
            added_tags = []
            for tag_name in tag_names:
                # Find or create tag
                tag = Tag.query.filter_by(name=tag_name).first()
                if not tag:
                    tag = Tag(name=tag_name, slug=tag_name.lower().replace(' ', '-'))
                    db.session.add(tag)
                    db.session.flush()
                
                # Add tag to video if not already added
                if tag not in video.tags:
                    video.tags.append(tag)
                    added_tags.append(tag_name)
            
            db.session.commit()
            
            return {
                **upload_result,
                "seo_optimized": True,
                "title": seo_title,
                "tags_count": len(added_tags),
                "tags": added_tags
            }
        except Exception as e:
            logger.error(f"SEO optimization failed: {e}")
            
            # Update video status on failure
            try:
                video = Video.query.get(video_id)
                if video:
                    video.seo_error = str(e)
                db.session.commit()
            except Exception as inner_e:
                logger.error(f"Error updating SEO failure status: {inner_e}")
            
            # Return original result to allow chain to continue
            return {
                **upload_result,
                "seo_optimized": False,
                "error": str(e)
            }


@celery_app.task(bind=True)
def create_monetized_links(self, seo_result: dict) -> dict:
    """Create monetized links from video hosting providers"""
    from app import app
    with app.app_context():
        video_id = seo_result.get("video_id")
        try:
            # Get video from database
            video = Video.query.get(video_id)
            if not video:
                raise ValueError(f"Video with ID {video_id} not found")
            
            # Generate monetized links logic would go here
            # For now, just updating the video status
            video.is_monetized = True
            video.monetized_at = datetime.utcnow()
            
            db.session.commit()
            
            return {
                **seo_result,
                "monetized": True,
                "links_count": 0  # We would update this with actual link count
            }
        except Exception as e:
            logger.error(f"Monetization failed: {e}")
            
            # Update video status on failure
            try:
                video = Video.query.get(video_id)
                if video:
                    video.monetization_error = str(e)
                db.session.commit()
            except Exception as inner_e:
                logger.error(f"Error updating monetization failure status: {inner_e}")
            
            # Return original result
            return {
                **seo_result,
                "monetized": False,
                "error": str(e)
            }