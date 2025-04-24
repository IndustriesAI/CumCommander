"""
VibeStream - EPorner API Integration Example
This example demonstrates how to use the EPorner collector to search for and fetch videos
"""

import os
import sys
import logging
import json
from pprint import pprint

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("eporner_example")

# Add the root directory to sys.path to import crux
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the EPorner collector
from crux.collectors.eporner_collector import create_eporner_collector

def demo_search():
    """
    Demonstrate searching for videos
    """
    logger.info("Demonstrating EPorner search")
    
    # Create an EPorner collector
    collector = create_eporner_collector({
        'rate_limit_delay': 1.0  # Be nice to the API with rate limiting
    })
    
    # Search for videos
    search_query = "massage"
    search_results = collector.search_videos(
        query=search_query,
        page=1,
        per_page=5,
        order="top-weekly"
    )
    
    # Check if the search was successful
    if not search_results or 'error' in search_results:
        logger.error(f"Search failed: {search_results.get('error', 'Unknown error')}")
        return
    
    # Print search results
    logger.info(f"Search results for '{search_query}':")
    for i, video in enumerate(search_results.get('videos', [])):
        logger.info(f"Video {i+1}/{len(search_results.get('videos', []))}")
        logger.info(f"Title: {video.get('title', 'No title')}")
        logger.info(f"ID: {video.get('id', 'No ID')}")
        logger.info(f"Duration: {video.get('length_min', 'Unknown')} minutes")
        logger.info(f"Views: {video.get('views', 0)}")
        logger.info(f"Thumbnail: {video.get('default_thumb', {}).get('src', 'No thumbnail')}")
        logger.info("-----")
    
    # Return the first video ID for later use
    if search_results.get('videos'):
        return search_results['videos'][0].get('id')
    
    return None

def demo_video_details(video_id):
    """
    Demonstrate fetching video details
    
    Args:
        video_id (str): Video ID to fetch
    """
    logger.info(f"Demonstrating fetching video details for ID: {video_id}")
    
    # Create an EPorner collector
    collector = create_eporner_collector({
        'rate_limit_delay': 1.0
    })
    
    # Get video details
    video_data = collector.get_video_details(video_id)
    
    # Check if the request was successful
    if not video_data or 'error' in video_data:
        logger.error(f"Failed to get video details: {video_data.get('error', 'Unknown error')}")
        return
    
    # Print video details
    video = video_data.get('video', {})
    logger.info("Video Details:")
    logger.info(f"Title: {video.get('title', 'No title')}")
    logger.info(f"ID: {video.get('id', 'No ID')}")
    logger.info(f"Duration: {video.get('length_min', 'Unknown')} minutes")
    logger.info(f"Views: {video.get('views', 0)}")
    logger.info(f"Rating: {video.get('rate', 0)}")
    logger.info(f"Added: {video.get('added', 'Unknown')}")
    logger.info(f"Keywords: {video.get('keywords', 'None')}")
    logger.info(f"Category: {video.get('category', 'None')}")
    logger.info(f"Embed URL: https://www.eporner.com/embed/{video.get('id', '')}/")
    
    # Return the video object
    return video

def demo_normalized_video(video_id):
    """
    Demonstrate the normalized video format
    
    Args:
        video_id (str): Video ID to fetch
    """
    logger.info(f"Demonstrating normalized video data for ID: {video_id}")
    
    # Create an EPorner collector
    collector = create_eporner_collector({
        'rate_limit_delay': 1.0
    })
    
    # Get normalized video data
    normalized = collector.get_video_by_id(video_id)
    
    # Check if the request was successful
    if not normalized or not normalized.get('success', False):
        logger.error(f"Failed to get normalized video data: {normalized.get('error', 'Unknown error')}")
        return
    
    # Print normalized data
    logger.info("Normalized Video Data:")
    logger.info(f"Title: {normalized.get('title', 'No title')}")
    logger.info(f"Source: {normalized.get('source', 'Unknown')}")
    logger.info(f"Duration: {normalized.get('duration', 0)} seconds")
    logger.info(f"Views: {normalized.get('views', 0)}")
    logger.info(f"Likes: {normalized.get('likes', 0)}")
    logger.info(f"Tags: {', '.join(normalized.get('tags', []))}")
    logger.info(f"Categories: {', '.join(normalized.get('categories', []))}")
    logger.info(f"Thumbnail URL: {normalized.get('thumbnail_url', 'None')}")
    logger.info(f"Video URL: {normalized.get('video_url', 'None')}")
    logger.info(f"Embed URL: {normalized.get('embed_url', 'None')}")
    
    # Return the normalized data
    return normalized

def demo_trending_videos():
    """
    Demonstrate fetching trending videos
    """
    logger.info("Demonstrating fetching trending videos")
    
    # Create an EPorner collector
    collector = create_eporner_collector({
        'rate_limit_delay': 1.0
    })
    
    # Get trending videos
    trending = collector.get_trending_videos(
        page=1,
        per_page=5,
        order="top-weekly"
    )
    
    # Check if the request was successful
    if not trending or not trending.get('success', False):
        logger.error(f"Failed to get trending videos: {trending.get('error', 'Unknown error')}")
        return
    
    # Print trending videos
    logger.info(f"Found {trending.get('count', 0)} trending videos (page {trending.get('page', 1)} of {trending.get('pages', 1)}):")
    for i, video in enumerate(trending.get('videos', [])):
        logger.info(f"Trending Video {i+1}/{len(trending.get('videos', []))}")
        logger.info(f"Title: {video.get('title', 'No title')}")
        logger.info(f"Views: {video.get('views', 0)}")
        logger.info(f"Duration: {video.get('duration', 0)} seconds")
        logger.info("-----")
    
    return trending

def demo_categories():
    """
    Demonstrate fetching categories and videos by category
    """
    logger.info("Demonstrating fetching categories")
    
    # Create an EPorner collector
    collector = create_eporner_collector({
        'rate_limit_delay': 1.0
    })
    
    # Get available categories
    categories = collector.get_available_categories()
    
    # Check if the request was successful
    if not categories or 'error' in categories:
        logger.error(f"Failed to get categories: {categories.get('error', 'Unknown error')}")
        return
    
    # Print categories
    logger.info(f"Found {len(categories.get('categories', []))} categories:")
    for i, category in enumerate(categories.get('categories', [])[:10]):  # Show first 10 categories
        logger.info(f"Category {i+1}: {category.get('name')} (ID: {category.get('id')})")
    
    # Get videos for a specific category
    if categories.get('categories'):
        sample_category = categories['categories'][0]['name']
        logger.info(f"Fetching videos for category: {sample_category}")
        
        category_videos = collector.get_videos_by_category(
            category=sample_category,
            page=1,
            per_page=5,
            order="latest"
        )
        
        # Check if the request was successful
        if not category_videos or not category_videos.get('success', False):
            logger.error(f"Failed to get videos for category: {category_videos.get('error', 'Unknown error')}")
            return
        
        # Print category videos
        logger.info(f"Found {category_videos.get('count', 0)} videos in category '{sample_category}':")
        for i, video in enumerate(category_videos.get('videos', [])[:3]):  # Show first 3 videos
            logger.info(f"Video {i+1}: {video.get('title', 'No title')}")
    
    return categories

def main():
    """
    Run all examples
    """
    logger.info("Starting EPorner API example")
    
    try:
        # Demo search functionality
        video_id = demo_search()
        
        if video_id:
            # Demo video details
            demo_video_details(video_id)
            
            # Demo normalized video format
            demo_normalized_video(video_id)
        
        # Demo trending videos
        demo_trending_videos()
        
        # Demo categories
        demo_categories()
        
        logger.info("EPorner API example completed successfully")
        
    except Exception as e:
        logger.error(f"Error in EPorner API example: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()