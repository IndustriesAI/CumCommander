"""
VibeStream - Real API Test Script
This script demonstrates live API connections with StreamTape and Mirrored.to
"""
import os
import sys
import json
import logging
import time
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import Flask app for database context
from main import app
from models import db, Video, Category, ProcessingQueue
from api_client import EPornerClient, StreamTapeClient, DoodStreamClient, MirroredToClient
from ai_service import ai_service

# Default video URL to use for testing
DEFAULT_TEST_VIDEO = "https://filesamples.com/samples/video/mp4/sample_640x360.mp4"

# Main functions
def create_test_video(title, video_url=None, category_name="Demo"):
    """Create a test video entry in the database"""
    with app.app_context():
        # Find or create category
        category = Category.query.filter_by(name=category_name).first()
        if not category:
            category = Category(name=category_name, slug=category_name.lower().replace(' ', '-'))
            db.session.add(category)
            db.session.commit()
        
        if not video_url:
            video_url = DEFAULT_TEST_VIDEO
            
        # Create video
        video = Video(
            title=title,
            description=f"This is a test video demonstrating the VibeStream upload pipeline with actual APIs.",
            original_source="test_api",
            original_id="test123",
            source_url=video_url,
            thumbnail_url="https://via.placeholder.com/640x360",
            category_id=category.id,
            is_active=True
        )
        
        db.session.add(video)
        db.session.commit()
        logger.info(f"Created test video with ID {video.id}")
        return video

def test_streamtape_upload(video):
    """Test uploading to StreamTape API"""
    logger.info("=== TESTING STREAMTAPE API ===")
    
    with app.app_context():
        # Initialize client with actual API credentials
        streamtape_client = StreamTapeClient(
            login=os.environ.get("STREAMTAPE_LOGIN"),
            key=os.environ.get("STREAMTAPE_KEY")
        )
        
        # Check account info to verify API connection
        logger.info("Checking StreamTape account information...")
        try:
            account_info = streamtape_client.account_info()
            logger.info(f"StreamTape account status: {json.dumps(account_info, indent=2)}")
        except Exception as e:
            logger.error(f"Error connecting to StreamTape API: {e}")
            return False
        
        # Upload video
        logger.info(f"Uploading video to StreamTape: {video.source_url}")
        try:
            upload_result = streamtape_client.upload_from_url(video.source_url)
            logger.info(f"Upload result: {json.dumps(upload_result, indent=2)}")
            
            if upload_result:
                # StreamTape returns status 200 and has result field with id when successful
                if upload_result.get("status") == 200 and "result" in upload_result:
                    result = upload_result.get("result", {})
                    file_id = result.get("id")
                    
                    if file_id:
                        # Update video with StreamTape info
                        video.streamtape_id = file_id
                        video.streamtape_url = f"https://streamtape.com/v/{file_id}/"
                        db.session.commit()
                        logger.info(f"Successfully uploaded to StreamTape: {video.streamtape_url}")
                        return True
                
                logger.error(f"Upload failed or returned unexpected format: {upload_result}")
                return False
        except Exception as e:
            logger.error(f"Error uploading to StreamTape: {e}")
            return False

def test_mirrored_upload(video):
    """Test uploading to Mirrored.to API"""
    logger.info("=== TESTING MIRRORED.TO API ===")
    
    with app.app_context():
        # Initialize client with actual API credentials
        mirrored_client = MirroredToClient(
            api_key=os.environ.get("MIRRORED_API_KEY")
        )
        
        # Upload video
        logger.info(f"Uploading video to Mirrored.to: {video.source_url}")
        try:
            upload_result = mirrored_client.upload_from_url(
                video.source_url,
                title=video.title,
                description=video.description
            )
            logger.info(f"Upload result: {json.dumps(upload_result, indent=2)}")
            
            if upload_result:
                # Mirrored.to returns status "success" when successfully uploaded
                if upload_result.get("status") == "success" and "file_id" in upload_result:
                    # Update video with Mirrored.to info
                    video.mirrored_id = upload_result.get("file_id")
                    video.mirrored_url = upload_result.get("url")
                    video.embed_code = upload_result.get("embed_code")
                    db.session.commit()
                    logger.info(f"Successfully uploaded to Mirrored.to: {video.mirrored_url}")
                    return True
                
                logger.error(f"Upload failed or returned unexpected format: {upload_result}")
                return False
        except Exception as e:
            logger.error(f"Error uploading to Mirrored.to: {e}")
            return False

def generate_seo_content(video):
    """Generate SEO content using OpenRouter's llama model"""
    logger.info("=== GENERATING SEO CONTENT ===")
    
    with app.app_context():
        if not ai_service.is_available():
            logger.warning("AI service not available, skipping SEO generation")
            return False
        
        try:
            # Generate title
            logger.info(f"Generating SEO title for: {video.title}")
            seo_title = ai_service.generate_seo_title(video.title)
            logger.info(f"Generated title: {seo_title}")
            
            # Generate description
            logger.info("Generating SEO description")
            seo_description = ai_service.generate_seo_description(video.title)
            logger.info(f"Generated description: {seo_description[:100]}...")
            
            # Generate tags
            logger.info("Generating tags")
            tags = ai_service.generate_tags(video.title, video.description)
            logger.info(f"Generated tags: {tags}")
            
            # Update video
            video.title = seo_title
            video.seo_title = seo_title
            video.seo_description = seo_description
            video.tags_json = json.dumps(tags) 
            db.session.commit()
            
            return True
        except Exception as e:
            logger.error(f"Error generating SEO content: {e}")
            return False

def print_results(video_id):
    """Print the test results"""
    with app.app_context():
        # Make sure to get the freshest data
        video = db.session.get(Video, video_id)
        if not video:
            logger.error(f"Video with ID {video_id} not found")
            return
        
        print("\n" + "=" * 60)
        print(" REAL API TEST RESULTS ".center(60, "="))
        print("=" * 60)
        
        print(f"Video ID: {video.id}")
        print(f"Title: {video.title}")
        print(f"Description: {video.description[:100]}...")
        
        # StreamTape results
        print("\nStreamTape Results:")
        if hasattr(video, 'streamtape_id') and video.streamtape_id:
            print(f"✓ Successfully uploaded to StreamTape")
            print(f"  File ID: {video.streamtape_id}")
            print(f"  URL: {video.streamtape_url}")
        else:
            print("✗ StreamTape upload failed or skipped")
        
        # Mirrored.to results
        print("\nMirrored.to Results:")
        if hasattr(video, 'mirrored_id') and video.mirrored_id:
            print(f"✓ Successfully uploaded to Mirrored.to")
            print(f"  File ID: {video.mirrored_id}")
            print(f"  URL: {video.mirrored_url}")
        else:
            print("✗ Mirrored.to upload failed or skipped")
        
        # SEO results
        print("\nSEO Generation Results:")
        if hasattr(video, 'seo_title') and video.seo_title:
            print(f"✓ Successfully generated SEO content")
            print(f"  SEO Title: {video.seo_title}")
            print(f"  SEO Description: {video.seo_description[:100]}..." if hasattr(video, 'seo_description') and video.seo_description else "  No SEO description")
            
            try:
                if hasattr(video, 'tags_json') and video.tags_json:
                    tags = json.loads(video.tags_json)
                    print(f"  Tags: {', '.join(tags[:5])}" + (f" (+ {len(tags) - 5} more)" if len(tags) > 5 else ""))
                else:
                    print("  Tags: None")
            except:
                print("  Tags: Error parsing tags")
        else:
            print("✗ SEO generation failed or skipped")
        
        print("\nNext Steps:")
        print("1. View the video in the admin panel")
        print("2. Try streaming the video from the hosting providers")
        print("3. Test the full Celery pipeline with real APIs")
        print("=" * 60)

def run_test(video_url=None):
    """Run the complete API test"""
    logger.info("Starting Real API Test")
    
    # Create test video
    test_title = f"API Test Video {datetime.now().strftime('%H:%M:%S')}"
    video = create_test_video(test_title, video_url)
    
    # Test steps
    streamtape_result = test_streamtape_upload(video)
    mirrored_result = test_mirrored_upload(video)
    seo_result = generate_seo_content(video)
    
    # Print results
    print_results(video.id)
    
    logger.info("API Test completed!")
    return video.id

if __name__ == "__main__":
    # Get video URL from command line if provided
    video_url = sys.argv[1] if len(sys.argv) > 1 else None
    run_test(video_url)