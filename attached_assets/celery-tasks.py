# app/worker.py
import os
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
import requests
import json

from celery import Celery, chain
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.db.session import SessionLocal
from app.models.video import Video, Tag
from app.models.monetization import MonetizationLink
from app.models.social import SocialShare
from app.services.streamtape import StreamTapeService
from app.services.doodstream import DoodStreamService
from app.services.openrouterai import OpenRouterai Service
from app.services.linkvertise import LinkvertiseService
from app.services.social import TwitterService, RedditService, TelegramService, DiscordService
from app.services.notification import EmailNotificationService, PushNotificationService

celery_app = Celery(
    "worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Configure Celery
celery_app.conf.task_routes = {
    "app.worker.process_video": {"queue": "videos"},
    "app.worker.upload_to_streamtape": {"queue": "videos"},
    "app.worker.generate_seo_metadata": {"queue": "ai"},
    "app.worker.create_monetized_links": {"queue": "monetization"},
    "app.worker.share_to_social_media": {"queue": "social"},
    "app.worker.send_notifications": {"queue": "notifications"},
}

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_time_limit=3600,  # 1 hour
    task_soft_time_limit=3000,  # 50 minutes
    worker_concurrency=4,
)


@celery_app.task(bind=True)
def process_video(self, video_id: int) -> Dict[str, Any]:
    """
    Main task to process a video through the entire pipeline:
    1. Upload to StreamTape
    2. Generate SEO metadata
    3. Create monetized links
    4. Share to social media
    5. Send notifications
    """
    # Create a workflow chain
    workflow = chain(
        upload_to_streamtape.s(video_id),
        generate_seo_metadata.s(),
        create_monetized_links.s(),
        share_to_social_media.s(),
        send_notifications.s()
    )
    
    # Execute the workflow
    result = workflow.apply_async()
    return {"task_id": result.id, "video_id": video_id, "status": "processing"}


@celery_app.task(bind=True)
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def upload_to_streamtape(self, video_id: int) -> Dict[str, Any]:
    """Upload video to StreamTape and update the database"""
    db = SessionLocal()
    try:
        # Get video from database
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video with ID {video_id} not found")

        # Mark video as processing
        video.is_processing = True
        db.commit()
        
        # Initialize StreamTape service
        streamtape_service = StreamTapeService(
            api_user=settings.STREAMTAPE_API_USER,
            api_pass=settings.STREAMTAPE_API_PASS
        )
        
        # Get the video file path (assuming it's stored temporarily)
        video_path = f"/tmp/videos/{video.id}/original.mp4"
        
        # Upload to StreamTape
        streamtape_result = streamtape_service.upload_video(
            file_path=video_path,
            title=video.title
        )
        
        # Update video with StreamTape information
        video.streamtape_id = streamtape_result.get("file_id")
        video.streamtape_url = streamtape_result.get("file_url")
        video.streamtape_embed_url = streamtape_result.get("embed_url")
        video.streamtape_download_url = streamtape_result.get("download_url")
        video.is_uploaded = True
        video.uploaded_at = datetime.utcnow()
        
        # Clean up the temporary file
        if os.path.exists(video_path):
            os.remove(video_path)
        
        db.commit()
        
        return {
            "video_id": video_id,
            "streamtape_id": video.streamtape_id,
            "status": "uploaded"
        }
    except Exception as e:
        # Mark video as not processing in case of failure
        if video:
            video.is_processing = False
            db.commit()
        raise e
    finally:
        db.close()


@celery_app.task(bind=True)
def generate_seo_metadata(self, upload_result: Dict[str, Any]) -> Dict[str, Any]:
    """Generate SEO optimized metadata using OpenAI"""
    video_id = upload_result.get("video_id")
    db = SessionLocal()
    try:
        # Get video from database
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video with ID {video_id} not found")
        
        # Initialize OpenAI service
        openai_service = OpenAIService(api_key=settings.OPENAI_API_KEY)
        
        # Generate SEO title and description
        seo_data = openai_service.generate_seo_metadata(
            original_title=video.original_title or video.title,
            original_description=video.description or ""
        )
        
        # Generate tags
        tags_data = openai_service.generate_tags(
            title=video.title,
            description=video.description or ""
        )
        
        # Update video with SEO metadata
        if seo_data.get("title"):
            video.title = seo_data["title"]
        video.seo_description = seo_data.get("description")
        video.is_seo_optimized = True
        
        # Add tags
        for tag_name in tags_data.get("tags", []):
            # Find or create tag
            tag = db.query(Tag).filter(Tag.name == tag_name).first()
            if not tag:
                tag = Tag(name=tag_name)
                db.add(tag)
                db.flush()
            
            # Add tag to video if not already added
            if tag not in video.tags:
                video.tags.append(tag)
        
        db.commit()
        
        return {
            **upload_result,
            "seo_optimized": True,
            "tags_count": len(video.tags)
        }
    except Exception as e:
        raise e
    finally:
        db.close()


@celery_app.task(bind=True)
def create_monetized_links(self, seo_result: Dict[str, Any]) -> Dict[str, Any]:
    """Create monetized links using Linkvertise"""
    video_id = seo_result.get("video_id")
    db = SessionLocal()
    try:
        # Get video from database
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video with ID {video_id} not found")
        
        # Initialize Linkvertise service
        linkvertise_service = LinkvertiseService(
            api_key=settings.LINKVERTISE_API_KEY,
            user_id=settings.LINKVERTISE_USER_ID
        )
        
        # Create monetized links
        monetized_links = []
        
        # Monetize download link
        if video.streamtape_download_url:
            download_link = linkvertise_service.create_link(
                original_url=video.streamtape_download_url,
                title=f"Download {video.title}",
                icon="download"
            )
            
            monetized_links.append(
                MonetizationLink(
                    video_id=video.id,
                    type="streamtape_download",
                    original_url=video.streamtape_download_url,
                    monetized_url=download_link.get("url"),
                    provider="linkvertise"
                )
            )
        
        # Monetize embed link
        if video.streamtape_embed_url:
            embed_link = linkvertise_service.create_link(
                original_url=video.streamtape_embed_url,
                title=f"Watch {video.title}",
                icon="play"
            )
            
            monetized_links.append(
                MonetizationLink(
                    video_id=video.id,
                    type="streamtape_embed",
                    original_url=video.streamtape_embed_url,
                    monetized_url=embed_link.get("url"),
                    provider="linkvertise"
                )
            )
        
        # Add links to database
        for link in monetized_links:
            db.add(link)
        
        # Update video status
        video.is_monetized = True
        video.monetized_at = datetime.utcnow()
        
        db.commit()
        
        return {
            **seo_result,
            "monetized": True,
            "links_count": len(monetized_links)
        }
    except Exception as e:
        raise e
    finally:
        db.close()


@celery_app.task(bind=True)
def share_to_social_media(self, monetization_result: Dict[str, Any]) -> Dict[str, Any]:
    """Share video to social media platforms"""
    video_id = monetization_result.get("video_id")
    db = SessionLocal()
    try:
        # Get video from database
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video with ID {video_id} not found")
        
        # Get monetized links
        monetized_links = db.query(MonetizationLink).filter(
            MonetizationLink.video_id == video_id,
            MonetizationLink.is_active == True
        ).all()
        
        # Choose the best link to share (prefer embed link)
        share_link = next(
            (link for link in monetized_links if link.type == "streamtape_embed"),
            next((link for link in monetized_links), None)
        )
        
        if not share_link:
            return {
                **monetization_result,
                "shared": False,
                "reason": "No monetized links available"
            }
        
        # Generate share text
        caption = f"🔥 {video.title} #watchnow #video"
        hashtags = " ".join([f"#{tag.name.replace(' ', '')}" for tag in video.tags[:5]])
        share_url = share_link.monetized_url
        
        shares = []
        
        # Share to Twitter
        try:
            twitter_service = TwitterService(
                api_key=settings.TWITTER_API_KEY,
                api_secret=settings.TWITTER_API_SECRET,
                access_token=settings.TWITTER_ACCESS_TOKEN,
                access_secret=settings.TWITTER_ACCESS_SECRET
            )
            
            twitter_result = twitter_service.post_tweet(
                text=f"{caption}\n\n{hashtags}\n\n{share_url}"
            )
            
            if twitter_result.get("id"):
                shares.append(
                    SocialShare(
                        video_id=video.id,
                        platform="twitter",
                        post_id=twitter_result.get("id"),
                        post_url=twitter_result.get("url"),
                        caption=caption,
                        hashtags=hashtags,
                        is_successful=True
                    )
                )
        except Exception as e:
            shares.append(
                SocialShare(
                    video_id=video.id,
                    platform="twitter",
                    caption=caption,
                    hashtags=hashtags,
                    is_successful=False,
                    engagement_metrics={"error": str(e)}
                )
            )
        
        # Share to Reddit
        try:
            reddit_service = RedditService(
                client_id=settings.REDDIT_CLIENT_ID,
                client_secret=settings.REDDIT_CLIENT_SECRET,
                username=settings.REDDIT_USERNAME,
                password=settings.REDDIT_PASSWORD
            )
            
            reddit_result = reddit_service.submit_post(
                subreddit="videos",  # Replace with appropriate subreddit
                title=video.title,
                url=share_url
            )
            
            if reddit_result.get("id"):
                shares.append(
                    SocialShare(
                        video_id=video.id,
                        platform="reddit",
                        post_id=reddit_result.get("id"),
                        post_url=reddit_result.get("url"),
                        caption=video.title,
                        is_successful=True
                    )
                )
        except Exception as e:
            shares.append(
                SocialShare(
                    video_id=video.id,
                    platform="reddit",
                    caption=video.title,
                    is_successful=False,
                    engagement_metrics={"error": str(e)}
                )
            )
        
        # Add shares to database
        for share in shares:
            db.add(share)
        
        # Update video status
        video.is_shared = True
        video.shared_at = datetime.utcnow()
        
        db.commit()
        
        return {
            **monetization_result,
            "shared": True,
            "shares_count": len(shares)
        }
    except Exception as e:
        raise e
    finally:
        db.close()


@celery_app.task(bind=True)
def send_notifications(self, share_result: Dict[str, Any]) -> Dict[str, Any]:
    """Send notifications about the processed video"""
    video_id = share_result.get("video_id")
    db = SessionLocal()
    try:
        # Get video from database
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise ValueError(f"Video with ID {video_id} not found")
        
        # Send email notification to the uploader
        if video.uploader and video.uploader.email:
            email_service = EmailNotificationService(
                api_key=settings.MAILGUN_API_KEY,
                domain=settings.MAILGUN_DOMAIN,
                from_email=settings.EMAILS_FROM_EMAIL,
                from_name=settings.EMAILS_FROM_NAME
            )
            
            email_service.send_email(
                recipient_email=video.uploader.email,
                subject=f"Your video '{video.title}' is now live!",
                content=f"""
                Hi {video.uploader.full_name},
                
                Your video '{video.title}' has been successfully processed and is now live!
                
                View your video analytics in your dashboard.
                
                Best regards,
                The Team
                """
            )
        
        # Mark video as no longer processing
        video.is_processing = False
        db.commit()
        
        # Complete the processing workflow
        return {
            **share_result,
            "processing_complete": True,
            "video_url": video.streamtape_url,
            "time_completed": datetime.utcnow().isoformat()
        }
    except Exception as e:
        if video:
            video.is_processing = False
            db.commit()
        raise e
    finally:
        db.close()