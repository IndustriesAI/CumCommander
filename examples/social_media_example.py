"""
VibeStream - Social Media Integration Usage Example
This example demonstrates how to use the VibeStream social media features
"""

import os
import sys
import logging
from datetime import datetime, timedelta

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("social_example")

# Ensure the crux module is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the social media components
from crux.social import (
    SocialManager, 
    get_social_manager,
    get_auto_posting_manager, 
    create_scheduler_service
)

def simple_post_example():
    """
    Simple example of posting to social media
    """
    logger.info("Running simple post example...")
    
    # Get a social manager instance
    social_manager = get_social_manager()
    
    # Check which platforms are available
    platforms = social_manager.get_available_platforms()
    logger.info(f"Available platforms: {platforms}")
    
    # Create a text post
    text_post = {
        "type": "text",
        "text": "This is a test post from VibeStream's social media integration!"
    }
    
    # Post to all available platforms
    if platforms:
        results = social_manager.post_to_all(text_post)
        logger.info(f"Post results: {results}")
    else:
        logger.warning("No social media platforms are configured")
        logger.info("To configure platforms, set the following environment variables:")
        logger.info("- TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET")
        logger.info("- FACEBOOK_APP_ID, FACEBOOK_APP_SECRET, FACEBOOK_PAGE_ID, FACEBOOK_PAGE_ACCESS_TOKEN")

def video_promotion_example():
    """
    Example of promoting a video
    """
    logger.info("Running video promotion example...")
    
    # Get an auto-posting manager
    auto_posting = get_auto_posting_manager()
    
    # Create sample video information
    video = {
        "title": "Amazing Video Title",
        "url": "https://vibestream.com/videos/123",
        "description": "This is an awesome video that demonstrates VibeStream's features",
        "thumbnail_url": "https://vibestream.com/thumbnails/123.jpg"
    }
    
    # Post about the new video
    result = auto_posting.auto_post_new_video(video)
    logger.info(f"Auto-post result: {result}")
    
    # Create a full promotion schedule
    schedule_result = auto_posting.create_auto_promotion_schedule(video)
    logger.info(f"Promotion schedule created: {schedule_result['success']}")
    
    if schedule_result['success']:
        logger.info("Scheduled posts have been created")
        
        # Get the pending scheduled posts
        scheduled_posts = auto_posting.get_scheduled_posts(status="pending")
        logger.info(f"Number of pending posts: {len(scheduled_posts)}")
        
        for i, post in enumerate(scheduled_posts):
            scheduled_time = post.get("scheduled_time", "Unknown")
            logger.info(f"Post {i+1}: Scheduled for {scheduled_time}")

def scheduler_service_example():
    """
    Example of using the scheduler service
    """
    logger.info("Running scheduler service example...")
    
    # Create and start the scheduler service
    scheduler = create_scheduler_service()
    logger.info("Scheduler service started")
    
    # Schedule a post for one hour from now
    one_hour_later = datetime.now() + timedelta(hours=1)
    scheduled_time = one_hour_later.isoformat()
    
    # Create the content
    content = {
        "type": "text",
        "text": "This post was scheduled by the VibeStream scheduler service!"
    }
    
    # Schedule the post
    result = scheduler.schedule_post(content, scheduled_time)
    logger.info(f"Post scheduled: {result}")
    
    # Get the currently scheduled posts
    posts = scheduler.get_scheduled_posts()
    logger.info(f"Number of scheduled posts: {len(posts)}")
    
    # Stop the scheduler service
    scheduler.stop()
    logger.info("Scheduler service stopped")

def main():
    """
    Run all example functions
    """
    logger.info("Starting social media integration examples")
    
    # Run the examples
    simple_post_example()
    video_promotion_example()
    scheduler_service_example()
    
    logger.info("All examples completed")

if __name__ == "__main__":
    main()