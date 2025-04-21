#!/usr/bin/env python3
"""
VibeStream - Test Pipeline Script
This script tests the full pipeline from fetching videos to displaying them
"""
import logging
import time
import sys
from app import app
from utils import (
    RedTubeAPI, StreamTapeAPI, 
    initialize_categories, initialize_settings,
    initialize_monetization_links, initialize_geo_targeting,
    fetch_new_videos, process_video_queue
)
from models import db, Video, ProcessingQueue, Category, Setting

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def main():
    """Main function to test the full pipeline"""
    with app.app_context():
        logger.info("Starting pipeline test")
        
        # Initialize database tables if needed
        db.create_all()
        logger.info("Database tables created")
        
        # Initialize categories and settings
        logger.info("Initializing categories and settings...")
        initialize_categories()
        initialize_settings()
        initialize_monetization_links()
        initialize_geo_targeting()
        
        # Test RedTube API
        logger.info("Testing RedTube API...")
        try:
            categories = RedTubeAPI.get_categories()
            logger.info(f"Retrieved {len(categories)} categories from RedTube")
            
            for category in categories[:3]:  # Test first 3 categories
                logger.info(f"Searching videos for category: {category}")
                search_result = RedTubeAPI.search_videos(category=category, count=5)
                if search_result and 'videos' in search_result:
                    logger.info(f"Found {len(search_result['videos'])} videos for category {category}")
                    
                    # Test getting video details for first video
                    if search_result['videos']:
                        video_id = search_result['videos'][0]['id']
                        logger.info(f"Getting details for video ID: {video_id}")
                        video_details = RedTubeAPI.get_video_details(video_id)
                        if video_details:
                            logger.info(f"Successfully retrieved details for video '{video_details['title']}'")
                else:
                    logger.error(f"Failed to search videos for category {category}")
        except Exception as e:
            logger.exception(f"Error testing RedTube API: {e}")
            return 1
        
        # Test StreamTape API
        logger.info("Testing StreamTape API...")
        try:
            # Test remote upload
            test_url = "https://www.example.com/test-video.mp4"
            logger.info(f"Testing remote upload with URL: {test_url}")
            
            upload_result = StreamTapeAPI.upload_video(test_url, name="Test Video")
            if upload_result and upload_result.get('status') == 200:
                logger.info("Upload request successful")
                
                # Test embed code generation
                file_id = upload_result['result'].get('id')
                if file_id:
                    logger.info(f"Testing embed code generation for file ID: {file_id}")
                    embed_result = StreamTapeAPI.get_embed_code(file_id)
                    if embed_result and embed_result.get('status') == 200:
                        logger.info("Successfully generated embed code")
            else:
                logger.error("Failed to test upload to StreamTape")
        except Exception as e:
            logger.exception(f"Error testing StreamTape API: {e}")
            return 1
        
        # Test fetching and processing
        logger.info("Testing video fetching...")
        try:
            videos_added = fetch_new_videos()
            logger.info(f"Added {videos_added} videos to the queue")
            
            if videos_added > 0:
                logger.info("Testing video processing...")
                videos_processed = process_video_queue()
                logger.info(f"Processed {videos_processed} videos from the queue")
                
                # Check results
                videos = Video.query.all()
                logger.info(f"Total videos in database: {len(videos)}")
                
                if videos:
                    video = videos[0]
                    logger.info(f"Sample video: {video.title}")
                    logger.info(f"  - Source: {video.source_platform} (ID: {video.source_id})")
                    logger.info(f"  - StreamTape ID: {video.streamtape_id}")
                    logger.info(f"  - Embed code available: {'Yes' if video.embed_code else 'No'}")
            else:
                logger.warning("No videos were added to the queue")
        except Exception as e:
            logger.exception(f"Error testing pipeline: {e}")
            return 1
        
        logger.info("Pipeline test completed successfully")
        return 0

if __name__ == "__main__":
    sys.exit(main())