"""
VibeStream - Utility Functions
FastAPI version
"""
import os
import logging
import requests
import json
import time
import threading
from datetime import datetime
from sqlalchemy import desc, or_
from sqlalchemy.orm import Session

from models import Video, Category, ProcessingQueue, Setting
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename=Config.LOG_FILE if hasattr(Config, 'LOG_FILE') else None
)

# Queue processing and video fetching
def setup_background_tasks():
    """Setup background tasks"""
    import schedule
    
    # Schedule tasks
    schedule.every(2).minutes.do(process_queue_with_context)
    
    # Get fetch interval from settings
    with Session() as db:
        setting = db.query(Setting).filter(Setting.key == "fetch_interval_hours").first()
        if setting:
            try:
                interval_hours = int(setting.value)
                schedule.every(interval_hours).hours.do(fetch_videos_with_context)
            except ValueError:
                schedule.every(12).hours.do(fetch_videos_with_context)
        else:
            # Default: 12 hours
            schedule.every(12).hours.do(fetch_videos_with_context)
    
    # Run scheduler in background thread
    def run_scheduler():
        while True:
            schedule.run_pending()
            time.sleep(1)
    
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    
    logging.info("Background tasks scheduled")

def process_queue_with_context():
    """Process queue with database context"""
    with Session() as db:
        process_queue(db)

def fetch_videos_with_context():
    """Fetch videos with database context"""
    with Session() as db:
        fetch_videos(db)

def fetch_videos(db: Session):
    """Fetch videos from external sources and add to processing queue"""
    logging.info("Fetching videos from RedTube API")
    
    # Get categories
    categories = db.query(Category).filter(Category.is_active == True).all()
    
    # Map category names to IDs
    category_map = {}
    for category in categories:
        category_map[category.name.lower()] = category.id
    
    # Add default categories if they don't exist
    for cat_name in Config.DEFAULT_CATEGORIES:
        if cat_name.lower() not in category_map:
            # Create category
            new_category = Category(
                name=cat_name.capitalize(),
                slug=cat_name.lower(),
                is_active=True
            )
            db.add(new_category)
            db.commit()
            db.refresh(new_category)
            
            # Add to map
            category_map[cat_name.lower()] = new_category.id
    
    # Add videos to queue
    videos_added = 0
    videos_skipped = 0
    
    # Get videos from RedTube API
    try:
        # Get videos
        response = requests.get(
            f"{Config.REDTUBE_BASE_URL}/",
            params={
                "data": "redtube.Videos.searchVideos",
                "output": "json",
                "thumbsize": "medium",
                "ordering": "mostviewed",
                "period": "weekly",
                "page": 1,
                "count": Config.MAX_VIDEOS_PER_RUN
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            videos = data.get("videos", [])
            
            for video in videos:
                video_data = video.get("video", {})
                video_id = video_data.get("video_id")
                
                if video_id:
                    # Check if video already exists or in queue
                    existing_video = db.query(Video).filter(Video.source_id == video_id).first()
                    existing_queue = db.query(ProcessingQueue).filter(ProcessingQueue.source_id == video_id).first()
                    
                    if not existing_video and not existing_queue:
                        # Get category
                        video_category = None
                        tags = video_data.get("tags", [])
                        
                        for tag in tags:
                            tag_name = tag.get("tag_name", "").lower()
                            if tag_name in category_map:
                                video_category = category_map[tag_name]
                                break
                        
                        # Use default category if none found
                        if not video_category and Config.DEFAULT_CATEGORIES:
                            video_category = category_map[Config.DEFAULT_CATEGORIES[0].lower()]
                        
                        # Add to queue
                        queue_item = ProcessingQueue(
                            source_id=video_id,
                            source_platform="redtube",
                            source_url=f"https://www.redtube.com/{video_id}",
                            category_id=video_category
                        )
                        
                        db.add(queue_item)
                        videos_added += 1
                    else:
                        videos_skipped += 1
        
        db.commit()
        logging.info(f"Added {videos_added} videos to the queue")
        
        if videos_skipped > 0:
            logging.info(f"Skipped {videos_skipped} videos (already exist)")
    
    except Exception as e:
        logging.error(f"Error fetching videos: {str(e)}")
        return False
    
    return True

def process_queue(db: Session):
    """Process videos in the queue"""
    # Get pending items from queue
    queue_items = db.query(ProcessingQueue).filter(
        ProcessingQueue.processed_at == None
    ).order_by(ProcessingQueue.created_at.asc()).limit(5).all()
    
    if not queue_items:
        return
    
    logging.info(f"Processing {len(queue_items)} queue items")
    
    for item in queue_items:
        try:
            # Mark as processing
            item.status = "processing"
            db.commit()
            
            if item.source_platform == "redtube":
                # Process RedTube video
                success = process_redtube_video(db, item)
                
                if success:
                    # Mark as completed
                    item.status = "completed"
                    item.processed_at = datetime.utcnow()
                else:
                    # Mark as failed
                    item.status = "failed"
                    item.error = "Failed to process video"
            else:
                # Unsupported platform
                item.status = "failed"
                item.error = f"Unsupported platform: {item.source_platform}"
            
            db.commit()
        except Exception as e:
            # Log error and mark as failed
            logging.error(f"Error processing queue item {item.id}: {str(e)}")
            item.status = "failed"
            item.error = str(e)
            db.commit()

def process_redtube_video(db: Session, queue_item: ProcessingQueue) -> bool:
    """Process RedTube video and add to database"""
    # Get video details from RedTube API
    logging.info(f"Fetching video details for ID {queue_item.source_id}")
    
    try:
        response = requests.get(
            f"{Config.REDTUBE_BASE_URL}/",
            params={
                "data": "redtube.Videos.getVideoById",
                "video_id": queue_item.source_id,
                "output": "json",
                "thumbsize": "medium"
            },
            timeout=10
        )
        
        if response.status_code != 200:
            logging.error(f"Error fetching video details: {response.status_code}")
            return False
        
        data = response.json()
        video_data = data.get("video", {})
        
        if not video_data:
            logging.error("No video data in response")
            return False
        
        # Upload to StreamTape
        streamtape_url = f"https://www.redtube.com/{queue_item.source_id}"
        logging.info(f"Uploading video to StreamTape: {streamtape_url}")
        
        streamtape_id = upload_to_streamtape(
            url=streamtape_url,
            name=video_data.get("title")
        )
        
        if not streamtape_id:
            logging.error("Failed to upload to StreamTape")
            return False
        
        # Create embed code
        embed_code = generate_embed_code(streamtape_id)
        
        # Extract tags
        tags = []
        for tag in video_data.get("tags", []):
            tags.append(tag.get("tag_name"))
        
        # Create video
        new_video = Video(
            source_id=queue_item.source_id,
            source_platform="redtube",
            title=video_data.get("title"),
            duration=int(video_data.get("duration", 0)),
            source_url=queue_item.source_url,
            thumbnail_url=video_data.get("thumb"),
            streamtape_id=streamtape_id,
            embed_code=embed_code,
            category_id=queue_item.category_id,
            tags=tags,
            views=0,
            likes=0,
            is_active=True,
            processed_at=datetime.utcnow()
        )
        
        db.add(new_video)
        db.commit()
        
        logging.info(f"Successfully processed video: {queue_item.source_id}")
        return True
    
    except Exception as e:
        logging.error(f"Error processing RedTube video: {str(e)}")
        return False

def upload_to_streamtape(url: str, name: str) -> str:
    """Upload video to StreamTape and return file ID"""
    try:
        # Upload via remote URL
        response = requests.get(
            f"{Config.STREAMTAPE_BASE_URL}/remotedl/add",
            params={
                "login": Config.STREAMTAPE_LOGIN,
                "key": Config.STREAMTAPE_KEY,
                "url": url,
                "name": name
            },
            timeout=10
        )
        
        if response.status_code != 200:
            logging.error(f"Error uploading to StreamTape: {response.status_code}")
            return ""
        
        data = response.json()
        
        if data.get("status") != 200:
            logging.error(f"StreamTape API error: {data.get('msg')}")
            return ""
        
        # Get file ID
        file_id = data.get("result", {}).get("id")
        
        if not file_id:
            logging.error("No file ID in StreamTape response")
            return ""
        
        # Wait for upload to complete
        # TODO: Implement proper async check for upload status
        # For now, we'll just return the file ID and assume it will be ready shortly
        
        return file_id
    
    except Exception as e:
        logging.error(f"Error uploading to StreamTape: {str(e)}")
        return ""

def generate_embed_code(file_id: str) -> str:
    """Generate embed code for StreamTape video"""
    logging.info(f"Generating embed code for file ID: {file_id}")
    
    return f'<iframe src="https://streamtape.com/e/{file_id}/" width="100%" height="100%" scrolling="no" frameborder="0" allowfullscreen="true"></iframe>'

# Utility functions for views
def get_trending_videos(db: Session, limit: int = 8):
    """Get trending videos"""
    videos = db.query(Video).filter(
        Video.is_active == True, 
        Video.is_trending == True
    ).order_by(desc(Video.views)).limit(limit).all()
    
    return videos

def get_newest_videos(db: Session, limit: int = 8):
    """Get newest videos"""
    videos = db.query(Video).filter(
        Video.is_active == True
    ).order_by(desc(Video.created_at)).limit(limit).all()
    
    return videos

def get_featured_videos(db: Session, limit: int = 5):
    """Get featured videos"""
    videos = db.query(Video).filter(
        Video.is_active == True,
        Video.is_featured == True
    ).order_by(desc(Video.created_at)).limit(limit).all()
    
    return videos