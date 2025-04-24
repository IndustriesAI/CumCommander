"""
VibeStream - Social Media Auto-Posting
This module provides automated posting capabilities for the social media subsystem
"""

import os
import json
import time
import logging
import random
import schedule
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime, timedelta

from .social_manager import SocialManager

logger = logging.getLogger(__name__)

class AutoPostingManager:
    """
    Manager for automated social media posting
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the auto-posting manager
        
        Args:
            config (dict, optional): Configuration dictionary with API credentials
        """
        self.config = config or {}
        self.social_manager = SocialManager(config)
        
        # Directory for storing scheduled posts
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        self.schedule_file = os.path.join(self.data_dir, "scheduled_posts.json")
        self.templates_file = os.path.join(self.data_dir, "post_templates.json")
        
        # Create data directory if it doesn't exist
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
        # Initialize schedule system
        self._init_schedule_system()
        
        # Load existing schedules
        self._load_scheduled_posts()
        
        # Templates for post content generation
        self._load_templates()
        
    def _init_schedule_system(self) -> None:
        """
        Initialize scheduling system
        """
        # Clear any existing jobs
        schedule.clear()
        
        # Add default schedules for periodic posting
        schedule.every().day.at("09:00").do(self._run_scheduled_post, 'daily_morning')
        schedule.every().day.at("17:00").do(self._run_scheduled_post, 'daily_evening')
        schedule.every().week.at("12:00").do(self._run_scheduled_post, 'weekly_digest')
        
        logger.info("Auto-posting schedule system initialized")
        
    def _load_scheduled_posts(self) -> None:
        """
        Load scheduled posts from storage
        """
        self.scheduled_posts = {}
        
        if os.path.exists(self.schedule_file):
            try:
                with open(self.schedule_file, 'r') as f:
                    self.scheduled_posts = json.load(f)
                logger.info(f"Loaded {len(self.scheduled_posts)} scheduled posts")
            except Exception as e:
                logger.error(f"Error loading scheduled posts: {e}")
                self.scheduled_posts = {}
    
    def _save_scheduled_posts(self) -> None:
        """
        Save scheduled posts to storage
        """
        try:
            with open(self.schedule_file, 'w') as f:
                json.dump(self.scheduled_posts, f, indent=2)
            logger.info(f"Saved {len(self.scheduled_posts)} scheduled posts")
        except Exception as e:
            logger.error(f"Error saving scheduled posts: {e}")
    
    def _load_templates(self) -> None:
        """
        Load post templates
        """
        self.templates = {
            "new_video": [
                "Check out our latest video: {title}. {url}",
                "New video alert! {title} is now available to watch. {url}",
                "We just uploaded a new video: {title}. Watch now: {url}",
                "Just added to our collection: {title}. {url}",
                "Fresh content: {title} is ready to watch! {url}"
            ],
            "trending_video": [
                "This video is trending right now: {title}. {url}",
                "Everyone's watching {title} right now! Check it out: {url}",
                "Our trending pick: {title}. See why everyone loves it: {url}",
                "Going viral: {title} is gaining views fast! {url}",
                "Don't miss what everyone's talking about: {title}. {url}"
            ],
            "weekly_digest": [
                "This week's top videos on VibeStream: {titles}. Visit our site for more!",
                "Weekly roundup: {titles}. Find these and more on our platform!",
                "This week's must-watch content: {titles}. Visit us for the full collection!",
                "Catch up on this week's trending videos: {titles}. More waiting for you!",
                "Our weekly favorites: {titles}. Check out these trending videos now!"
            ]
        }
        
        # Try to load custom templates if they exist
        if os.path.exists(self.templates_file):
            try:
                with open(self.templates_file, 'r') as f:
                    custom_templates = json.load(f)
                    # Merge with defaults, keeping custom templates
                    for template_type, templates in custom_templates.items():
                        if template_type in self.templates:
                            self.templates[template_type].extend(templates)
                        else:
                            self.templates[template_type] = templates
                logger.info("Loaded custom post templates")
            except Exception as e:
                logger.error(f"Error loading custom templates: {e}")
    
    def _save_templates(self) -> None:
        """
        Save post templates
        """
        try:
            with open(self.templates_file, 'w') as f:
                json.dump(self.templates, f, indent=2)
            logger.info("Saved post templates")
        except Exception as e:
            logger.error(f"Error saving templates: {e}")
    
    def add_template(self, template_type: str, template: str) -> Dict[str, Any]:
        """
        Add a new post template
        
        Args:
            template_type (str): Type of template (e.g., 'new_video', 'trending_video')
            template (str): Template text with placeholders
            
        Returns:
            dict: Status information
        """
        if not template_type or not template:
            return {"success": False, "error": "Template type and template text are required"}
            
        if template_type not in self.templates:
            self.templates[template_type] = []
            
        self.templates[template_type].append(template)
        self._save_templates()
        
        return {
            "success": True,
            "message": f"Added template to '{template_type}' category"
        }
    
    def schedule_post(self, content: Dict[str, Any], scheduled_time: str, platforms: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Schedule a post for a specific time
        
        Args:
            content (dict): Content to post
            scheduled_time (str): ISO format timestamp for when to post
            platforms (list, optional): Platforms to post to
            
        Returns:
            dict: Status information
        """
        if not content:
            return {"success": False, "error": "Content is required"}
            
        if not scheduled_time:
            return {"success": False, "error": "Scheduled time is required"}
            
        # Validate the scheduled time
        try:
            scheduled_datetime = datetime.fromisoformat(scheduled_time)
            if scheduled_datetime < datetime.now():
                return {"success": False, "error": "Scheduled time must be in the future"}
        except ValueError:
            return {"success": False, "error": "Invalid datetime format. Use ISO format (YYYY-MM-DDTHH:MM:SS)"}
        
        # Create a unique ID for this scheduled post
        post_id = f"scheduled_{int(time.time())}_{hash(str(content))}"
        
        # Store the scheduled post
        self.scheduled_posts[post_id] = {
            "id": post_id,
            "content": content,
            "scheduled_time": scheduled_time,
            "platforms": platforms,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        self._save_scheduled_posts()
        
        # Set up the schedule
        self._setup_dynamic_schedule()
        
        return {
            "success": True,
            "post_id": post_id,
            "scheduled_time": scheduled_time,
            "message": "Post scheduled successfully"
        }
    
    def _setup_dynamic_schedule(self) -> None:
        """
        Set up dynamic schedules based on scheduled posts
        """
        # Clear any previous dynamic schedules
        for job in schedule.get_jobs():
            if hasattr(job, 'tag') and job.tag.startswith('dynamic_'):
                schedule.cancel_job(job)
        
        # Add scheduled posts to the schedule
        for post_id, post_data in self.scheduled_posts.items():
            if post_data.get("status") == "pending":
                scheduled_time = datetime.fromisoformat(post_data["scheduled_time"])
                if scheduled_time > datetime.now():
                    schedule_time = scheduled_time.strftime("%H:%M")
                    
                    # Get the day of the week (0-6, where 0 is Monday)
                    day_of_week = scheduled_time.weekday()
                    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
                    day_name = days[day_of_week]
                    
                    # If it's today, schedule a one-time job
                    if scheduled_time.date() == datetime.now().date():
                        job = schedule.every().day.at(schedule_time).do(
                            self._execute_scheduled_post, post_id
                        )
                        if job:
                            job.tag = f'dynamic_{post_id}'
                    # If it's for a future date, schedule for specific day
                    else:
                        # Get the scheduler for the specific day
                        day_scheduler = getattr(schedule.every(), day_name)
                        if day_scheduler:
                            job = day_scheduler.at(schedule_time).do(
                                self._execute_scheduled_post, post_id
                            )
                            if job:
                                job.tag = f'dynamic_{post_id}'
        
        logger.info(f"Set up dynamic schedules for {len(self.scheduled_posts)} posts")
    
    def _execute_scheduled_post(self, post_id: str) -> None:
        """
        Execute a scheduled post
        
        Args:
            post_id (str): ID of the post to execute
        """
        if post_id not in self.scheduled_posts:
            logger.warning(f"Scheduled post not found: {post_id}")
            return
            
        post_data = self.scheduled_posts[post_id]
        if post_data.get("status") != "pending":
            logger.warning(f"Scheduled post {post_id} is not pending")
            return
            
        content = post_data.get("content", {})
        platforms = post_data.get("platforms")
        
        logger.info(f"Executing scheduled post {post_id}")
        
        # Post to platforms
        results = self.social_manager.post_to_all(content, platforms)
        
        # Update status
        success = all(result.get("success", False) for result in results.values())
        self.scheduled_posts[post_id].update({
            "status": "completed" if success else "failed",
            "executed_at": datetime.now().isoformat(),
            "results": results
        })
        
        self._save_scheduled_posts()
        
        # Clean up the schedule
        self._setup_dynamic_schedule()
    
    def _run_scheduled_post(self, schedule_type: str) -> None:
        """
        Run a scheduled post based on type
        
        Args:
            schedule_type (str): Type of schedule ('daily_morning', 'daily_evening', etc.)
        """
        logger.info(f"Running scheduled post for {schedule_type}")
        
        if schedule_type == 'daily_morning':
            self._post_daily_highlight()
        elif schedule_type == 'daily_evening':
            self._post_trending_video()
        elif schedule_type == 'weekly_digest':
            self._post_weekly_digest()
    
    def _get_random_template(self, template_type: str) -> str:
        """
        Get a random template of the specified type
        
        Args:
            template_type (str): Type of template
            
        Returns:
            str: Template text
        """
        templates = self.templates.get(template_type, ["Check out this content: {title}. {url}"])
        return random.choice(templates)
    
    def _post_daily_highlight(self) -> Dict[str, Any]:
        """
        Post a daily highlighted video
        
        Returns:
            dict: Status information
        """
        # This would typically fetch a video from the database
        # For now, we'll create a placeholder
        video = {
            "title": "Daily Featured Video",
            "url": "https://vibestream.com/videos/featured",
            "thumbnail_url": "https://vibestream.com/thumbnails/featured.jpg",
            "description": "Our featured video of the day"
        }
        
        template = self._get_random_template("new_video")
        message = template.format(title=video["title"], url=video["url"])
        
        content = {
            "type": "link",
            "text": message,
            "link_url": video["url"],
            "title": video["title"],
            "description": video["description"],
            "picture": video["thumbnail_url"]
        }
        
        # Post to all available platforms
        results = self.social_manager.post_to_all(content)
        
        return {
            "success": True,
            "message": "Posted daily highlight",
            "results": results
        }
    
    def _post_trending_video(self) -> Dict[str, Any]:
        """
        Post a trending video
        
        Returns:
            dict: Status information
        """
        # This would typically fetch trending videos from the database
        # For now, we'll create a placeholder
        video = {
            "title": "Trending Video",
            "url": "https://vibestream.com/videos/trending",
            "thumbnail_url": "https://vibestream.com/thumbnails/trending.jpg",
            "description": "Currently trending on VibeStream"
        }
        
        template = self._get_random_template("trending_video")
        message = template.format(title=video["title"], url=video["url"])
        
        content = {
            "type": "link",
            "text": message,
            "link_url": video["url"],
            "title": video["title"],
            "description": video["description"],
            "picture": video["thumbnail_url"]
        }
        
        # Post to all available platforms
        results = self.social_manager.post_to_all(content)
        
        return {
            "success": True,
            "message": "Posted trending video",
            "results": results
        }
    
    def _post_weekly_digest(self) -> Dict[str, Any]:
        """
        Post a weekly digest of videos
        
        Returns:
            dict: Status information
        """
        # This would typically fetch top videos of the week from the database
        # For now, we'll create a placeholder
        videos = [
            {"title": "Top Video 1", "url": "https://vibestream.com/videos/1"},
            {"title": "Top Video 2", "url": "https://vibestream.com/videos/2"},
            {"title": "Top Video 3", "url": "https://vibestream.com/videos/3"}
        ]
        
        # Create a comma-separated list of video titles
        titles = ", ".join([video["title"] for video in videos])
        
        template = self._get_random_template("weekly_digest")
        message = template.format(titles=titles)
        
        content = {
            "type": "text",
            "text": message
        }
        
        # Post to all available platforms
        results = self.social_manager.post_to_all(content)
        
        return {
            "success": True,
            "message": "Posted weekly digest",
            "results": results
        }
    
    def auto_post_new_video(self, video: Dict[str, Any]) -> Dict[str, Any]:
        """
        Automatically post about a new video
        
        Args:
            video (dict): Video information
            
        Returns:
            dict: Status information
        """
        if not video or not video.get("title") or not video.get("url"):
            return {"success": False, "error": "Valid video information required"}
            
        template = self._get_random_template("new_video")
        message = template.format(title=video["title"], url=video["url"])
        
        content = {
            "type": "link",
            "text": message,
            "link_url": video["url"],
            "title": video["title"],
            "description": video.get("description", ""),
            "picture": video.get("thumbnail_url", "")
        }
        
        # Post to all available platforms
        results = self.social_manager.post_to_all(content)
        
        return {
            "success": True,
            "message": "Auto-posted new video",
            "results": results
        }
    
    def run_pending_tasks(self) -> None:
        """
        Run all pending scheduled tasks - call this method regularly
        """
        schedule.run_pending()
    
    def create_auto_promotion_schedule(self, video: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a full promotion schedule for a video
        
        Args:
            video (dict): Video information
            
        Returns:
            dict: Status information
        """
        if not video or not video.get("title") or not video.get("url"):
            return {"success": False, "error": "Valid video information required"}
            
        now = datetime.now()
        
        # Schedule immediate announcement
        content_immediate = {
            "type": "link",
            "text": f"Just uploaded: {video['title']}. Check it out! {video['url']}",
            "link_url": video["url"],
            "title": video["title"],
            "description": video.get("description", ""),
            "picture": video.get("thumbnail_url", "")
        }
        
        # Schedule a reminder for tomorrow
        tomorrow = now + timedelta(days=1)
        tomorrow_time = tomorrow.replace(hour=12, minute=0, second=0).isoformat()
        content_tomorrow = {
            "type": "link",
            "text": f"In case you missed it yesterday: {video['title']}. {video['url']}",
            "link_url": video["url"],
            "title": video["title"],
            "description": video.get("description", ""),
            "picture": video.get("thumbnail_url", "")
        }
        
        # Schedule a weekend reminder
        days_to_weekend = (5 - now.weekday()) % 7  # 0=Monday, 6=Sunday; we target Saturday
        if days_to_weekend == 0:
            days_to_weekend = 7  # If today is Saturday, schedule for next Saturday
        
        weekend = now + timedelta(days=days_to_weekend)
        weekend_time = weekend.replace(hour=17, minute=0, second=0).isoformat()
        content_weekend = {
            "type": "link",
            "text": f"Weekend watch: {video['title']}. Perfect for your weekend viewing! {video['url']}",
            "link_url": video["url"],
            "title": video["title"],
            "description": video.get("description", ""),
            "picture": video.get("thumbnail_url", "")
        }
        
        # Post immediate announcement
        immediate_result = self.social_manager.post_to_all(content_immediate)
        
        # Schedule future posts
        tomorrow_result = self.schedule_post(content_tomorrow, tomorrow_time)
        weekend_result = self.schedule_post(content_weekend, weekend_time)
        
        return {
            "success": True,
            "message": "Created auto-promotion schedule",
            "immediate_post": immediate_result,
            "tomorrow_reminder": tomorrow_result,
            "weekend_reminder": weekend_result
        }
    
    def cancel_scheduled_post(self, post_id: str) -> Dict[str, Any]:
        """
        Cancel a scheduled post
        
        Args:
            post_id (str): ID of the post to cancel
            
        Returns:
            dict: Status information
        """
        if post_id not in self.scheduled_posts:
            return {"success": False, "error": "Scheduled post not found"}
            
        self.scheduled_posts[post_id]["status"] = "cancelled"
        self._save_scheduled_posts()
        
        # Update the schedule
        self._setup_dynamic_schedule()
        
        return {
            "success": True,
            "message": f"Cancelled scheduled post {post_id}"
        }
    
    def get_scheduled_posts(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get all scheduled posts, optionally filtered by status
        
        Args:
            status (str, optional): Filter by status ('pending', 'completed', 'failed', 'cancelled')
            
        Returns:
            list: List of scheduled posts
        """
        posts = list(self.scheduled_posts.values())
        
        if status:
            posts = [p for p in posts if p.get("status") == status]
            
        # Sort by scheduled time
        posts.sort(key=lambda p: p.get("scheduled_time", ""), reverse=False)
        
        return posts