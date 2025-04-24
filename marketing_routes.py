"""
VibeStream - Marketing Routes
This module provides API endpoints for marketing functions 
including social media posting and email campaigns
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Union

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user

# Import Crux framework components
from crux.social import (
    SocialManager, 
    get_social_manager,
    get_auto_posting_manager, 
    create_scheduler_service
)
from crux.marketing.email_marketing import EmailCampaignManager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create blueprint
marketing_bp = Blueprint('marketing', __name__, url_prefix='/marketing')

# Initialize managers
social_manager = None
auto_posting = None
email_manager = None

def init_managers():
    """Initialize marketing managers if not already done"""
    global social_manager, auto_posting, email_manager
    
    if social_manager is None:
        social_manager = get_social_manager()
        
    if auto_posting is None:
        auto_posting = get_auto_posting_manager()
        
    if email_manager is None:
        email_manager = EmailCampaignManager()

# Helper function for admin-required routes
def admin_required(f):
    """Ensure the user is an admin"""
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            return jsonify({
                "success": False,
                "error": "Admin access required"
            }), 403
        return f(*args, **kwargs)
    return decorated_function

# Social Media Routes

@marketing_bp.route('/social/platforms', methods=['GET'])
@admin_required
def get_social_platforms():
    """Get available social media platforms"""
    init_managers()
    
    platforms = social_manager.get_available_platforms()
    
    return jsonify({
        "success": True,
        "platforms": platforms,
        "count": len(platforms)
    })

@marketing_bp.route('/social/post', methods=['POST'])
@admin_required
def create_social_post():
    """Create a social media post"""
    init_managers()
    
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
        
    # Get required fields
    post_type = data.get('type', 'text')
    content = data.get('content')
    platforms = data.get('platforms', [])
    
    if not content:
        return jsonify({"success": False, "error": "Content is required"}), 400
        
    # Create post content based on type
    if post_type == 'text':
        post_content = {
            "type": "text",
            "text": content
        }
    elif post_type == 'link':
        url = data.get('url')
        if not url:
            return jsonify({"success": False, "error": "URL is required for link posts"}), 400
            
        post_content = {
            "type": "link",
            "text": content,
            "url": url
        }
    elif post_type == 'video':
        video_id = data.get('video_id')
        video_url = data.get('video_url')
        
        if not video_id and not video_url:
            return jsonify({"success": False, "error": "Either video_id or video_url is required"}), 400
            
        post_content = {
            "type": "video",
            "text": content,
            "video_id": video_id,
            "video_url": video_url
        }
    else:
        return jsonify({"success": False, "error": f"Unsupported post type: {post_type}"}), 400
    
    # Post to specified platforms or all if none specified
    if platforms:
        results = {}
        for platform in platforms:
            result = social_manager.post_to_platform(platform, post_content)
            results[platform] = result
    else:
        results = social_manager.post_to_all(post_content)
    
    return jsonify({
        "success": True,
        "message": "Post created",
        "results": results
    })

@marketing_bp.route('/social/schedule', methods=['POST'])
@admin_required
def schedule_social_post():
    """Schedule a social media post"""
    init_managers()
    
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
        
    # Get required fields
    post_type = data.get('type', 'text')
    content = data.get('content')
    scheduled_time = data.get('scheduled_time')
    platforms = data.get('platforms', [])
    
    if not content:
        return jsonify({"success": False, "error": "Content is required"}), 400
        
    if not scheduled_time:
        return jsonify({"success": False, "error": "Scheduled time is required"}), 400
    
    # Create post content
    post_content = {"type": post_type, "text": content}
    
    # Add additional fields based on type
    if post_type == 'link':
        post_content["url"] = data.get('url')
    elif post_type == 'video':
        post_content["video_id"] = data.get('video_id')
        post_content["video_url"] = data.get('video_url')
    
    # Create the scheduler service
    scheduler = create_scheduler_service()
    
    # Schedule the post
    result = scheduler.schedule_post(post_content, scheduled_time, platforms)
    
    # Stop the scheduler (it will be restarted by the background task)
    scheduler.stop()
    
    return jsonify({
        "success": True,
        "message": "Post scheduled",
        "scheduled_time": scheduled_time,
        "result": result
    })

@marketing_bp.route('/social/scheduled', methods=['GET'])
@admin_required
def get_scheduled_posts():
    """Get scheduled social media posts"""
    init_managers()
    
    # Create the scheduler service
    scheduler = create_scheduler_service()
    
    # Get filter parameters
    status = request.args.get('status')
    limit = int(request.args.get('limit', 100))
    
    # Get scheduled posts
    posts = scheduler.get_scheduled_posts(status, limit)
    
    # Stop the scheduler
    scheduler.stop()
    
    return jsonify({
        "success": True,
        "posts": posts,
        "count": len(posts)
    })

@marketing_bp.route('/social/auto-post/video/<int:video_id>', methods=['POST'])
@admin_required
def auto_post_video(video_id):
    """Automatically post about a video to social media"""
    init_managers()
    
    # Fetch video from database
    # This should be replaced with actual database query
    # For example: video = Video.query.get(video_id)
    
    # For now, use request data
    data = request.json or {}
    
    # Create video info
    video = {
        "id": video_id,
        "title": data.get('title', f"Video {video_id}"),
        "description": data.get('description', ''),
        "url": data.get('url', f"https://vibestream.com/videos/{video_id}"),
        "thumbnail_url": data.get('thumbnail_url', '')
    }
    
    # Get platforms to post to
    platforms = data.get('platforms', [])
    
    # Post about the video
    result = auto_posting.auto_post_new_video(video, platforms)
    
    return jsonify({
        "success": True,
        "message": "Video auto-posted to social media",
        "result": result
    })

@marketing_bp.route('/social/auto-schedule/video/<int:video_id>', methods=['POST'])
@admin_required
def create_video_promotion_schedule(video_id):
    """Create a promotional schedule for a video"""
    init_managers()
    
    # Fetch video from database (replace with actual query)
    # For now, use request data
    data = request.json or {}
    
    # Create video info
    video = {
        "id": video_id,
        "title": data.get('title', f"Video {video_id}"),
        "description": data.get('description', ''),
        "url": data.get('url', f"https://vibestream.com/videos/{video_id}"),
        "thumbnail_url": data.get('thumbnail_url', '')
    }
    
    # Get platforms to post to
    platforms = data.get('platforms', [])
    
    # Create promotion schedule
    result = auto_posting.create_auto_promotion_schedule(video, platforms)
    
    return jsonify({
        "success": True,
        "message": "Video promotion schedule created",
        "result": result
    })

# Email Marketing Routes

@marketing_bp.route('/email/status', methods=['GET'])
@admin_required
def get_email_status():
    """Get email marketing configuration status"""
    init_managers()
    
    is_configured = email_manager.is_configured()
    
    return jsonify({
        "success": True,
        "configured": is_configured,
        "provider": "SendGrid"
    })

@marketing_bp.route('/email/templates', methods=['GET'])
@admin_required
def get_email_templates():
    """Get available email templates"""
    init_managers()
    
    templates = []
    for template_id, template in email_manager.templates.items():
        templates.append(template.to_dict())
    
    return jsonify({
        "success": True,
        "templates": templates,
        "count": len(templates)
    })

@marketing_bp.route('/email/templates', methods=['POST'])
@admin_required
def create_email_template():
    """Create a new email template"""
    init_managers()
    
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
    
    # Get template data
    subject = data.get('subject')
    body_html = data.get('body_html')
    body_text = data.get('body_text')
    name = data.get('name')
    description = data.get('description')
    
    if not subject:
        return jsonify({"success": False, "error": "Subject is required"}), 400
        
    if not body_html and not body_text:
        return jsonify({"success": False, "error": "Either HTML or text content is required"}), 400
    
    # Create template
    template = email_manager.create_template(
        subject=subject,
        body_html=body_html,
        body_text=body_text,
        name=name,
        description=description
    )
    
    if not template:
        return jsonify({"success": False, "error": "Failed to create template"}), 500
    
    return jsonify({
        "success": True,
        "message": "Template created",
        "template": template.to_dict()
    })

@marketing_bp.route('/email/campaigns', methods=['GET'])
@admin_required
def get_email_campaigns():
    """Get available email campaigns"""
    init_managers()
    
    campaigns = email_manager.list_campaigns()
    
    return jsonify({
        "success": True,
        "campaigns": campaigns,
        "count": len(campaigns)
    })

@marketing_bp.route('/email/campaigns', methods=['POST'])
@admin_required
def create_email_campaign():
    """Create a new email campaign"""
    init_managers()
    
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
    
    # Get campaign data
    name = data.get('name')
    description = data.get('description')
    
    if not name:
        return jsonify({"success": False, "error": "Name is required"}), 400
    
    # Create campaign
    campaign = email_manager.create_campaign(
        name=name,
        description=description
    )
    
    return jsonify({
        "success": True,
        "message": "Campaign created",
        "campaign": campaign.to_dict()
    })

@marketing_bp.route('/email/campaigns/<campaign_id>/steps', methods=['POST'])
@admin_required
def add_campaign_step(campaign_id):
    """Add a step to an email campaign"""
    init_managers()
    
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
    
    # Get step data
    template_id = data.get('template_id')
    delay_days = int(data.get('delay_days', 0))
    delay_hours = int(data.get('delay_hours', 0))
    name = data.get('name')
    conditions = data.get('conditions')
    
    if not template_id:
        return jsonify({"success": False, "error": "Template ID is required"}), 400
    
    # Add step
    result = email_manager.add_campaign_step(
        campaign_id=campaign_id,
        template_id=template_id,
        delay_days=delay_days,
        delay_hours=delay_hours,
        name=name,
        conditions=conditions
    )
    
    if not result.get('success'):
        return jsonify(result), 400
    
    return jsonify(result)

@marketing_bp.route('/email/subscribers', methods=['GET'])
@admin_required
def get_subscribers():
    """Get email subscribers"""
    init_managers()
    
    subscribers = email_manager.list_subscribers()
    
    return jsonify({
        "success": True,
        "subscribers": subscribers,
        "count": len(subscribers)
    })

@marketing_bp.route('/email/subscribers', methods=['POST'])
@admin_required
def add_subscriber():
    """Add a new email subscriber"""
    init_managers()
    
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
    
    # Get subscriber data
    email = data.get('email')
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    attributes = data.get('attributes')
    subscription_source = data.get('subscription_source', 'api')
    
    if not email:
        return jsonify({"success": False, "error": "Email is required"}), 400
    
    # Add subscriber
    result = email_manager.add_subscriber(
        email=email,
        first_name=first_name,
        last_name=last_name,
        attributes=attributes,
        subscription_source=subscription_source
    )
    
    if not result.get('success'):
        return jsonify(result), 400
    
    return jsonify(result)

@marketing_bp.route('/email/campaigns/<campaign_id>/enroll', methods=['POST'])
@admin_required
def enroll_in_campaign(campaign_id):
    """Enroll subscribers in an email campaign"""
    init_managers()
    
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
    
    # Get enrollment data
    emails = data.get('emails', [])
    start_time = data.get('start_time')
    
    if not emails:
        return jsonify({"success": False, "error": "At least one email is required"}), 400
    
    # Enroll subscribers
    results = []
    for email in emails:
        result = email_manager.enroll_in_campaign(
            email=email,
            campaign_id=campaign_id,
            start_time=start_time
        )
        results.append(result)
    
    # Count successes
    success_count = sum(1 for r in results if r.get('success'))
    
    return jsonify({
        "success": True,
        "message": f"{success_count} subscribers enrolled in campaign",
        "results": results
    })

@marketing_bp.route('/email/video/<int:video_id>/notify', methods=['POST'])
@admin_required
def notify_about_video(video_id):
    """Send email notifications about a video"""
    init_managers()
    
    data = request.json or {}
    
    # Get campaign and subscriber information
    campaign_id = data.get('campaign_id')
    emails = data.get('emails', [])
    
    # Fetch video from database (replace with actual query)
    # For now, use request data
    video = {
        "id": video_id,
        "title": data.get('title', f"Video {video_id}"),
        "description": data.get('description', ''),
        "url": data.get('url', f"https://vibestream.com/videos/{video_id}"),
        "thumbnail_url": data.get('thumbnail_url', '')
    }
    
    # If campaign ID is provided, use campaign
    if campaign_id:
        # Update subscriber attributes with video info
        for email in emails:
            subscriber = email_manager.get_subscriber(email)
            if subscriber:
                subscriber.attributes.update(video)
                
                # Enroll in campaign
                result = email_manager.enroll_in_campaign(
                    email=email,
                    campaign_id=campaign_id
                )
        
        # Process campaign emails
        email_manager.process_drip_campaigns()
        
        return jsonify({
            "success": True,
            "message": f"Subscribers enrolled in video notification campaign",
            "campaign_id": campaign_id,
            "subscriber_count": len(emails)
        })
    
    # If no campaign, send direct emails
    results = []
    for email in emails:
        # Get subscriber
        subscriber = email_manager.get_subscriber(email)
        if not subscriber:
            continue
            
        # Add video info to personalization
        personalization = subscriber.get_personalization()
        personalization.update(video)
        
        # Send email using new video template
        for template_id, template in email_manager.templates.items():
            if 'new video' in template.name.lower():
                result = email_manager.send_single_email(
                    to_email=email,
                    subject=f"New Video: {video['title']}",
                    template_id=template_id,
                    personalization=personalization
                )
                results.append(result)
                break
    
    # Count successes
    success_count = sum(1 for r in results if r.get('success'))
    
    return jsonify({
        "success": True,
        "message": f"Sent {success_count} direct video notifications",
        "results": results
    })

@marketing_bp.route('/email/send-test', methods=['POST'])
@admin_required
def send_test_email():
    """Send a test email"""
    init_managers()
    
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
    
    # Get email data
    to_email = data.get('to_email')
    subject = data.get('subject')
    html_content = data.get('html_content')
    text_content = data.get('text_content')
    template_id = data.get('template_id')
    personalization = data.get('personalization')
    
    if not to_email:
        return jsonify({"success": False, "error": "To email is required"}), 400
    
    # Send test email
    if template_id:
        result = email_manager.send_test_email(
            to_email=to_email,
            template_id=template_id,
            personalization=personalization
        )
    else:
        if not subject:
            return jsonify({"success": False, "error": "Subject is required"}), 400
            
        if not html_content and not text_content:
            return jsonify({"success": False, "error": "Content is required"}), 400
            
        result = email_manager.send_single_email(
            to_email=to_email,
            subject=subject,
            html_content=html_content,
            text_content=text_content
        )
    
    return jsonify(result)

@marketing_bp.route('/email/process', methods=['POST'])
@admin_required
def process_email_campaigns():
    """Process pending email campaigns"""
    init_managers()
    
    result = email_manager.process_drip_campaigns()
    
    return jsonify(result)

@marketing_bp.route('/email/stats', methods=['GET'])
@admin_required
def get_email_stats():
    """Get email campaign statistics"""
    init_managers()
    
    campaign_id = request.args.get('campaign_id')
    
    stats = email_manager.get_campaign_stats(campaign_id)
    
    return jsonify({
        "success": True,
        "stats": stats
    })

# Register the blueprint
def register_routes(app):
    """Register marketing routes with the app"""
    app.register_blueprint(marketing_bp)
    logger.info("Marketing routes registered")