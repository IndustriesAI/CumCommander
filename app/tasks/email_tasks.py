import uuid
import logging
import json
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content, TemplateId, Subject, CustomArg

from app.db.database import SessionLocal
from app.tasks.celery_app import celery_app
from app.config import settings
from app.db.models import User, EmailSubscription, EmailCampaign, EmailCampaignEvent, Video

logger = logging.getLogger(__name__)

@celery_app.task(name="app.tasks.email_tasks.send_welcome_email")
def send_welcome_email(user_id: str):
    """Send welcome email to a newly registered user."""
    db = SessionLocal()
    try:
        # Get the user
        user = db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        if not user:
            logger.error(f"User with ID {user_id} not found")
            return {"success": False, "error": "User not found"}
        
        # Skip if user is not active or has no email
        if not user.is_active or not user.email:
            logger.warning(f"User {user_id} is not active or has no email")
            return {"success": False, "error": "User is not active or has no email"}
        
        # Get or create email subscription
        email_subscription = db.query(EmailSubscription).filter(
            EmailSubscription.user_id == user.id
        ).first()
        
        if not email_subscription:
            email_subscription = EmailSubscription(
                user_id=user.id,
                subscription_source="signup"
            )
            db.add(email_subscription)
            db.commit()
            db.refresh(email_subscription)
        
        # Skip if user is unsubscribed
        if not email_subscription.is_subscribed:
            logger.info(f"User {user_id} is unsubscribed from emails")
            return {"success": False, "error": "User is unsubscribed"}
        
        # Send email
        subject = f"Welcome to {settings.PROJECT_NAME}!"
        
        # Use dynamic template from SendGrid
        template_data = {
            "first_name": user.username,
            "app_name": settings.PROJECT_NAME,
            "login_url": f"{settings.FRONTEND_URL}/login",
            "dashboard_url": f"{settings.FRONTEND_URL}/dashboard",
            "current_year": datetime.now().year
        }
        
        if not settings.SENDGRID_API_KEY:
            logger.error("SendGrid API key not configured")
            return {"success": False, "error": "SendGrid API key not configured"}
        
        # Start the drip campaign for the user
        start_drip_campaign.delay(str(user.id), "welcome_sequence")
        
        # Record the email event
        event = EmailCampaignEvent(
            email_address=user.email,
            event_type="sent",
            email_subscription_id=email_subscription.id,
            event_metadata={"template": "welcome_email", "data": template_data}
        )
        db.add(event)
        db.commit()
        
        return {
            "success": True, 
            "user_id": user_id, 
            "email": user.email,
            "event_id": str(event.id)
        }
        
    except Exception as e:
        logger.exception(f"Error sending welcome email: {e}")
        return {"success": False, "error": str(e)}
        
    finally:
        db.close()

@celery_app.task(name="app.tasks.email_tasks.start_drip_campaign")
def start_drip_campaign(user_id: str, campaign_name: str):
    """Start a drip email campaign for a user."""
    db = SessionLocal()
    try:
        # Get the user
        user = db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        if not user:
            logger.error(f"User with ID {user_id} not found")
            return {"success": False, "error": "User not found"}
        
        # Skip if user is not active or has no email
        if not user.is_active or not user.email:
            logger.warning(f"User {user_id} is not active or has no email")
            return {"success": False, "error": "User is not active or has no email"}
        
        # Get campaign
        campaign = db.query(EmailCampaign).filter(
            EmailCampaign.name == campaign_name,
            EmailCampaign.is_active == True
        ).first()
        
        if not campaign:
            logger.error(f"Campaign {campaign_name} not found or not active")
            return {"success": False, "error": "Campaign not found or not active"}
        
        # Get email subscription
        email_subscription = db.query(EmailSubscription).filter(
            EmailSubscription.user_id == user.id
        ).first()
        
        if not email_subscription or not email_subscription.is_subscribed:
            logger.info(f"User {user_id} is not subscribed to emails")
            return {"success": False, "error": "User is not subscribed"}
        
        # Schedule the drip emails
        if campaign.drip_schedule:
            drip_schedule = campaign.drip_schedule
            
            for i, drip in enumerate(drip_schedule):
                delay_hours = drip.get('delay_hours', 0)
                
                # Schedule the email
                send_drip_email.apply_async(
                    args=[str(user.id), str(campaign.id), i],
                    countdown=delay_hours * 3600  # Convert hours to seconds
                )
            
            logger.info(f"Scheduled {len(drip_schedule)} drip emails for user {user_id}")
            
            return {
                "success": True,
                "user_id": user_id,
                "campaign_id": str(campaign.id),
                "emails_scheduled": len(drip_schedule)
            }
        else:
            logger.error(f"Campaign {campaign_name} has no drip schedule")
            return {"success": False, "error": "Campaign has no drip schedule"}
        
    except Exception as e:
        logger.exception(f"Error starting drip campaign: {e}")
        return {"success": False, "error": str(e)}
        
    finally:
        db.close()

@celery_app.task(name="app.tasks.email_tasks.send_drip_email")
def send_drip_email(user_id: str, campaign_id: str, drip_index: int):
    """Send a specific drip email from a campaign to a user."""
    db = SessionLocal()
    try:
        # Get the user
        user = db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        if not user:
            logger.error(f"User with ID {user_id} not found")
            return {"success": False, "error": "User not found"}
        
        # Skip if user is not active or has no email
        if not user.is_active or not user.email:
            logger.warning(f"User {user_id} is not active or has no email")
            return {"success": False, "error": "User is not active or has no email"}
        
        # Get campaign
        campaign = db.query(EmailCampaign).filter(
            EmailCampaign.id == uuid.UUID(campaign_id),
            EmailCampaign.is_active == True
        ).first()
        
        if not campaign:
            logger.error(f"Campaign with ID {campaign_id} not found or not active")
            return {"success": False, "error": "Campaign not found or not active"}
        
        # Get email subscription
        email_subscription = db.query(EmailSubscription).filter(
            EmailSubscription.user_id == user.id
        ).first()
        
        if not email_subscription or not email_subscription.is_subscribed:
            logger.info(f"User {user_id} is not subscribed to emails")
            return {"success": False, "error": "User is not subscribed"}
        
        # Get the drip template
        if not campaign.templates or drip_index >= len(campaign.templates):
            logger.error(f"Campaign {campaign_id} has no template for drip index {drip_index}")
            return {"success": False, "error": "No template for this drip"}
        
        template = campaign.templates[drip_index]
        template_id = template.get('template_id')
        subject = template.get('subject', f"{campaign.name} - Update {drip_index + 1}")
        
        if not template_id:
            logger.error(f"No template ID for drip index {drip_index}")
            return {"success": False, "error": "No template ID for this drip"}
        
        # Get dynamic content for email
        template_data = get_template_data_for_user(user, campaign.campaign_type)
        
        # Send the email via SendGrid
        if not settings.SENDGRID_API_KEY:
            logger.error("SendGrid API key not configured")
            return {"success": False, "error": "SendGrid API key not configured"}
        
        sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
        
        from_email = Email(settings.EMAIL_FROM)
        to_email = To(user.email)
        
        mail = Mail(
            from_email=from_email,
            to_emails=to_email,
            subject=Subject(subject)
        )
        
        # Add template ID
        mail.template_id = TemplateId(template_id)
        
        # Add custom tracking args
        mail.custom_args = CustomArg({
            "campaign_id": campaign_id,
            "drip_index": str(drip_index),
            "user_id": user_id
        })
        
        # Add dynamic template data
        mail.dynamic_template_data = template_data
        
        # Send email
        response = sg.send(mail)
        
        # Record the email event
        event = EmailCampaignEvent(
            email_address=user.email,
            event_type="sent",
            campaign_id=campaign.id,
            email_subscription_id=email_subscription.id,
            event_metadata={
                "template_id": template_id,
                "drip_index": drip_index,
                "response_status": response.status_code,
                "data": template_data
            }
        )
        db.add(event)
        
        # Update campaign stats
        campaign.total_sent += 1
        db.commit()
        
        return {
            "success": True,
            "user_id": user_id,
            "campaign_id": campaign_id,
            "drip_index": drip_index,
            "status_code": response.status_code
        }
        
    except Exception as e:
        logger.exception(f"Error sending drip email: {e}")
        return {"success": False, "error": str(e)}
        
    finally:
        db.close()

@celery_app.task(name="app.tasks.email_tasks.send_trending_videos_digest")
def send_trending_videos_digest():
    """Send a digest of trending videos to all subscribed users."""
    db = SessionLocal()
    try:
        # Get all active users with email subscriptions
        subscriptions = db.query(EmailSubscription).filter(
            EmailSubscription.is_subscribed == True,
            EmailSubscription.preferences['trending_videos'].as_boolean() == True
        ).all()
        
        if not subscriptions:
            logger.info("No users subscribed to trending videos digest")
            return {"success": True, "emails_sent": 0}
        
        # Get trending videos
        trending_videos = db.query(Video).filter(
            Video.is_trending == True,
            Video.is_public == True
        ).order_by(Video.views.desc()).limit(10).all()
        
        if not trending_videos:
            logger.info("No trending videos found")
            return {"success": True, "emails_sent": 0}
        
        # Send email to each subscribed user
        sent_count = 0
        
        for subscription in subscriptions:
            try:
                user = db.query(User).filter(User.id == subscription.user_id).first()
                
                if not user or not user.is_active or not user.email:
                    continue
                
                # Prepare email template data
                template_data = {
                    "first_name": user.username,
                    "app_name": settings.PROJECT_NAME,
                    "videos": [
                        {
                            "title": video.title,
                            "thumbnail": video.thumbnail_url,
                            "url": f"{settings.FRONTEND_URL}/videos/{video.id}",
                            "views": video.views,
                            "duration": format_duration(video.duration) if video.duration else "Unknown"
                        }
                        for video in trending_videos
                    ],
                    "unsubscribe_url": f"{settings.FRONTEND_URL}/profile/email-preferences?token={str(subscription.id)}"
                }
                
                # Send the email via SendGrid
                if not settings.SENDGRID_API_KEY:
                    logger.error("SendGrid API key not configured")
                    return {"success": False, "error": "SendGrid API key not configured"}
                
                sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
                
                from_email = Email(settings.EMAIL_FROM)
                to_email = To(user.email)
                subject = f"Trending Videos on {settings.PROJECT_NAME}"
                
                mail = Mail(
                    from_email=from_email,
                    to_emails=to_email,
                    subject=Subject(subject)
                )
                
                # Use trending videos template
                mail.template_id = TemplateId("d-trending-videos-template-id")  # Replace with actual template ID
                
                # Add dynamic template data
                mail.dynamic_template_data = template_data
                
                # Send email
                response = sg.send(mail)
                
                # Record the email event
                event = EmailCampaignEvent(
                    email_address=user.email,
                    event_type="sent",
                    email_subscription_id=subscription.id,
                    event_metadata={
                        "template_id": "d-trending-videos-template-id",
                        "response_status": response.status_code,
                        "video_count": len(trending_videos)
                    }
                )
                db.add(event)
                db.commit()
                
                sent_count += 1
                
            except Exception as e:
                logger.exception(f"Error sending trending videos digest to user {subscription.user_id}: {e}")
                continue
        
        return {"success": True, "emails_sent": sent_count}
        
    except Exception as e:
        logger.exception(f"Error sending trending videos digest: {e}")
        return {"success": False, "error": str(e)}
        
    finally:
        db.close()

@celery_app.task(name="app.tasks.email_tasks.track_email_open")
def track_email_open(event_data: Dict):
    """Track an email open event."""
    db = SessionLocal()
    try:
        # Extract data from the event
        email = event_data.get('email')
        campaign_id = event_data.get('campaign_id')
        
        if not email:
            logger.error("No email address in event data")
            return {"success": False, "error": "No email address"}
        
        # Find the email subscription
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            logger.error(f"No user found for email {email}")
            return {"success": False, "error": "No user found"}
        
        subscription = db.query(EmailSubscription).filter(
            EmailSubscription.user_id == user.id
        ).first()
        
        if not subscription:
            logger.error(f"No subscription found for user {user.id}")
            return {"success": False, "error": "No subscription found"}
        
        # Record the open event
        event = EmailCampaignEvent(
            email_address=email,
            event_type="opened",
            email_subscription_id=subscription.id,
            event_metadata=event_data
        )
        
        if campaign_id:
            try:
                event.campaign_id = uuid.UUID(campaign_id)
                
                # Update campaign stats
                campaign = db.query(EmailCampaign).filter(
                    EmailCampaign.id == uuid.UUID(campaign_id)
                ).first()
                
                if campaign:
                    # Simple calculation for open rate
                    campaign.open_rate = (campaign.open_rate * campaign.total_sent + 1) / (campaign.total_sent + 1)
                    db.commit()
                
            except ValueError:
                logger.warning(f"Invalid campaign ID format: {campaign_id}")
        
        db.add(event)
        db.commit()
        
        return {"success": True, "event_id": str(event.id)}
        
    except Exception as e:
        logger.exception(f"Error tracking email open: {e}")
        return {"success": False, "error": str(e)}
        
    finally:
        db.close()

@celery_app.task(name="app.tasks.email_tasks.track_email_click")
def track_email_click(event_data: Dict):
    """Track an email click event."""
    db = SessionLocal()
    try:
        # Extract data from the event
        email = event_data.get('email')
        campaign_id = event_data.get('campaign_id')
        url = event_data.get('url')
        
        if not email:
            logger.error("No email address in event data")
            return {"success": False, "error": "No email address"}
        
        # Find the email subscription
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            logger.error(f"No user found for email {email}")
            return {"success": False, "error": "No user found"}
        
        subscription = db.query(EmailSubscription).filter(
            EmailSubscription.user_id == user.id
        ).first()
        
        if not subscription:
            logger.error(f"No subscription found for user {user.id}")
            return {"success": False, "error": "No subscription found"}
        
        # Record the click event
        event = EmailCampaignEvent(
            email_address=email,
            event_type="clicked",
            email_subscription_id=subscription.id,
            clicked_url=url,
            event_metadata=event_data
        )
        
        if campaign_id:
            try:
                event.campaign_id = uuid.UUID(campaign_id)
                
                # Update campaign stats
                campaign = db.query(EmailCampaign).filter(
                    EmailCampaign.id == uuid.UUID(campaign_id)
                ).first()
                
                if campaign:
                    # Simple calculation for click rate
                    campaign.click_rate = (campaign.click_rate * campaign.total_sent + 1) / (campaign.total_sent + 1)
                    db.commit()
                
            except ValueError:
                logger.warning(f"Invalid campaign ID format: {campaign_id}")
        
        db.add(event)
        db.commit()
        
        return {"success": True, "event_id": str(event.id)}
        
    except Exception as e:
        logger.exception(f"Error tracking email click: {e}")
        return {"success": False, "error": str(e)}
        
    finally:
        db.close()

def get_template_data_for_user(user: User, campaign_type: str) -> Dict:
    """Get dynamic template data for a user based on campaign type."""
    db = SessionLocal()
    try:
        template_data = {
            "first_name": user.username,
            "app_name": settings.PROJECT_NAME,
            "login_url": f"{settings.FRONTEND_URL}/login",
            "dashboard_url": f"{settings.FRONTEND_URL}/dashboard",
            "current_year": datetime.now().year
        }
        
        # Add campaign-specific data
        if campaign_type == "welcome_sequence":
            # Get some trending videos for new users
            trending_videos = db.query(Video).filter(
                Video.is_trending == True,
                Video.is_public == True
            ).order_by(Video.views.desc()).limit(3).all()
            
            template_data["trending_videos"] = [
                {
                    "title": video.title,
                    "thumbnail": video.thumbnail_url,
                    "url": f"{settings.FRONTEND_URL}/videos/{video.id}",
                    "views": video.views
                }
                for video in trending_videos
            ]
            
        elif campaign_type == "re_engagement":
            # Get videos the user might be interested in
            recent_videos = db.query(Video).filter(
                Video.is_public == True
            ).order_by(Video.created_at.desc()).limit(5).all()
            
            template_data["recommended_videos"] = [
                {
                    "title": video.title,
                    "thumbnail": video.thumbnail_url,
                    "url": f"{settings.FRONTEND_URL}/videos/{video.id}",
                    "date": video.created_at.strftime("%B %d, %Y")
                }
                for video in recent_videos
            ]
        
        return template_data
        
    except Exception as e:
        logger.exception(f"Error getting template data: {e}")
        return template_data
        
    finally:
        db.close()

def format_duration(seconds: int) -> str:
    """Format duration in seconds to MM:SS format."""
    minutes, seconds = divmod(seconds, 60)
    return f"{minutes}:{seconds:02d}"