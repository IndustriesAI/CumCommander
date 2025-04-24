"""
VibeStream - Email Marketing Usage Example
This example demonstrates how to use the VibeStream email marketing features
"""

import os
import sys
import logging
from datetime import datetime, timedelta

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("email_marketing_example")

# Ensure the crux module is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the email marketing components
from crux.marketing.email_marketing import EmailCampaignManager

def check_sendgrid_config():
    """
    Check if SendGrid is properly configured
    """
    # Check for SendGrid API key
    api_key = os.environ.get("SENDGRID_API_KEY")
    if not api_key:
        logger.warning("SendGrid API key not found in environment variables")
        logger.info("To use SendGrid, set the SENDGRID_API_KEY environment variable")
        return False
    
    logger.info("SendGrid API key found")
    return True

def create_email_templates(manager):
    """
    Create email templates for video marketing
    """
    logger.info("Creating email templates...")
    
    # Welcome template
    welcome_template = manager.create_template(
        subject="Welcome to VibeStream!",
        body_html="""
        <html>
        <body>
            <h1>Welcome to VibeStream!</h1>
            <p>Thank you for subscribing to our video platform. We're excited to share amazing content with you!</p>
            <p>Check out our <a href="https://vibestream.com/trending">trending videos</a>.</p>
        </body>
        </html>
        """,
        name="Welcome Email",
        description="Sent when a user first subscribes"
    )
    
    # New video notification template
    new_video_template = manager.create_template(
        subject="New Video: {{video_title}}",
        body_html="""
        <html>
        <body>
            <h1>New Video Just Released!</h1>
            <p>We've just released a new video we think you'll enjoy: <strong>{{video_title}}</strong>.</p>
            <p>Description: {{video_description}}</p>
            <p><a href="{{video_url}}">Watch Now</a></p>
            <img src="{{thumbnail_url}}" alt="Video Thumbnail" style="max-width: 600px;">
        </body>
        </html>
        """,
        name="New Video Notification",
        description="Sent when a new video is published"
    )
    
    # Follow-up template
    followup_template = manager.create_template(
        subject="Did you enjoy {{video_title}}?",
        body_html="""
        <html>
        <body>
            <h1>We'd love your feedback!</h1>
            <p>We noticed you watched <strong>{{video_title}}</strong> recently.</p>
            <p>What did you think? If you enjoyed it, check out these related videos:</p>
            <ul>
                <li><a href="{{related_video_1_url}}">{{related_video_1_title}}</a></li>
                <li><a href="{{related_video_2_url}}">{{related_video_2_title}}</a></li>
            </ul>
        </body>
        </html>
        """,
        name="Video Follow-up",
        description="Sent a few days after a user watches a video"
    )
    
    logger.info(f"Created templates: Welcome, New Video, Follow-up")
    return {
        "welcome": welcome_template,
        "new_video": new_video_template,
        "followup": followup_template
    }

def create_video_drip_campaign(manager, templates):
    """
    Create a drip campaign for video marketing
    """
    logger.info("Creating video drip campaign...")
    
    # Create the campaign
    campaign = manager.create_campaign(
        name="New Video Engagement Campaign",
        description="Engage users with a new video and follow-up emails"
    )
    
    # Add steps to the campaign
    manager.add_campaign_step(
        campaign_id=campaign.campaign_id,
        template_id=templates["new_video"].template_id,
        delay_days=0,
        delay_hours=0,
        name="Initial Video Announcement"
    )
    
    manager.add_campaign_step(
        campaign_id=campaign.campaign_id,
        template_id=templates["followup"].template_id,
        delay_days=3,
        delay_hours=0,
        name="3-Day Follow-up"
    )
    
    logger.info(f"Created campaign: {campaign.name} with {len(campaign.steps)} steps")
    return campaign

def add_test_subscribers(manager):
    """
    Add test subscribers to the system
    """
    logger.info("Adding test subscribers...")
    
    # Add subscribers
    subscribers = [
        ("john.doe@example.com", "John", "Doe"),
        ("jane.smith@example.com", "Jane", "Smith"),
        ("bob.johnson@example.com", "Bob", "Johnson")
    ]
    
    added = []
    for email, first, last in subscribers:
        result = manager.add_subscriber(
            email=email,
            first_name=first,
            last_name=last,
            subscription_source="example_script"
        )
        
        if result.get("success"):
            added.append(email)
    
    logger.info(f"Added {len(added)} test subscribers")
    return added

def simulate_new_video_release(manager, campaign, subscribers):
    """
    Simulate a new video release and email subscribers
    """
    logger.info("Simulating new video release...")
    
    # Video details
    video = {
        "title": "Ultimate Guide to Video Monetization",
        "description": "Learn how to effectively monetize your video content across multiple platforms.",
        "url": "https://vibestream.com/videos/ultimate-monetization-guide",
        "thumbnail_url": "https://vibestream.com/thumbnails/monetization-guide.jpg",
        "related_video_1_title": "Advanced SEO for Video Content",
        "related_video_1_url": "https://vibestream.com/videos/advanced-seo",
        "related_video_2_title": "Building Your Video Brand",
        "related_video_2_url": "https://vibestream.com/videos/build-video-brand"
    }
    
    # Enroll subscribers in the campaign
    enrolled = []
    for email in subscribers:
        # Add video information to subscriber attributes
        subscriber = manager.get_subscriber(email)
        if subscriber:
            subscriber.attributes.update(video)
            
            # Enroll in campaign
            result = manager.enroll_in_campaign(
                email=email,
                campaign_id=campaign.campaign_id
            )
            
            if result.get("success"):
                enrolled.append(email)
    
    logger.info(f"Enrolled {len(enrolled)} subscribers in the video campaign")
    return enrolled

def process_campaigns(manager):
    """
    Process pending campaign emails
    """
    logger.info("Processing email campaigns...")
    
    # Process campaigns
    result = manager.process_drip_campaigns()
    
    if result.get("success"):
        logger.info(f"Processed campaigns: {result.get('sent', 0)} emails sent")
    else:
        logger.error(f"Error processing campaigns: {result.get('error')}")
    
    return result

def send_direct_update(manager, email, video):
    """
    Send a direct update about a video to a subscriber
    """
    logger.info(f"Sending direct update to {email}...")
    
    # Get the subscriber
    subscriber = manager.get_subscriber(email)
    if not subscriber:
        logger.error(f"Subscriber not found: {email}")
        return None
    
    # Create personalization data
    personalization = subscriber.get_personalization()
    personalization.update(video)
    
    # Send the email
    result = manager.send_single_email(
        to_email=email,
        subject=f"Special Update: {video['title']}",
        html_content=f"""
        <html>
        <body>
            <h1>Special Video Update</h1>
            <p>Hello {personalization.get('first_name')},</p>
            <p>We have an important update about <strong>{video['title']}</strong>:</p>
            <p>{video['update_message']}</p>
            <p><a href="{video['url']}">View Video</a></p>
        </body>
        </html>
        """,
        personalization=personalization
    )
    
    if result.get("success"):
        logger.info(f"Direct update sent to {email}")
    else:
        logger.error(f"Error sending direct update: {result.get('error')}")
    
    return result

def main():
    """
    Run the email marketing example
    """
    logger.info("Starting email marketing example...")
    
    # Check SendGrid configuration
    if not check_sendgrid_config():
        logger.warning("SendGrid not configured, example will run in simulation mode")
    
    # Create email marketing manager
    manager = EmailCampaignManager()
    
    # Create templates, campaign, and subscribers
    templates = create_email_templates(manager)
    campaign = create_video_drip_campaign(manager, templates)
    subscribers = add_test_subscribers(manager)
    
    # Simulate video release
    enrolled = simulate_new_video_release(manager, campaign, subscribers)
    
    # Process campaigns
    process_result = process_campaigns(manager)
    
    # Send a direct update about a video
    if subscribers:
        video_update = {
            "title": "Ultimate Guide to Video Monetization",
            "url": "https://vibestream.com/videos/ultimate-monetization-guide",
            "update_message": "We've just added a bonus section about Twitch monetization strategies!"
        }
        send_direct_update(manager, subscribers[0], video_update)
    
    # Show campaign statistics
    stats = manager.get_campaign_stats(campaign.campaign_id)
    logger.info(f"Campaign stats: {stats}")
    
    logger.info("Email marketing example completed")

if __name__ == "__main__":
    main()