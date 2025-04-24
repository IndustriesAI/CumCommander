"""
VibeStream - Social Media Manager
This module coordinates posting across multiple social platforms
"""

import os
import logging
import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Union

from .twitter_integration import TwitterIntegration
from .facebook_integration import FacebookIntegration

logger = logging.getLogger(__name__)

class SocialManager:
    """
    Manager for coordinating social media posting across platforms
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize social media integrations
        
        Args:
            config (dict, optional): Configuration dictionary with API credentials
        """
        self.config = config or {}
        self.platforms = {}
        
        # Initialize integrations
        self._init_platforms()
        
        # Directory for tracking posts
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        self.posts_file = os.path.join(self.data_dir, "social_posts.json")
        
        # Create data directory if it doesn't exist
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def _init_platforms(self) -> None:
        """
        Initialize social media platform integrations
        """
        # Twitter integration
        try:
            twitter = TwitterIntegration(self.config)
            if twitter.is_configured():
                self.platforms["twitter"] = twitter
                logger.info("Twitter integration initialized")
            else:
                logger.warning("Twitter integration not properly configured")
        except Exception as e:
            logger.error(f"Error initializing Twitter integration: {e}")
        
        # Facebook integration
        try:
            facebook = FacebookIntegration(self.config)
            if facebook.is_configured():
                self.platforms["facebook"] = facebook
                logger.info("Facebook integration initialized")
            else:
                logger.warning("Facebook integration not properly configured")
        except Exception as e:
            logger.error(f"Error initializing Facebook integration: {e}")
    
    def get_available_platforms(self) -> List[str]:
        """
        Get list of available (configured) social media platforms
        
        Returns:
            list: List of platform names
        """
        return list(self.platforms.keys())
    
    def post_to_platform(self, platform: str, content: Dict[str, Any]) -> Dict[str, Any]:
        """
        Post content to a specific platform
        
        Args:
            platform (str): Platform name ('twitter', 'facebook', etc.)
            content (dict): Content to post with keys depending on content type
                           (text, media_url, title, description, etc.)
            
        Returns:
            dict: Response with status information
        """
        if platform not in self.platforms:
            return {"success": False, "error": f"Platform not available: {platform}"}
        
        platform_obj = self.platforms[platform]
        content_type = content.get("type", "text")
        
        try:
            result = None
            
            if content_type == "text":
                result = platform_obj.post_text(content.get("text", ""))
                
            elif content_type == "media":
                if platform == "twitter":
                    result = platform_obj.post_with_media(
                        content.get("text", ""), 
                        content.get("media_paths", [])
                    )
                elif platform == "facebook":
                    result = platform_obj.post_with_media(
                        content.get("text", ""),
                        content.get("media_url", ""),
                        content.get("media_type", "photo")
                    )
                    
            elif content_type == "link":
                if platform == "facebook":
                    result = platform_obj.post_link(
                        content.get("text", ""),
                        content.get("link_url", ""),
                        content.get("title"),
                        content.get("description"),
                        content.get("picture")
                    )
                elif platform == "twitter":
                    # Twitter doesn't have a separate link posting API, so use text
                    text = f"{content.get('text', '')}\n\n{content.get('link_url', '')}"
                    result = platform_obj.post_text(text)
                    
            elif content_type == "video":
                result = platform_obj.post_video_content(
                    content.get("video_url", ""),
                    content.get("title", ""),
                    content.get("description", ""),
                    content.get("thumbnail_url")
                )
                
            # Record the post if successful
            if result and result.get("success"):
                self._record_post(platform, content, result)
                
            return result or {"success": False, "error": "Unknown error"}
            
        except Exception as e:
            logger.error(f"Error posting to {platform}: {e}")
            return {"success": False, "error": str(e)}
    
    def post_to_all(self, content: Dict[str, Any], platforms: Optional[List[str]] = None) -> Dict[str, Dict[str, Any]]:
        """
        Post content to multiple platforms
        
        Args:
            content (dict): Content to post
            platforms (list, optional): List of platform names to post to. 
                                       If None, post to all available platforms.
            
        Returns:
            dict: Dictionary with platform names as keys and response dicts as values
        """
        if not platforms:
            platforms = self.get_available_platforms()
            
        results = {}
        for platform in platforms:
            if platform in self.platforms:
                results[platform] = self.post_to_platform(platform, content)
            else:
                results[platform] = {"success": False, "error": f"Platform not available: {platform}"}
                
        return results
    
    def post_video(self, video_url: str, title: str, description: str = "", thumbnail_url: Optional[str] = None, platforms: Optional[List[str]] = None) -> Dict[str, Dict[str, Any]]:
        """
        Post video content to social media platforms
        
        Args:
            video_url (str): URL to the video
            title (str): Video title
            description (str, optional): Video description
            thumbnail_url (str, optional): URL to video thumbnail
            platforms (list, optional): List of platforms to post to
            
        Returns:
            dict: Dictionary with platform names as keys and response dicts as values
        """
        content = {
            "type": "video",
            "video_url": video_url,
            "title": title,
            "description": description,
            "thumbnail_url": thumbnail_url
        }
        
        return self.post_to_all(content, platforms)
        
    def _record_post(self, platform: str, content: Dict[str, Any], result: Dict[str, Any]) -> None:
        """
        Record a successful post for tracking
        
        Args:
            platform (str): Platform name
            content (dict): Posted content
            result (dict): API response
        """
        try:
            # Load existing posts
            posts = []
            if os.path.exists(self.posts_file):
                with open(self.posts_file, 'r') as f:
                    posts = json.load(f)
            
            # Add new post
            post_record = {
                "platform": platform,
                "content_type": content.get("type", "text"),
                "timestamp": datetime.now().isoformat(),
                "post_id": result.get("post_id"),
                "url": result.get("url"),
                "content_summary": self._summarize_content(content)
            }
            
            posts.append(post_record)
            
            # Save updated posts
            with open(self.posts_file, 'w') as f:
                json.dump(posts, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error recording post: {e}")
    
    def _summarize_content(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a summary of content for recording
        
        Args:
            content (dict): Content dictionary
            
        Returns:
            dict: Summarized content
        """
        summary = {}
        
        if content.get("type") == "text":
            text = content.get("text", "")
            summary["text"] = text[:100] + ("..." if len(text) > 100 else "")
            
        elif content.get("type") == "media":
            text = content.get("text", "")
            summary["text"] = text[:100] + ("..." if len(text) > 100 else "")
            summary["has_media"] = True
            
        elif content.get("type") == "link":
            summary["text"] = content.get("title", "")
            summary["link"] = content.get("link_url", "")
            
        elif content.get("type") == "video":
            summary["title"] = content.get("title", "")
            summary["video_url"] = content.get("video_url", "")
            
        return summary
    
    def get_recent_posts(self, count: int = 10, platform: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get recent social media posts
        
        Args:
            count (int): Number of recent posts to retrieve
            platform (str, optional): Filter by platform
            
        Returns:
            list: List of post records
        """
        try:
            if not os.path.exists(self.posts_file):
                return []
                
            with open(self.posts_file, 'r') as f:
                posts = json.load(f)
                
            # Filter by platform if specified
            if platform:
                posts = [p for p in posts if p.get("platform") == platform]
                
            # Sort by timestamp (most recent first) and limit
            posts.sort(key=lambda p: p.get("timestamp", ""), reverse=True)
            return posts[:count]
            
        except Exception as e:
            logger.error(f"Error getting recent posts: {e}")
            return []

    def schedule_post(self, content: Dict[str, Any], platforms: Optional[List[str]] = None, scheduled_time: Optional[str] = None) -> Dict[str, Any]:
        """
        Schedule a post for later (placeholder - would require background task support)
        
        Args:
            content (dict): Content to post
            platforms (list, optional): Platforms to post to
            scheduled_time (str, optional): ISO format timestamp for scheduled posting
            
        Returns:
            dict: Status information
        """
        # This is a placeholder that would require Celery or another task queue
        logger.warning("Post scheduling not implemented - requires background task support")
        return {"success": False, "error": "Post scheduling not implemented"}