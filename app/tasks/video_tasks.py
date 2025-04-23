import time
import uuid
import httpx
from typing import Dict, Optional
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.tasks.celery_app import celery_app
from app.config import settings
from app.db.models import Video
from app.ai.metadata_enhancer import enhance_video_metadata
from app.tasks.monetization_tasks import create_monetized_links

@celery_app.task(bind=True, max_retries=3, name="app.tasks.video_tasks.process_video_task")
def process_video_task(self, video_id: str):
    """
    Process a video:
    1. Update the video status to 'processing'
    2. Fetch metadata if needed
    3. Upload to StreamTape
    4. Enhance metadata with AI
    5. Create monetized links
    6. Update the video status to 'completed'
    """
    db = SessionLocal()
    try:
        # Get the video
        db_video = db.query(Video).filter(Video.id == uuid.UUID(video_id)).first()
        if not db_video:
            print(f"Video with ID {video_id} not found")
            return {"success": False, "error": "Video not found"}
        
        # Update status
        db_video.processing_status = "processing"
        db.commit()
        
        # Upload to StreamTape
        streamtape_data = upload_to_streamtape(db_video.source_url)
        
        if not streamtape_data or not streamtape_data.get("file_id"):
            db_video.processing_status = "failed"
            db_video.error_message = "Failed to upload video to StreamTape"
            db.commit()
            return {"success": False, "error": "Failed to upload to StreamTape"}
        
        # Update video with StreamTape data
        db_video.streamtape_file_id = streamtape_data.get("file_id")
        db_video.streamtape_embed_url = streamtape_data.get("embed_url")
        db_video.streamtape_download_url = streamtape_data.get("download_url")
        
        # Enhance metadata with AI
        if db_video.title:
            enhanced_metadata = enhance_video_metadata(
                db_video.title,
                db_video.description,
                db_video.tags,
                db_video.categories
            )
            
            # Store original metadata
            db_video.original_title = db_video.title
            db_video.original_description = db_video.description
            
            # Update with enhanced metadata
            db_video.title = enhanced_metadata.get("title", db_video.title)
            db_video.description = enhanced_metadata.get("description", db_video.description)
            db_video.tags = enhanced_metadata.get("tags", db_video.tags)
            db_video.categories = enhanced_metadata.get("categories", db_video.categories)
        
        # Update status
        db_video.processing_status = "completed"
        db.commit()
        db.refresh(db_video)
        
        # Create monetized links
        if db_video.streamtape_download_url:
            create_monetized_links.delay(str(db_video.id))
        
        return {"success": True, "video_id": video_id}
        
    except Exception as e:
        # If there's an error, update the video status
        try:
            db_video = db.query(Video).filter(Video.id == uuid.UUID(video_id)).first()
            if db_video:
                db_video.processing_status = "failed"
                db_video.error_message = str(e)
                db.commit()
        except Exception as inner_error:
            print(f"Error updating video status: {inner_error}")
        
        # Retry the task
        self.retry(exc=e, countdown=60)  # Retry after 60 seconds
        
    finally:
        db.close()

def upload_to_streamtape(source_url: str) -> Dict:
    """
    Upload a video to StreamTape from a source URL.
    Returns a dictionary with file_id, embed_url, and download_url.
    """
    if not settings.STREAMTAPE_LOGIN or not settings.STREAMTAPE_KEY:
        print("StreamTape API credentials not configured")
        return {}
    
    try:
        # First, we need to request a remote upload
        remote_upload_url = f"{settings.STREAMTAPE_BASE_URL}/file/ul/init?login={settings.STREAMTAPE_LOGIN}&key={settings.STREAMTAPE_KEY}"
        
        with httpx.Client() as client:
            # Initialize remote upload
            response = client.get(remote_upload_url)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") != 200:
                print(f"Error initializing StreamTape upload: {data}")
                return {}
            
            upload_url = data.get("result", {}).get("url")
            if not upload_url:
                print("No upload URL returned from StreamTape")
                return {}
            
            # Add the remote URL to upload
            upload_url += f"&url={source_url}"
            
            # Start the remote upload
            response = client.get(upload_url)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") != 200:
                print(f"Error starting StreamTape remote upload: {data}")
                return {}
            
            upload_id = data.get("result", {}).get("id")
            if not upload_id:
                print("No upload ID returned from StreamTape")
                return {}
            
            # Wait for the upload to complete
            status_url = f"{settings.STREAMTAPE_BASE_URL}/file/ul/status?login={settings.STREAMTAPE_LOGIN}&key={settings.STREAMTAPE_KEY}&id={upload_id}"
            
            # Poll status until complete (or timeout)
            max_polls = 60  # 5 minutes (5s * 60)
            polls = 0
            
            while polls < max_polls:
                time.sleep(5)  # Wait 5 seconds between polls
                
                # Check status
                response = client.get(status_url)
                response.raise_for_status()
                data = response.json()
                
                if data.get("status") != 200:
                    print(f"Error checking StreamTape upload status: {data}")
                    return {}
                
                result = data.get("result", {})
                file_id = result.get("fileid")
                
                # If we have a file ID, upload is complete
                if file_id:
                    # Construct embed and download URLs
                    embed_url = f"https://streamtape.com/e/{file_id}"
                    download_url = f"https://streamtape.com/v/{file_id}"
                    
                    return {
                        "file_id": file_id,
                        "embed_url": embed_url,
                        "download_url": download_url
                    }
                
                # Check if upload is still processing
                status = result.get("status")
                if status == "error":
                    print(f"StreamTape upload error: {result.get('message')}")
                    return {}
                
                polls += 1
            
            # If we get here, we timed out waiting for the upload
            print("Timed out waiting for StreamTape upload to complete")
            return {}
            
    except Exception as e:
        print(f"Error uploading to StreamTape: {e}")
        return {}