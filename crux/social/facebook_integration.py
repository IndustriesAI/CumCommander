"""
VibeStream - Facebook Integration
This module handles posting content to Facebook Pages
"""

import os
import logging
import requests
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

class FacebookIntegration:
    """
    Integration with Facebook platform for social media sharing
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Facebook integration with API credentials
        
        Args:
            config (dict, optional): Configuration dictionary with Facebook API keys
        """
        self.config = config or {}
        
        # Get API credentials from config or environment variables
        self.app_id = self.config.get('FACEBOOK_APP_ID', os.environ.get('FACEBOOK_APP_ID', ''))
        self.app_secret = self.config.get('FACEBOOK_APP_SECRET', os.environ.get('FACEBOOK_APP_SECRET', ''))
        self.page_id = self.config.get('FACEBOOK_PAGE_ID', os.environ.get('FACEBOOK_PAGE_ID', ''))
        self.page_access_token = self.config.get('FACEBOOK_PAGE_ACCESS_TOKEN', os.environ.get('FACEBOOK_PAGE_ACCESS_TOKEN', ''))
        
        # API base URL
        self.api_url = "https://graph.facebook.com/v18.0"  # Using latest API version
        
    def is_configured(self) -> bool:
        """
        Check if Facebook integration is properly configured
        
        Returns:
            bool: True if configured, False otherwise
        """
        return all([self.app_id, self.app_secret, self.page_id, self.page_access_token])
    
    def post_text(self, text: str) -> Dict[str, Any]:
        """
        Post a text update to a Facebook Page
        
        Args:
            text (str): Text content to post
            
        Returns:
            dict: Response with status information
        """
        if not self.is_configured():
            return {"success": False, "error": "Facebook API not configured"}
            
        if not text:
            return {"success": False, "error": "Text content is required"}
            
        endpoint = f"{self.api_url}/{self.page_id}/feed"
        
        params = {
            "message": text,
            "access_token": self.page_access_token
        }
        
        try:
            response = requests.post(endpoint, params=params)
            response.raise_for_status()
            result = response.json()
            
            if "id" in result:
                post_id = result["id"]
                return {
                    "success": True,
                    "post_id": post_id,
                    "url": f"https://facebook.com/{post_id}"
                }
            else:
                return {"success": False, "error": "No post ID returned"}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error posting to Facebook: {e}")
            return {"success": False, "error": str(e)}
    
    def post_with_media(self, text: str, media_url: str, media_type: str = "photo") -> Dict[str, Any]:
        """
        Post an update with media attachment to Facebook Page
        
        Args:
            text (str): Text content to post
            media_url (str): URL of media to post
            media_type (str): Type of media ('photo' or 'video')
            
        Returns:
            dict: Response with status information
        """
        if not self.is_configured():
            return {"success": False, "error": "Facebook API not configured"}
            
        if not text:
            return {"success": False, "error": "Text content is required"}
            
        if not media_url:
            return {"success": False, "error": "Media URL is required"}
            
        # Determine the endpoint based on media type
        if media_type.lower() == "photo":
            endpoint = f"{self.api_url}/{self.page_id}/photos"
        elif media_type.lower() == "video":
            endpoint = f"{self.api_url}/{self.page_id}/videos"
        else:
            return {"success": False, "error": f"Unsupported media type: {media_type}"}
            
        params = {
            "message": text,
            "url": media_url,
            "access_token": self.page_access_token
        }
        
        try:
            response = requests.post(endpoint, params=params)
            response.raise_for_status()
            result = response.json()
            
            if "id" in result or "post_id" in result:
                post_id = result.get("id", result.get("post_id"))
                return {
                    "success": True,
                    "post_id": post_id,
                    "url": f"https://facebook.com/{post_id}"
                }
            else:
                return {"success": False, "error": "No post ID returned"}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error posting to Facebook with media: {e}")
            return {"success": False, "error": str(e)}
    
    def post_link(self, text: str, link_url: str, title: Optional[str] = None, description: Optional[str] = None, picture: Optional[str] = None) -> Dict[str, Any]:
        """
        Post a link with preview to Facebook Page
        
        Args:
            text (str): Text content to post
            link_url (str): URL to share
            title (str, optional): Title for the link
            description (str, optional): Description for the link
            picture (str, optional): URL to image for the link preview
            
        Returns:
            dict: Response with status information
        """
        if not self.is_configured():
            return {"success": False, "error": "Facebook API not configured"}
            
        if not link_url:
            return {"success": False, "error": "Link URL is required"}
            
        endpoint = f"{self.api_url}/{self.page_id}/feed"
        
        params = {
            "message": text,
            "link": link_url,
            "access_token": self.page_access_token
        }
        
        # Add optional parameters if provided
        if title:
            params["name"] = title
            
        if description:
            params["description"] = description
            
        if picture:
            params["picture"] = picture
            
        try:
            response = requests.post(endpoint, params=params)
            response.raise_for_status()
            result = response.json()
            
            if "id" in result:
                post_id = result["id"]
                return {
                    "success": True,
                    "post_id": post_id,
                    "url": f"https://facebook.com/{post_id}"
                }
            else:
                return {"success": False, "error": "No post ID returned"}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error posting link to Facebook: {e}")
            return {"success": False, "error": str(e)}
            
    def post_video_content(self, video_url: str, title: str, description: Optional[str] = None, thumbnail_url: Optional[str] = None) -> Dict[str, Any]:
        """
        Post video content to Facebook
        
        Args:
            video_url (str): URL to the video content
            title (str): Title of the video
            description (str, optional): Description of the video
            thumbnail_url (str, optional): URL to thumbnail image
            
        Returns:
            dict: Response with status information
        """
        # Create a complete message
        text = title
        if description:
            text += f"\n\n{description}"
            
        return self.post_link(
            text=text,
            link_url=video_url,
            title=title,
            description=description,
            picture=thumbnail_url
        )