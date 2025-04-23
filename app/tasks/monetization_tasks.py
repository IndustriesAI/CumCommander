import uuid
import httpx
import logging
import urllib.parse
from typing import Dict, List, Optional

from app.db.database import SessionLocal
from app.tasks.celery_app import celery_app
from app.config import settings
from app.db.models import Video
from app.tasks.social_tasks import post_to_social_media

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, max_retries=3, name="app.tasks.monetization_tasks.create_monetized_links")
def create_monetized_links(self, video_id: str):
    """Create monetized links for a video and trigger social media posts."""
    db = SessionLocal()
    try:
        # Get the video
        db_video = db.query(Video).filter(Video.id == uuid.UUID(video_id)).first()
        if not db_video:
            logger.error(f"Video with ID {video_id} not found")
            return {"success": False, "error": "Video not found"}
        
        # Skip if no download URL
        if not db_video.streamtape_download_url:
            logger.error(f"Video with ID {video_id} has no download URL")
            db_video.monetization_status = "failed"
            db_video.error_message = "No download URL available for monetization"
            db.commit()
            return {"success": False, "error": "No download URL"}
        
        # Update status
        db_video.monetization_status = "processing"
        db.commit()
        
        # Create monetized link (using Linkvertise API)
        monetized_link = create_linkvertise_link(db_video.streamtape_download_url, db_video.title)
        
        if not monetized_link:
            db_video.monetization_status = "failed"
            db_video.error_message = "Failed to create monetized link"
            db.commit()
            return {"success": False, "error": "Failed to create monetized link"}
        
        # Update video with monetized link
        db_video.monetized_url = monetized_link
        db_video.monetization_status = "active"
        db.commit()
        db.refresh(db_video)
        
        # Trigger social media posts with the monetized link
        post_to_social_media.delay(str(db_video.id), monetized_link)
        
        return {
            "success": True,
            "video_id": video_id,
            "monetized_url": monetized_link
        }
        
    except Exception as e:
        logger.exception(f"Error creating monetized links: {e}")
        
        # Update video status
        try:
            db_video = db.query(Video).filter(Video.id == uuid.UUID(video_id)).first()
            if db_video:
                db_video.monetization_status = "failed"
                db_video.error_message = str(e)
                db.commit()
        except Exception as inner_error:
            logger.exception(f"Error updating video status: {inner_error}")
        
        # Retry the task
        self.retry(exc=e, countdown=60)  # Retry after 60 seconds
        
    finally:
        db.close()

def create_linkvertise_link(url: str, title: str) -> Optional[str]:
    """
    Create a monetized link using Linkvertise API.
    Requires LINKVERTIZE_API_KEY to be set in settings.
    """
    if not settings.LINKVERTIZE_API_KEY:
        logger.error("Linkvertize API key not configured")
        return None
    
    try:
        # Encode URL and title for API request
        encoded_url = urllib.parse.quote(url)
        encoded_title = urllib.parse.quote(title)
        
        # Linkvertise API endpoint
        api_url = f"https://publisher.linkvertise.com/api/v1/link/create"
        
        # API request body
        payload = {
            "url": url,
            "title": title,
            "type": "URL"
        }
        
        # API headers
        headers = {
            "X-API-Key": settings.LINKVERTIZE_API_KEY,
            "Content-Type": "application/json"
        }
        
        # Make API request
        with httpx.Client() as client:
            response = client.post(api_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            if not data.get("success"):
                logger.error(f"Linkvertise API error: {data}")
                return None
            
            # Get the monetized link
            monetized_link = data.get("data", {}).get("link")
            
            if not monetized_link:
                logger.error("No link returned from Linkvertise API")
                return None
            
            return monetized_link
            
    except Exception as e:
        logger.exception(f"Error creating Linkvertise link: {e}")
        return None