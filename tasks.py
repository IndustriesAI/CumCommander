import time
import threading
import schedule
import logging
from datetime import datetime, timedelta
from utils import process_video_queue, fetch_new_videos
from models import Setting

logger = logging.getLogger(__name__)

def run_scheduler():
    """Run the scheduler in a background thread"""
    
    # Initialize the scheduler
    schedule.clear()
    
    # Schedule tasks
    schedule.every(15).minutes.do(fetch_new_videos)
    schedule.every(5).minutes.do(process_video_queue)
    
    logger.info("Scheduler started")
    
    # Run the scheduler continuously
    while True:
        schedule.run_pending()
        time.sleep(1)

def start_scheduler():
    """Start the scheduler in a background thread"""
    scheduler_thread = threading.Thread(target=run_scheduler)
    scheduler_thread.daemon = True
    scheduler_thread.start()
    logger.info("Scheduler thread started")

def run_on_startup():
    """Run tasks on application startup"""
    from utils import (
        initialize_categories, initialize_settings,
        initialize_monetization_links, initialize_geo_targeting,
        generate_seo_content_for_videos
    )
    
    # Initialize categories and settings
    initialize_categories()
    initialize_settings()
    
    # Initialize monetization features
    initialize_monetization_links()
    initialize_geo_targeting()
    
    # Generate SEO content for existing videos
    generate_seo_content_for_videos()
    
    # Start the scheduler
    start_scheduler()
    
    # Run initial tasks
    fetch_new_videos()
    process_video_queue()
