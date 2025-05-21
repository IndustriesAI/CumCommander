"""
VibeStream - Simple Pipeline Demo
This script demonstrates the video processing workflow using direct processing
"""
import os
import time
import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import required modules
from main import app
from models import db, Video, Category, ProcessingQueue
from api_client import EPornerClient, StreamTapeClient, DoodStreamClient, MirroredToClient
from ai_service import ai_service

def create_test_video():
    """Create a test video entry in the database"""
    with app.app_context():
        # Find or create a category
        category = Category.query.filter_by(name="Test").first()
        if not category:
            category = Category(name="Test", slug="test")
            db.session.add(category)
            db.session.commit()
            
        # Create video entry
        video = Video(
            title="Test Video",
            description="This is a test video for the pipeline demo",
            original_source="demo",
            original_id="12345",
            source_url="https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4",
            thumbnail_url="https://via.placeholder.com/640x360",
            category_id=category.id,
            is_active=True
        )
        
        db.session.add(video)
        db.session.commit()
        logger.info(f"Created test video with ID {video.id}")
        return video

def process_demo_video(video):
    """Process the video through our pipeline"""
    with app.app_context():
        logger.info(f"Processing video ID: {video.id}")
        
        # Step 1: Upload to hosting services
        logger.info("Step 1: Uploading to hosting services")
        upload_to_hosts(video)
        
        # Step 2: Generate SEO content with AI
        logger.info("Step 2: Generating SEO content with AI")
        optimize_seo(video)
        
        # Step 3: Create monetized links
        logger.info("Step 3: Creating monetized links")
        create_monetization(video)
        
        # Show final result
        logger.info("Pipeline completed!")
        print_video_status(video.id)

def upload_to_hosts(video):
    """Upload the video to hosting providers"""
    with app.app_context():
        # Initialize clients
        mirrored_client = MirroredToClient(api_key=os.environ.get("MIRRORED_API_KEY"))
        streamtape_client = StreamTapeClient(
            login=os.environ.get("STREAMTAPE_LOGIN"),
            key=os.environ.get("STREAMTAPE_KEY")
        )
        doodstream_client = DoodStreamClient(api_key=os.environ.get("DOODSTREAM_API_KEY"))
        
        results = {}
        
        # Mark video as processing
        video.is_processing = True
        db.session.commit()
        
        # Upload to Mirrored.to
        if os.environ.get("MIRRORED_API_KEY"):
            try:
                logger.info("Uploading to Mirrored.to...")
                mirrored_result = mirrored_client.upload_from_url(
                    video.source_url,
                    title=video.title,
                    description=video.description
                )
                
                if mirrored_result and mirrored_result.get("success"):
                    results["mirrored"] = {
                        "status": "success",
                        "file_id": mirrored_result.get("file_id"),
                        "file_url": mirrored_result.get("file_url"),
                        "embed_code": mirrored_result.get("embed_code")
                    }
                    
                    # Update video with Mirrored.to info
                    video.mirrored_id = mirrored_result.get("file_id")
                    video.mirrored_url = mirrored_result.get("file_url")
                    video.embed_code = mirrored_result.get("embed_code")
                    logger.info(f"Successfully uploaded to Mirrored.to: {video.mirrored_url}")
                else:
                    results["mirrored"] = {"status": "failed"}
                    logger.warning("Failed to upload to Mirrored.to")
            except Exception as e:
                logger.error(f"Error uploading to Mirrored.to: {e}")
                results["mirrored"] = {"status": "error", "message": str(e)}
        
        # Upload to StreamTape
        if os.environ.get("STREAMTAPE_LOGIN") and os.environ.get("STREAMTAPE_KEY"):
            try:
                logger.info("Uploading to StreamTape...")
                streamtape_result = streamtape_client.upload_from_url(video.source_url)
                
                if streamtape_result and streamtape_result.get("success"):
                    results["streamtape"] = {
                        "status": "success",
                        "file_id": streamtape_result.get("file_code"),
                        "file_url": streamtape_result.get("file_url")
                    }
                    
                    # Update video with StreamTape info
                    video.streamtape_id = streamtape_result.get("file_code")
                    video.streamtape_url = streamtape_result.get("file_url")
                    logger.info(f"Successfully uploaded to StreamTape: {video.streamtape_url}")
                else:
                    results["streamtape"] = {"status": "failed"}
                    logger.warning("Failed to upload to StreamTape")
            except Exception as e:
                logger.error(f"Error uploading to StreamTape: {e}")
                results["streamtape"] = {"status": "error", "message": str(e)}
        
        # Update video status
        video.is_processing = False
        video.is_uploaded = True
        video.upload_results = json.dumps(results)
        video.processed_at = datetime.utcnow()
        db.session.commit()
        
        return results

def optimize_seo(video):
    """Generate SEO-optimized content for the video using AI"""
    with app.app_context():
        # Check if AI service is available
        if not ai_service.is_available():
            logger.warning("AI service not available, skipping SEO optimization")
            return False
        
        try:
            logger.info("Generating SEO title...")
            seo_title = ai_service.generate_seo_title(video.title)
            
            logger.info("Generating SEO description...")
            seo_description = ai_service.generate_seo_description(video.title)
            
            logger.info("Generating tags...")
            tags = ai_service.generate_tags(
                title=video.title,
                description=video.description
            )
            
            # Update video with SEO content
            video.title = seo_title
            video.seo_title = seo_title
            video.seo_description = seo_description
            video.is_seo_optimized = True
            
            # Store tags
            video.tags_json = json.dumps(tags)
            
            db.session.commit()
            logger.info("SEO optimization completed")
            
            return True
        except Exception as e:
            logger.error(f"Error optimizing SEO: {e}")
            return False

def create_monetization(video):
    """Create monetized links for the video"""
    with app.app_context():
        # Simulate creating monetized links
        # In a real implementation, this would use a link monetization service
        
        logger.info("Creating monetized links...")
        
        monetized_links = []
        
        # Create a monetized link for Mirrored.to
        if video.mirrored_url:
            monetized_url = f"https://monetize.example.com/redirect?url={video.mirrored_url}"
            monetized_links.append({
                "type": "mirrored",
                "original_url": video.mirrored_url,
                "monetized_url": monetized_url
            })
        
        # Create a monetized link for StreamTape
        if video.streamtape_url:
            monetized_url = f"https://monetize.example.com/redirect?url={video.streamtape_url}"
            monetized_links.append({
                "type": "streamtape",
                "original_url": video.streamtape_url,
                "monetized_url": monetized_url
            })
        
        # Update video with monetized links
        video.monetized_links = json.dumps(monetized_links)
        video.is_monetized = True
        video.monetized_at = datetime.utcnow()
        
        db.session.commit()
        logger.info(f"Created {len(monetized_links)} monetized links")
        
        return monetized_links

def print_video_status(video_id):
    """Print the current status of the video"""
    with app.app_context():
        # Get video from database
        video = Video.query.get(video_id)
        if not video:
            logger.error(f"Video with ID {video_id} not found")
            return
        
        print("\n" + "=" * 50)
        print(" PIPELINE RESULT ".center(50, "="))
        print("=" * 50)
        
        print(f"Video ID: {video.id}")
        print(f"Title: {video.title}")
        print(f"Description: {video.description[:100]}...")
        print(f"Category: {video.category.name if video.category else 'None'}")
        print(f"StreamTape URL: {video.streamtape_url if hasattr(video, 'streamtape_url') else 'None'}")
        print(f"Mirrored URL: {video.mirrored_url if hasattr(video, 'mirrored_url') else 'None'}")
        print(f"SEO Title: {video.seo_title if hasattr(video, 'seo_title') and video.seo_title else 'None'}")
        print(f"Tags: {video.tags_json if hasattr(video, 'tags_json') and video.tags_json else 'None'}")
        
        if video.mirrored_url:
            print(f"Mirrored.to URL: {video.mirrored_url}")
        
        if video.streamtape_url:
            print(f"StreamTape URL: {video.streamtape_url}")
        
        print("=" * 50)
        print("Next steps:")
        print("1. View the video in the admin panel: http://localhost:5000/admin/videos")
        print("2. Check the monetized links")
        print("3. Test the embed code on a web page")
        print("=" * 50)

if __name__ == "__main__":
    logger.info("Starting simple pipeline demo")
    
    # Create test video
    test_video = create_test_video()
    
    # Process the video
    process_demo_video(test_video)
    
    logger.info("Pipeline demo completed!")