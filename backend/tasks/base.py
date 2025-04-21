"""
Base task scheduling and execution
"""
import threading
import schedule
import time
import logging
from datetime import datetime

from backend.app import db
from backend.models.setting import Setting
from backend.core.utils import initialize_categories, initialize_settings
from backend.core.utils import initialize_monetization_links, initialize_geo_targeting
from backend.core.utils import generate_seo_content_for_videos

logger = logging.getLogger(__name__)


def run_scheduler():
    """Run the scheduler in a background thread"""
    from flask import current_app
    
    # Create app context
    with current_app.app_context():
        # Define functions to run with app context
        def fetch_videos_with_context():
            """Fetch videos with app context"""
            from backend.services.video_service import fetch_new_videos
            try:
                logger.info("Scheduled task: Fetching new videos")
                videos = fetch_new_videos()
                logger.info(f"Added {len(videos)} videos to the queue")
            except Exception as e:
                logger.error(f"Error in scheduled fetch: {str(e)}")
        
        def process_queue_with_context():
            """Process queue with app context"""
            from backend.services.video_service import process_video_queue
            try:
                logger.info("Scheduled task: Processing video queue")
                count = process_video_queue()
                logger.info(f"Processed {count} videos from the queue")
            except Exception as e:
                logger.error(f"Error in scheduled queue processing: {str(e)}")
        
        # Schedule tasks
        auto_fetch = Setting.get('auto_fetch_videos', 'true').lower() == 'true'
        if auto_fetch:
            fetch_interval = int(Setting.get('fetch_interval_hours', '24'))
            schedule.every(fetch_interval).hours.do(fetch_videos_with_context)
            
            # Also process the queue regularly
            schedule.every(max(1, fetch_interval // 4)).hours.do(process_queue_with_context)
            
            logger.info(f"Scheduled video fetching every {fetch_interval} hours")
        
        # Run the scheduler loop
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute


def start_scheduler():
    """Start the scheduler in a background thread"""
    scheduler_thread = threading.Thread(target=run_scheduler)
    scheduler_thread.daemon = True  # Allow the thread to exit when the main program exits
    scheduler_thread.start()
    logger.info("Scheduler started in background thread")


def run_on_startup():
    """Run tasks on application startup"""
    # Initialize database with required data
    initialize_settings()
    initialize_categories()
    initialize_monetization_links()
    initialize_geo_targeting()
    
    # Generate SEO content for videos that need it
    generate_seo_content_for_videos()
    
    # Start the scheduler
    start_scheduler()