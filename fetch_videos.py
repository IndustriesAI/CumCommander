#!/usr/bin/env python3
"""
VibeStream - Fetch Videos Script
This script manually fetches videos from RedTube and adds them to the processing queue
"""
import logging
import sys
from app import app
from utils import fetch_new_videos, process_video_queue, initialize_categories
from models import db, Video, ProcessingQueue, Category, Setting

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def main():
    """Main function to fetch and process videos"""
    with app.app_context():
        # Initialize categories if needed
        categories = Category.query.count()
        if categories == 0:
            logger.info("No categories found. Initializing categories...")
            initialize_categories()
            categories = Category.query.count()
            logger.info(f"Initialized {categories} categories")
        else:
            logger.info(f"Found {categories} existing categories")
        
        # Get queue status
        queue_count = ProcessingQueue.query.count()
        pending_count = ProcessingQueue.query.filter_by(status='pending').count()
        processing_count = ProcessingQueue.query.filter_by(status='processing').count()
        completed_count = ProcessingQueue.query.filter_by(status='completed').count()
        failed_count = ProcessingQueue.query.filter_by(status='failed').count()
        
        logger.info(f"Queue status: {queue_count} total, {pending_count} pending, "
                    f"{processing_count} processing, {completed_count} completed, "
                    f"{failed_count} failed")
        
        # Get video count
        video_count = Video.query.count()
        logger.info(f"Current video count: {video_count}")
        
        # Fetch new videos
        logger.info("Fetching new videos...")
        try:
            videos_added = fetch_new_videos()
            logger.info(f"Added {videos_added} videos to the queue")
        except Exception as e:
            logger.exception(f"Error fetching videos: {e}")
            return 1
        
        # Process queue
        logger.info("Processing video queue...")
        try:
            videos_processed = process_video_queue()
            logger.info(f"Processed {videos_processed} videos from the queue")
        except Exception as e:
            logger.exception(f"Error processing queue: {e}")
            return 1
        
        # Get updated counts
        new_queue_count = ProcessingQueue.query.count()
        new_pending_count = ProcessingQueue.query.filter_by(status='pending').count()
        new_video_count = Video.query.count()
        
        logger.info(f"Updated queue status: {new_queue_count} total, {new_pending_count} pending")
        logger.info(f"New video count: {new_video_count} (+{new_video_count - video_count})")
        
        return 0

if __name__ == "__main__":
    sys.exit(main())