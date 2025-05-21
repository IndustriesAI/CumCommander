"""
VibeStream - Complete Processing Pipeline Runner
This script demonstrates the complete video processing pipeline with Celery
"""
import os
import sys
import time
import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import Flask app for database context
from main import app
from models import db, Video, Category, ProcessingQueue

# Import Celery tasks
try:
    from tasks import process_video, celery_app
    CELERY_AVAILABLE = True
    logger.info("Celery is available - will use automated processing")
except ImportError:
    CELERY_AVAILABLE = False
    logger.warning("Celery not available - will use direct processing")
    from video_service import VideoService
    video_service = VideoService()

def create_test_video(title, url, category_name="General"):
    """Create a test video for processing"""
    with app.app_context():
        # Find or create category
        category = Category.query.filter_by(name=category_name).first()
        if not category:
            category = Category(name=category_name, slug=category_name.lower().replace(' ', '-'))
            db.session.add(category)
            db.session.commit()
        
        # Create video
        video = Video(
            title=title,
            original_title=title,
            description=f"Watch {title} and more videos on VibeStream.",
            source="test_pipeline",
            source_url=url,
            thumbnail_url="https://via.placeholder.com/640x360",
            category_id=category.id,
            is_featured=True,
            is_active=True,
            is_processing=True
        )
        
        db.session.add(video)
        db.session.commit()
        
        # Create queue item
        queue_item = ProcessingQueue(
            video_id=video.id,
            source="test_pipeline",
            status="pending",
            video_metadata=json.dumps({
                "title": title,
                "url": url,
                "category_id": category.id
            })
        )
        
        db.session.add(queue_item)
        db.session.commit()
        
        return video, queue_item

def process_with_celery(video):
    """Process a video with Celery"""
    logger.info(f"Starting Celery processing for video ID: {video.id}")
    
    # Start the Celery task
    task = process_video.delay(video.id)
    
    logger.info(f"Celery task started with ID: {task.id}")
    logger.info("Task is now running in the background.")
    logger.info("You can check the admin queue interface to see progress.")
    
    # Monitor the task for a while
    for i in range(10):
        # Check task status
        task_status = task.status
        logger.info(f"Task status after {i*5} seconds: {task_status}")
        
        # Get task result if ready
        if task.ready():
            result = task.result
            logger.info(f"Task completed with result: {result}")
            break
        
        # Wait a bit
        time.sleep(5)
    
    return task.id

def process_directly(queue_item):
    """Process a video directly without Celery"""
    logger.info(f"Processing queue item directly: {queue_item.id}")
    result = video_service.process_queue_item(queue_item)
    
    if result:
        logger.info("Direct processing completed successfully")
    else:
        logger.error(f"Direct processing failed: {queue_item.error if hasattr(queue_item, 'error') else 'Unknown error'}")
    
    return result

def print_video_status(video_id):
    """Print the current status of a video"""
    with app.app_context():
        video = Video.query.get(video_id)
        if not video:
            logger.error(f"Video with ID {video_id} not found")
            return
        
        logger.info(f"Video ID: {video.id}")
        logger.info(f"Title: {video.title}")
        logger.info(f"Original Title: {video.original_title}")
        logger.info(f"Uploaded: {video.is_uploaded}")
        logger.info(f"SEO Optimized: {video.is_seo_optimized}")
        logger.info(f"Monetized: {video.is_monetized}")
        logger.info(f"StreamTape URL: {video.streamtape_url}")
        logger.info(f"DoodStream URL: {video.doodstream_url}")
        logger.info(f"Mirrored URL: {video.mirrored_url}")
        
        # Get queue items
        queue_items = ProcessingQueue.query.filter_by(video_id=video.id).all()
        logger.info(f"Queue Items: {len(queue_items)}")
        
        for item in queue_items:
            logger.info(f"  Queue ID: {item.id}")
            logger.info(f"  Status: {item.status}")
            logger.info(f"  Created: {item.created_at}")
            logger.info(f"  Completed: {item.completed_at if hasattr(item, 'completed_at') else 'N/A'}")
            logger.info(f"  Task ID: {item.task_id if hasattr(item, 'task_id') else 'N/A'}")

if __name__ == "__main__":
    logger.info("Starting VibeStream processing pipeline demo")
    
    # Test video URLs - replace with any public video URL
    test_videos = [
        {
            "title": "Test Video 1", 
            "url": "https://filesamples.com/samples/video/mp4/sample_640x360.mp4"
        },
        {
            "title": "Beach Sunset", 
            "url": "https://filesamples.com/samples/video/mp4/sample_1280x720.mp4"
        }
    ]
    
    # Check if specific video URLs were provided
    if len(sys.argv) > 1:
        url = sys.argv[1]
        title = sys.argv[2] if len(sys.argv) > 2 else "Custom Test Video"
        test_videos = [{"title": title, "url": url}]
    
    processed_videos = []
    
    for video_data in test_videos:
        # Create test video
        video, queue_item = create_test_video(video_data["title"], video_data["url"])
        logger.info(f"Created test video: {video.id} - {video.title}")
        
        # Process the video
        if CELERY_AVAILABLE:
            task_id = process_with_celery(video)
            logger.info(f"Video {video.id} is being processed by Celery task {task_id}")
        else:
            success = process_directly(queue_item)
            logger.info(f"Video {video.id} direct processing {'succeeded' if success else 'failed'}")
        
        processed_videos.append(video.id)
    
    # Print final status of all processed videos
    logger.info("\nFinal status of processed videos:")
    for video_id in processed_videos:
        print_video_status(video_id)
    
    logger.info("\nProcessing pipeline demo completed")
    logger.info("Check the admin panel for more details on the processed videos")
    logger.info("Visit: http://localhost:5000/admin/queue to see the queue status")
    logger.info("Visit: http://localhost:5000/admin/videos to see all videos")