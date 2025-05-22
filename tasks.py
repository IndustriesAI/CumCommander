"""
Cum Commander - Celery Tasks
This module defines Celery tasks for background processing of videos
"""
import os
import json
import logging
import time
from datetime import datetime

from celery import Celery
from celery.utils.log import get_task_logger

# Set up logging
logger = get_task_logger(__name__)

# Initialize Celery
broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
result_backend = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

celery_app = Celery('cumcommander',
                broker=broker_url,
                backend=result_backend)

celery_app.conf.task_routes = {
    'tasks.process_video': {'queue': 'videos'},
    'tasks.upload_to_hosting': {'queue': 'videos'},
    'tasks.generate_seo_metadata': {'queue': 'ai'},
    'tasks.create_monetized_links': {'queue': 'monetization'},
}

# Import Flask app for database access in tasks
# Note: Importing here to avoid circular imports
from main import app
from models import db, Video, Category, ProcessingQueue
from ai_service import ai_service
from api_client import (
    EPornerClient, StreamTapeClient, DoodStreamClient, MirroredToClient
)

# Create API clients
eporner_client = EPornerClient()

# Initialize hosting clients with API keys if available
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

@celery_app.task(bind=True, name="tasks.process_video")
def process_video(self, video_id):
    """Main task to process a video through the entire pipeline"""
    logger.info(f"Starting video processing pipeline for video ID: {video_id}")
    
    # Store task ID in the database
    with app.app_context():
        # Get queue items for this video
        queue_items = ProcessingQueue.query.filter_by(video_id=video_id, status='pending').all()
        
        if not queue_items:
            # Create a queue item if none exists
            queue_item = ProcessingQueue(
                video_id=video_id,
                source="celery_pipeline",
                status="processing",
                task_id=self.request.id
            )
            db.session.add(queue_item)
        else:
            # Update existing queue items
            for item in queue_items:
                item.status = "processing"
                item.task_id = self.request.id
                
        db.session.commit()
    
    # Step 1: Upload to hosting services
    upload_result = upload_to_hosting.delay(video_id)
    logger.info(f"Started upload task: {upload_result.id}")
    
    # Wait for upload to complete
    upload_status = upload_result.get(timeout=600)  # Wait up to 10 minutes
    
    if not upload_status:
        logger.error(f"Upload failed for video ID: {video_id}")
        _update_queue_status(video_id, "failed", "Upload failed")
        return {"status": "failed", "error": "Upload task failed"}
    
    # Step 2: Generate SEO metadata
    seo_result = generate_seo_metadata.delay(video_id)
    logger.info(f"Started SEO generation task: {seo_result.id}")
    
    # Wait for SEO generation to complete
    seo_status = seo_result.get(timeout=300)  # Wait up to 5 minutes
    
    if not seo_status:
        logger.warning(f"SEO generation failed for video ID: {video_id}")
        # Continue anyway as this is not critical
    
    # Step 3: Create monetized links
    monetize_result = create_monetized_links.delay(video_id)
    logger.info(f"Started monetization task: {monetize_result.id}")
    
    # Wait for monetization to complete
    monetize_status = monetize_result.get(timeout=300)  # Wait up to 5 minutes
    
    if not monetize_status:
        logger.warning(f"Monetization failed for video ID: {video_id}")
        # Continue anyway as this is not critical
    
    # Mark processing as complete
    with app.app_context():
        # Update the video status
        video = Video.query.get(video_id)
        if video:
            video.is_processing = False
            db.session.commit()
        
        # Update queue status
        _update_queue_status(
            video_id, 
            "completed", 
            json.dumps({
                "upload": upload_status,
                "seo": seo_status,
                "monetization": monetize_status
            })
        )
    
    logger.info(f"Video processing pipeline completed for video ID: {video_id}")
    
    return {
        "status": "success",
        "video_id": video_id,
        "upload": upload_status,
        "seo": seo_status,
        "monetization": monetize_status
    }

@celery_app.task(name="tasks.upload_to_hosting")
def upload_to_hosting(video_id):
    """Upload video to hosting providers"""
    logger.info(f"Starting upload task for video ID: {video_id}")
    
    with app.app_context():
        video = Video.query.get(video_id)
        if not video:
            logger.error(f"Video not found: {video_id}")
            return False
        
        # Mark video as processing
        video.is_processing = True
        db.session.commit()
        
        results = {}
        
        # Upload to Mirrored.to
        if os.environ.get("MIRRORED_API_KEY"):
            try:
                logger.info(f"Uploading to Mirrored.to: {video.source_url}")
                mirrored_result = mirrored_client.upload_from_url(
                    video.source_url,
                    title=video.title,
                    description=video.description
                )
                
                if mirrored_result and mirrored_result.get("success"):
                    results["mirrored"] = {
                        "status": "success",
                        "file_id": mirrored_result.get("file_id"),
                        "file_url": mirrored_result.get("file_url"),
                        "embed_code": mirrored_result.get("embed_code")
                    }
                    
                    # Update video with Mirrored.to info
                    video.mirrored_id = mirrored_result.get("file_id")
                    video.mirrored_url = mirrored_result.get("file_url")
                    video.embed_code = mirrored_result.get("embed_code")
                    logger.info(f"Successfully uploaded to Mirrored.to: {video.mirrored_url}")
                else:
                    results["mirrored"] = {"status": "failed"}
                    logger.warning("Failed to upload to Mirrored.to")
            except Exception as e:
                logger.error(f"Error uploading to Mirrored.to: {e}")
                results["mirrored"] = {"status": "error", "message": str(e)}
        
        # Upload to StreamTape
        if os.environ.get("STREAMTAPE_LOGIN") and os.environ.get("STREAMTAPE_KEY"):
            try:
                logger.info(f"Uploading to StreamTape: {video.source_url}")
                streamtape_result = streamtape_client.upload_from_url(video.source_url)
                
                if streamtape_result and streamtape_result.get("success"):
                    results["streamtape"] = {
                        "status": "success",
                        "file_id": streamtape_result.get("file_code"),
                        "file_url": streamtape_result.get("file_url")
                    }
                    
                    # Update video with StreamTape info
                    video.streamtape_id = streamtape_result.get("file_code")
                    video.streamtape_url = streamtape_result.get("file_url")
                    logger.info(f"Successfully uploaded to StreamTape: {video.streamtape_url}")
                else:
                    results["streamtape"] = {"status": "failed"}
                    logger.warning("Failed to upload to StreamTape")
            except Exception as e:
                logger.error(f"Error uploading to StreamTape: {e}")
                results["streamtape"] = {"status": "error", "message": str(e)}
        
        # Upload to DoodStream
        if os.environ.get("DOODSTREAM_API_KEY"):
            try:
                logger.info(f"Uploading to DoodStream: {video.source_url}")
                doodstream_result = doodstream_client.upload_from_url(
                    video.source_url,
                    title=video.title
                )
                
                if doodstream_result and doodstream_result.get("success"):
                    results["doodstream"] = {
                        "status": "success",
                        "file_id": doodstream_result.get("file_code"),
                        "file_url": doodstream_result.get("file_url")
                    }
                    
                    # Update video with DoodStream info
                    video.doodstream_id = doodstream_result.get("file_code")
                    video.doodstream_url = doodstream_result.get("file_url")
                    logger.info(f"Successfully uploaded to DoodStream: {video.doodstream_url}")
                else:
                    results["doodstream"] = {"status": "failed"}
                    logger.warning("Failed to upload to DoodStream")
            except Exception as e:
                logger.error(f"Error uploading to DoodStream: {e}")
                results["doodstream"] = {"status": "error", "message": str(e)}
        
        # Update video status
        video.is_uploaded = True
        video.upload_results = json.dumps(results)
        video.processed_at = datetime.utcnow()
        db.session.commit()
        
        # Store upload results in the queue item
        _update_queue_status(video_id, "upload_completed", json.dumps(results))
        
        return results

@celery_app.task(name="tasks.generate_seo_metadata")
def generate_seo_metadata(video_id):
    """Generate SEO-optimized metadata for a video using AI"""
    logger.info(f"Starting SEO metadata generation for video ID: {video_id}")
    
    with app.app_context():
        video = Video.query.get(video_id)
        if not video:
            logger.error(f"Video not found: {video_id}")
            return False
        
        # Check if AI service is available
        if not ai_service.is_available():
            logger.warning("AI service not available, skipping SEO optimization")
            return False
        
        try:
            # Generate SEO title
            logger.info(f"Generating SEO title for: {video.title}")
            original_title = video.title
            seo_title = ai_service.generate_seo_title(original_title)
            
            # Generate SEO description
            logger.info("Generating SEO description")
            seo_description = ai_service.generate_seo_description(original_title)
            
            # Generate tags
            logger.info("Generating tags")
            tags = ai_service.generate_tags(
                title=original_title,
                description=video.description
            )
            
            # Update video with SEO content
            video.title = seo_title
            video.seo_title = seo_title
            video.seo_description = seo_description
            video.is_seo_optimized = True
            
            # Store tags
            video.tags_json = json.dumps(tags)
            
            db.session.commit()
            
            # Store SEO results in queue item
            _update_queue_status(
                video_id, 
                "seo_completed", 
                json.dumps({
                    "title": seo_title,
                    "description_length": len(seo_description),
                    "tag_count": len(tags)
                })
            )
            
            logger.info("SEO optimization completed")
            
            return {
                "title": seo_title,
                "description": seo_description,
                "tags": tags
            }
            
        except Exception as e:
            logger.error(f"Error optimizing SEO: {e}")
            return False

@celery_app.task(name="tasks.create_monetized_links")
def create_monetized_links(video_id):
    """Create monetized links for a video"""
    logger.info(f"Starting monetization for video ID: {video_id}")
    
    with app.app_context():
        video = Video.query.get(video_id)
        if not video:
            logger.error(f"Video not found: {video_id}")
            return False
        
        # Simulate creating monetized links
        # In a real implementation, this would use a link monetization service
        
        logger.info("Creating monetized links")
        
        monetized_links = []
        
        # Create a monetized link for Mirrored.to
        if video.mirrored_url:
            monetized_url = f"https://monetize.example.com/redirect?url={video.mirrored_url}"
            monetized_links.append({
                "type": "mirrored",
                "original_url": video.mirrored_url,
                "monetized_url": monetized_url
            })
        
        # Create a monetized link for StreamTape
        if video.streamtape_url:
            monetized_url = f"https://monetize.example.com/redirect?url={video.streamtape_url}"
            monetized_links.append({
                "type": "streamtape",
                "original_url": video.streamtape_url,
                "monetized_url": monetized_url
            })
        
        # Create a monetized link for DoodStream
        if video.doodstream_url:
            monetized_url = f"https://monetize.example.com/redirect?url={video.doodstream_url}"
            monetized_links.append({
                "type": "doodstream",
                "original_url": video.doodstream_url,
                "monetized_url": monetized_url
            })
        
        # Update video with monetized links
        video.monetized_links = json.dumps(monetized_links)
        video.is_monetized = True
        video.monetized_at = datetime.utcnow()
        
        db.session.commit()
        
        # Store monetization results in queue item
        _update_queue_status(
            video_id, 
            "monetization_completed", 
            json.dumps({
                "link_count": len(monetized_links)
            })
        )
        
        logger.info(f"Created {len(monetized_links)} monetized links")
        
        return monetized_links

def _update_queue_status(video_id, status, results=None):
    """Helper function to update queue status"""
    with app.app_context():
        queue_items = ProcessingQueue.query.filter_by(video_id=video_id).all()
        
        for item in queue_items:
            item.status = status
            
            if results:
                if not hasattr(item, 'results') or not item.results:
                    item.results = results
                else:
                    # Append to existing results
                    try:
                        existing_results = json.loads(item.results)
                        new_results = json.loads(results) if isinstance(results, str) else results
                        existing_results.update(new_results)
                        item.results = json.dumps(existing_results)
                    except:
                        item.results = results
            
            if status in ["completed", "failed"]:
                item.completed_at = datetime.utcnow()
        
        db.session.commit()