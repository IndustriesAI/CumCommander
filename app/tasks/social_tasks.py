import uuid
import tweepy
import logging
import json
import telegram
from typing import Dict, Optional, List

from app.db.database import SessionLocal
from app.tasks.celery_app import celery_app
from app.config import settings
from app.db.models import Video, SocialPost
from app.ai.caption_generator import generate_social_media_caption

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, max_retries=3, name="app.tasks.social_tasks.post_to_social_media")
def post_to_social_media(self, video_id: str, monetized_url: Optional[str] = None):
    """
    Post a video to social media platforms.
    
    Args:
        video_id: ID of the video to post
        monetized_url: Optional monetized URL to include in the post
    """
    db = SessionLocal()
    try:
        # Get the video
        db_video = db.query(Video).filter(Video.id == uuid.UUID(video_id)).first()
        if not db_video:
            logger.error(f"Video with ID {video_id} not found")
            return {"success": False, "error": "Video not found"}
        
        # Get platform configurations
        platforms = get_enabled_social_platforms()
        
        if not platforms:
            logger.warning("No social media platforms configured")
            return {"success": False, "error": "No platforms configured"}
        
        results = {}
        
        # Post to each configured platform
        for platform in platforms:
            try:
                result = post_to_platform(
                    platform=platform,
                    video=db_video,
                    monetized_url=monetized_url,
                    db=db
                )
                results[platform] = result
            except Exception as e:
                logger.exception(f"Error posting to {platform}: {e}")
                results[platform] = {"success": False, "error": str(e)}
        
        return {
            "success": True,
            "video_id": video_id,
            "results": results
        }
        
    except Exception as e:
        logger.exception(f"Error posting to social media: {e}")
        self.retry(exc=e, countdown=60)  # Retry after 60 seconds
        
    finally:
        db.close()

def post_to_platform(platform: str, video: Video, monetized_url: Optional[str], db):
    """
    Post a video to a specific social media platform.
    
    Args:
        platform: Name of the platform to post to (twitter, telegram, etc.)
        video: Video object
        monetized_url: Optional monetized URL to include in the post
        db: Database session
    
    Returns:
        Dict containing success status and response details
    """
    if platform == "twitter":
        return post_to_twitter(video, monetized_url, db)
    elif platform == "telegram":
        return post_to_telegram(video, monetized_url, db)
    else:
        logger.warning(f"Unsupported platform: {platform}")
        return {"success": False, "error": f"Unsupported platform: {platform}"}

def post_to_twitter(video: Video, monetized_url: Optional[str], db):
    """
    Post a video to Twitter.
    
    Args:
        video: Video object
        monetized_url: Optional monetized URL to include in the post
        db: Database session
    
    Returns:
        Dict containing success status and response details
    """
    if not all([
        settings.TWITTER_API_KEY,
        settings.TWITTER_API_SECRET,
        settings.TWITTER_ACCESS_TOKEN,
        settings.TWITTER_ACCESS_SECRET
    ]):
        logger.error("Twitter API credentials not configured")
        return {"success": False, "error": "Twitter API credentials not configured"}
    
    try:
        # Set up Twitter API client
        auth = tweepy.OAuth1UserHandler(
            settings.TWITTER_API_KEY,
            settings.TWITTER_API_SECRET,
            settings.TWITTER_ACCESS_TOKEN,
            settings.TWITTER_ACCESS_SECRET
        )
        api = tweepy.API(auth)
        
        # Generate caption
        if video.title:
            caption = generate_social_media_caption(
                video_title=video.title,
                video_description=video.description,
                platform="twitter",
                tags=video.tags,
                monetized_url=monetized_url
            )
        else:
            caption = f"New video! {monetized_url or ''}"
        
        # Upload thumbnail if available
        media_ids = []
        if video.thumbnail_url:
            try:
                # Download thumbnail
                import tempfile
                import requests
                
                with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temp:
                    response = requests.get(video.thumbnail_url)
                    temp.write(response.content)
                    temp_filename = temp.name
                
                # Upload to Twitter
                media = api.media_upload(temp_filename)
                media_ids.append(media.media_id)
                
                # Clean up temporary file
                import os
                os.unlink(temp_filename)
                
            except Exception as e:
                logger.exception(f"Error uploading thumbnail to Twitter: {e}")
        
        # Post tweet
        tweet = api.update_status(
            status=caption,
            media_ids=media_ids if media_ids else None
        )
        
        # Save post record
        post = SocialPost(
            platform="twitter",
            post_id=str(tweet.id),
            post_url=f"https://twitter.com/user/status/{tweet.id}",
            content=caption,
            status="posted",
            video_id=video.id
        )
        db.add(post)
        db.commit()
        
        return {
            "success": True,
            "post_id": str(tweet.id),
            "post_url": f"https://twitter.com/user/status/{tweet.id}"
        }
        
    except Exception as e:
        logger.exception(f"Error posting to Twitter: {e}")
        
        # Create failed post record
        post = SocialPost(
            platform="twitter",
            content=caption if 'caption' in locals() else None,
            status="failed",
            error_message=str(e),
            video_id=video.id
        )
        db.add(post)
        db.commit()
        
        return {"success": False, "error": str(e)}

def post_to_telegram(video: Video, monetized_url: Optional[str], db):
    """
    Post a video to Telegram.
    
    Args:
        video: Video object
        monetized_url: Optional monetized URL to include in the post
        db: Database session
    
    Returns:
        Dict containing success status and response details
    """
    if not all([settings.TELEGRAM_BOT_TOKEN, settings.TELEGRAM_CHAT_ID]):
        logger.error("Telegram API credentials not configured")
        return {"success": False, "error": "Telegram API credentials not configured"}
    
    try:
        # Set up Telegram bot
        bot = telegram.Bot(token=settings.TELEGRAM_BOT_TOKEN)
        
        # Generate caption
        if video.title:
            caption = generate_social_media_caption(
                video_title=video.title,
                video_description=video.description,
                platform="telegram",
                tags=video.tags,
                monetized_url=monetized_url
            )
        else:
            caption = f"New video! {monetized_url or ''}"
        
        # Send message with photo if thumbnail is available
        if video.thumbnail_url:
            message = bot.send_photo(
                chat_id=settings.TELEGRAM_CHAT_ID,
                photo=video.thumbnail_url,
                caption=caption,
                parse_mode="HTML"
            )
        else:
            # Send text message only
            message = bot.send_message(
                chat_id=settings.TELEGRAM_CHAT_ID,
                text=caption,
                parse_mode="HTML"
            )
        
        # Save post record
        post = SocialPost(
            platform="telegram",
            post_id=str(message.message_id),
            content=caption,
            status="posted",
            video_id=video.id
        )
        db.add(post)
        db.commit()
        
        return {
            "success": True,
            "post_id": str(message.message_id),
            "chat_id": settings.TELEGRAM_CHAT_ID
        }
        
    except Exception as e:
        logger.exception(f"Error posting to Telegram: {e}")
        
        # Create failed post record
        post = SocialPost(
            platform="telegram",
            content=caption if 'caption' in locals() else None,
            status="failed",
            error_message=str(e),
            video_id=video.id
        )
        db.add(post)
        db.commit()
        
        return {"success": False, "error": str(e)}

def get_enabled_social_platforms() -> List[str]:
    """
    Get a list of enabled social media platforms based on configured credentials.
    """
    platforms = []
    
    # Check Twitter
    if all([
        settings.TWITTER_API_KEY,
        settings.TWITTER_API_SECRET,
        settings.TWITTER_ACCESS_TOKEN,
        settings.TWITTER_ACCESS_SECRET
    ]):
        platforms.append("twitter")
    
    # Check Telegram
    if all([settings.TELEGRAM_BOT_TOKEN, settings.TELEGRAM_CHAT_ID]):
        platforms.append("telegram")
    
    return platforms