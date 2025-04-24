"""
VibeStream - Optimized Social Media Auto-Posting
This module provides efficient automated posting capabilities for the social media subsystem
"""

import os
import json
import time
import logging
from typing import Dict, Any, List, Optional, Set, Tuple
from datetime import datetime, timedelta
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor, as_completed

from .social_manager import SocialManager

logger = logging.getLogger(__name__)

class OptimizedAutoPostingManager:
    """
    Optimized manager for automated social media posting
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the optimized auto-posting manager
        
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
            
        # In-memory cache for scheduled posts
        self._scheduled_posts_cache = {}
        self._templates_cache = {}
        self._last_load_time = 0
        self._cache_ttl = 60  # seconds
        
        # Thread pool for parallel posting
        self._executor = ThreadPoolExecutor(max_workers=3)
        
        # Load templates and scheduled posts
        self._load_templates()
        self._load_scheduled_posts()
    
    def _ensure_cache_fresh(self) -> None:
        """
        Ensure the cache is fresh by reloading if needed
        """
        current_time = time.time()
        if current_time - self._last_load_time > self._cache_ttl:
            self._load_templates()
            self._load_scheduled_posts()
            self._last_load_time = current_time
    
    def _load_scheduled_posts(self) -> None:
        """
        Load scheduled posts from storage with caching
        """
        if os.path.exists(self.schedule_file):
            try:
                with open(self.schedule_file, 'r') as f:
                    self._scheduled_posts_cache = json.load(f)
                logger.info(f"Loaded {len(self._scheduled_posts_cache)} scheduled posts")
            except Exception as e:
                logger.error(f"Error loading scheduled posts: {e}")
                self._scheduled_posts_cache = {}
        else:
            self._scheduled_posts_cache = {}
    
    def _save_scheduled_posts(self) -> None:
        """
        Save scheduled posts to storage
        """
        try:
            with open(self.schedule_file, 'w') as f:
                json.dump(self._scheduled_posts_cache, f, indent=2)
            logger.info(f"Saved {len(self._scheduled_posts_cache)} scheduled posts")
        except Exception as e:
            logger.error(f"Error saving scheduled posts: {e}")
    
    def _load_templates(self) -> None:
        """
        Load post templates with caching
        """
        # Default templates
        self._templates_cache = {
            "new_video": [
                "Check out our latest video: {title}. {url}",
                "New video alert! {title} is now available to watch. {url}"
            ],
            "trending_video": [
                "This video is trending right now: {title}. {url}",
                "Everyone's watching {title} right now! Check it out: {url}"
            ],
            "weekly_digest": [
                "This week's top videos on VibeStream: {titles}. Visit our site for more!",
                "Weekly roundup: {titles}. Find these and more on our platform!"
            ]
        }
        
        # Try to load custom templates if they exist
        if os.path.exists(self.templates_file):
            try:
                with open(self.templates_file, 'r') as f:
                    custom_templates = json.load(f)
                    # Merge with defaults, keeping custom templates
                    for template_type, templates in custom_templates.items():
                        if template_type in self._templates_cache:
                            self._templates_cache[template_type].extend(templates)
                        else:
                            self._templates_cache[template_type] = templates
                logger.info("Loaded custom post templates")
            except Exception as e:
                logger.error(f"Error loading custom templates: {e}")
    
    def _save_templates(self) -> None:
        """
        Save post templates
        """
        try:
            with open(self.templates_file, 'w') as f:
                json.dump(self._templates_cache, f, indent=2)
            logger.info("Saved post templates")
        except Exception as e:
            logger.error(f"Error saving templates: {e}")
    
    @lru_cache(maxsize=32)
    def _get_template(self, template_type: str, index: int = 0) -> str:
        """
        Get a template of the specified type with caching
        
        Args:
            template_type (str): Type of template
            index (int): Index of template to use (for deterministic selection)
            
        Returns:
            str: Template text
        """
        templates = self._templates_cache.get(template_type, ["Check out this content: {title}. {url}"])
        return templates[index % len(templates)]
    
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
        
        # Ensure cache is fresh
        self._ensure_cache_fresh()
        
        # Create a unique ID for this scheduled post
        post_id = f"scheduled_{int(time.time())}_{hash(str(content)[:100])}"
        
        # Store the scheduled post
        self._scheduled_posts_cache[post_id] = {
            "id": post_id,
            "content": content,
            "scheduled_time": scheduled_time,
            "platforms": platforms,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        self._save_scheduled_posts()
        
        return {
            "success": True,
            "post_id": post_id,
            "scheduled_time": scheduled_time,
            "message": "Post scheduled successfully"
        }
    
    def _execute_scheduled_post(self, post_id: str) -> Dict[str, Any]:
        """
        Execute a scheduled post
        
        Args:
            post_id (str): ID of the post to execute
            
        Returns:
            dict: Results of the posting operation
        """
        # Ensure cache is fresh
        self._ensure_cache_fresh()
        
        if post_id not in self._scheduled_posts_cache:
            logger.warning(f"Scheduled post not found: {post_id}")
            return {"success": False, "error": "Post not found"}
            
        post_data = self._scheduled_posts_cache[post_id]
        if post_data.get("status") != "pending":
            logger.warning(f"Scheduled post {post_id} is not pending")
            return {"success": False, "error": "Post is not in pending status"}
            
        content = post_data.get("content", {})
        platforms = post_data.get("platforms")
        
        logger.info(f"Executing scheduled post {post_id}")
        
        # Post to platforms
        results = self.social_manager.post_to_all(content, platforms)
        
        # Update status
        success = all(result.get("success", False) for result in results.values())
        self._scheduled_posts_cache[post_id].update({
            "status": "completed" if success else "failed",
            "executed_at": datetime.now().isoformat(),
            "results": results
        })
        
        self._save_scheduled_posts()
        
        return {
            "success": success,
            "results": results
        }
    
    def execute_pending_posts(self) -> Dict[str, Any]:
        """
        Execute all pending posts that are due
        
        Returns:
            dict: Status information
        """
        # Ensure cache is fresh
        self._ensure_cache_fresh()
        
        now = datetime.now()
        executed_count = 0
        failed_count = 0
        futures = []
        
        # Find posts that are due
        for post_id, post_data in self._scheduled_posts_cache.items():
            if post_data.get("status") == "pending":
                try:
                    scheduled_time = datetime.fromisoformat(post_data["scheduled_time"])
                    if scheduled_time <= now:
                        # Submit to thread pool
                        future = self._executor.submit(self._execute_scheduled_post, post_id)
                        futures.append((post_id, future))
                except (ValueError, KeyError) as e:
                    logger.error(f"Error processing scheduled post {post_id}: {e}")
                    self._scheduled_posts_cache[post_id]["status"] = "failed"
                    self._scheduled_posts_cache[post_id]["error"] = str(e)
                    failed_count += 1
        
        # Wait for all executions to complete
        results = {}
        for post_id, future in futures:
            try:
                result = future.result(timeout=30)  # 30 second timeout
                results[post_id] = result
                if result.get("success", False):
                    executed_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                logger.error(f"Error executing scheduled post {post_id}: {e}")
                results[post_id] = {"success": False, "error": str(e)}
                failed_count += 1
        
        return {
            "success": True,
            "executed_count": executed_count,
            "failed_count": failed_count,
            "results": results
        }
    
    def auto_post_new_video(self, video: Dict[str, Any], platforms: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Automatically post about a new video
        
        Args:
            video (dict): Video information
            platforms (list, optional): Specific platforms to post to
            
        Returns:
            dict: Status information
        """
        if not video or not video.get("title") or not video.get("url"):
            return {"success": False, "error": "Valid video information required"}
        
        # Determine which template to use based on hash of video title for consistent results    
        template_index = hash(video.get("title", "")) % 5
        template = self._get_template("new_video", template_index)
        message = template.format(title=video["title"], url=video["url"])
        
        content = {
            "type": "link",
            "text": message,
            "link_url": video["url"],
            "title": video["title"],
            "description": video.get("description", ""),
            "picture": video.get("thumbnail_url", "")
        }
        
        # Post to specified platforms or all available
        results = self.social_manager.post_to_all(content, platforms)
        
        return {
            "success": True,
            "message": "Auto-posted new video",
            "results": results
        }
    
    def create_auto_promotion_schedule(self, video: Dict[str, Any], platforms: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Create an optimized promotion schedule for a video
        
        Args:
            video (dict): Video information
            platforms (list, optional): Specific platforms to post to
            
        Returns:
            dict: Status information
        """
        if not video or not video.get("title") or not video.get("url"):
            return {"success": False, "error": "Valid video information required"}
            
        now = datetime.now()
        schedules = []
        
        # Immediate post
        content_immediate = {
            "type": "link",
            "text": f"Just uploaded: {video['title']}. Check it out! {video['url']}",
            "link_url": video["url"],
            "title": video["title"],
            "description": video.get("description", ""),
            "picture": video.get("thumbnail_url", "")
        }
        
        # Schedule for optimal times (research shows these are good social media posting times)
        posting_times = [
            (0, 12, 0),  # Same day noon
            (1, 8, 0),   # Next day morning
            (1, 17, 30), # Next day evening
            (3, 16, 0),  # 3 days later afternoon
            (7, 10, 0)   # 1 week later morning
        ]
        
        scheduled_posts = []
        
        # Create optimized posts for each time slot using different templates
        for i, (days_offset, hour, minute) in enumerate(posting_times):
            scheduled_time = now + timedelta(days=days_offset)
            scheduled_time = scheduled_time.replace(hour=hour, minute=minute, second=0)
            
            # Get different template for each post
            template = self._get_template("new_video" if i < 3 else "trending_video", i)
            
            # Create different message for each time slot
            if i == 0:
                message = f"New upload: {video['title']}. Watch now! {video['url']}"
            elif i == 1:
                message = template.format(title=video['title'], url=video['url'])
            elif i == 2:
                message = f"In case you missed it: {video['title']}. {video['url']}"
            elif i == 3:
                message = f"Still trending: {video['title']}. Have you seen it yet? {video['url']}"
            else:
                message = f"Weekly pick: {video['title']}. Don't miss out! {video['url']}"
            
            content = {
                "type": "link",
                "text": message,
                "link_url": video["url"],
                "title": video["title"],
                "description": video.get("description", ""),
                "picture": video.get("thumbnail_url", "")
            }
            
            # Schedule the post
            result = self.schedule_post(content, scheduled_time.isoformat(), platforms)
            scheduled_posts.append(result)
        
        # Post immediate announcement
        immediate_result = self.social_manager.post_to_all(content_immediate, platforms)
        
        return {
            "success": True,
            "message": "Created optimized auto-promotion schedule",
            "immediate_post": immediate_result,
            "scheduled_posts": scheduled_posts
        }
    
    def get_scheduled_posts(self, status: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get scheduled posts, optionally filtered by status with pagination
        
        Args:
            status (str, optional): Filter by status ('pending', 'completed', 'failed', 'cancelled')
            limit (int): Maximum number of posts to return
            
        Returns:
            list: List of scheduled posts
        """
        # Ensure cache is fresh
        self._ensure_cache_fresh()
        
        posts = list(self._scheduled_posts_cache.values())
        
        if status:
            posts = [p for p in posts if p.get("status") == status]
            
        # Sort by scheduled time
        posts.sort(key=lambda p: p.get("scheduled_time", ""), reverse=False)
        
        # Apply limit
        return posts[:limit]
    
    def cancel_scheduled_post(self, post_id: str) -> Dict[str, Any]:
        """
        Cancel a scheduled post
        
        Args:
            post_id (str): ID of the post to cancel
            
        Returns:
            dict: Status information
        """
        # Ensure cache is fresh
        self._ensure_cache_fresh()
        
        if post_id not in self._scheduled_posts_cache:
            return {"success": False, "error": "Scheduled post not found"}
            
        self._scheduled_posts_cache[post_id]["status"] = "cancelled"
        self._save_scheduled_posts()
        
        return {
            "success": True,
            "message": f"Cancelled scheduled post {post_id}"
        }
    
    def bulk_cancel_scheduled_posts(self, post_ids: List[str]) -> Dict[str, Any]:
        """
        Cancel multiple scheduled posts at once
        
        Args:
            post_ids (list): IDs of posts to cancel
            
        Returns:
            dict: Status information
        """
        # Ensure cache is fresh
        self._ensure_cache_fresh()
        
        cancelled_count = 0
        not_found_count = 0
        
        for post_id in post_ids:
            if post_id in self._scheduled_posts_cache:
                self._scheduled_posts_cache[post_id]["status"] = "cancelled"
                cancelled_count += 1
            else:
                not_found_count += 1
        
        if cancelled_count > 0:
            self._save_scheduled_posts()
        
        return {
            "success": True,
            "cancelled_count": cancelled_count,
            "not_found_count": not_found_count,
            "message": f"Cancelled {cancelled_count} posts, {not_found_count} not found"
        }
    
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
        
        # Ensure cache is fresh
        self._ensure_cache_fresh()
            
        if template_type not in self._templates_cache:
            self._templates_cache[template_type] = []
            
        self._templates_cache[template_type].append(template)
        self._save_templates()
        
        # Clear the template cache to refresh with new template
        self._get_template.cache_clear()
        
        return {
            "success": True,
            "message": f"Added template to '{template_type}' category"
        }
    
    def cleanup_old_posts(self, days_old: int = 30) -> Dict[str, Any]:
        """
        Clean up old completed or failed posts
        
        Args:
            days_old (int): Remove posts older than this many days
            
        Returns:
            dict: Status information
        """
        # Ensure cache is fresh
        self._ensure_cache_fresh()
        
        cutoff_date = datetime.now() - timedelta(days=days_old)
        removed_count = 0
        
        for post_id, post_data in list(self._scheduled_posts_cache.items()):
            status = post_data.get("status")
            if status in ("completed", "failed", "cancelled"):
                try:
                    # Check if post was executed or created before cutoff
                    executed_at = post_data.get("executed_at") 
                    created_at = post_data.get("created_at")
                    
                    check_time = None
                    if executed_at:
                        check_time = datetime.fromisoformat(executed_at)
                    elif created_at:
                        check_time = datetime.fromisoformat(created_at)
                        
                    if check_time and check_time < cutoff_date:
                        del self._scheduled_posts_cache[post_id]
                        removed_count += 1
                except (ValueError, TypeError) as e:
                    logger.warning(f"Error processing date for post {post_id}: {e}")
        
        if removed_count > 0:
            self._save_scheduled_posts()
        
        return {
            "success": True,
            "removed_count": removed_count,
            "message": f"Removed {removed_count} old posts"
        }