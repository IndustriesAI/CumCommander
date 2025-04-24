"""
VibeStream - Twitter/X Integration
This module handles posting content to Twitter/X
"""

import os
import logging
import tweepy
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

class TwitterIntegration:
    """
    Integration with Twitter/X platform for social media sharing
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Twitter integration with API credentials
        
        Args:
            config (dict, optional): Configuration dictionary with Twitter API keys
        """
        self.config = config or {}
        
        # Get API credentials from config or environment variables
        self.api_key = self.config.get('TWITTER_API_KEY', os.environ.get('TWITTER_API_KEY', ''))
        self.api_secret = self.config.get('TWITTER_API_SECRET', os.environ.get('TWITTER_API_SECRET', ''))
        self.access_token = self.config.get('TWITTER_ACCESS_TOKEN', os.environ.get('TWITTER_ACCESS_TOKEN', ''))
        self.access_token_secret = self.config.get('TWITTER_ACCESS_TOKEN_SECRET', os.environ.get('TWITTER_ACCESS_TOKEN_SECRET', ''))
        
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self) -> None:
        """
        Initialize Twitter API client
        """
        if not all([self.api_key, self.api_secret, self.access_token, self.access_token_secret]):
            logger.warning("Twitter API credentials not fully configured")
            return
            
        try:
            auth = tweepy.OAuth1UserHandler(
                self.api_key, 
                self.api_secret,
                self.access_token, 
                self.access_token_secret
            )
            self.client = tweepy.API(auth)
            logger.info("Twitter API client initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing Twitter API client: {e}")
            self.client = None
    
    def is_configured(self) -> bool:
        """
        Check if Twitter integration is properly configured
        
        Returns:
            bool: True if configured, False otherwise
        """
        return self.client is not None
    
    def post_text(self, text: str) -> Dict[str, Any]:
        """
        Post a text update to Twitter
        
        Args:
            text (str): Text content to post (max 280 characters)
            
        Returns:
            dict: Response with status information
        """
        if not self.is_configured():
            return {"success": False, "error": "Twitter API not configured"}
            
        if not text:
            return {"success": False, "error": "Text content is required"}
            
        # Truncate text if needed
        if len(text) > 280:
            logger.warning(f"Truncating tweet from {len(text)} to 280 characters")
            text = text[:277] + "..."
            
        try:
            status = self.client.update_status(text)
            return {
                "success": True,
                "post_id": status.id_str,
                "url": f"https://twitter.com/user/status/{status.id_str}"
            }
        except Exception as e:
            logger.error(f"Error posting to Twitter: {e}")
            return {"success": False, "error": str(e)}
    
    def post_with_media(self, text: str, media_paths: List[str]) -> Dict[str, Any]:
        """
        Post an update with media attachments to Twitter
        
        Args:
            text (str): Text content to post (max 280 characters)
            media_paths (list): List of file paths to media files to upload
            
        Returns:
            dict: Response with status information
        """
        if not self.is_configured():
            return {"success": False, "error": "Twitter API not configured"}
            
        if not text:
            return {"success": False, "error": "Text content is required"}
            
        if not media_paths:
            return {"success": False, "error": "Media paths are required"}
            
        # Truncate text if needed
        if len(text) > 280:
            logger.warning(f"Truncating tweet from {len(text)} to 280 characters")
            text = text[:277] + "..."
            
        try:
            # Upload media files
            media_ids = []
            for media_path in media_paths[:4]:  # Twitter allows up to 4 media files
                if not os.path.exists(media_path):
                    logger.warning(f"Media file not found: {media_path}")
                    continue
                    
                media = self.client.media_upload(media_path)
                media_ids.append(media.media_id)
                
            if not media_ids:
                return {"success": False, "error": "No valid media files found"}
                
            # Post status with media
            status = self.client.update_status(text, media_ids=media_ids)
            return {
                "success": True,
                "post_id": status.id_str,
                "url": f"https://twitter.com/user/status/{status.id_str}"
            }
        except Exception as e:
            logger.error(f"Error posting to Twitter with media: {e}")
            return {"success": False, "error": str(e)}
            
    def post_video_content(self, video_url: str, title: str, thumbnail_url: Optional[str] = None) -> Dict[str, Any]:
        """
        Post video content to Twitter
        
        Args:
            video_url (str): URL to the video content
            title (str): Title of the video
            thumbnail_url (str, optional): URL to thumbnail image
            
        Returns:
            dict: Response with status information
        """
        # Build tweet text
        tweet_text = f"{title}\n\n{video_url}"
        
        # Post as text-only tweet (Twitter will automatically embed the video if URL is recognized)
        return self.post_text(tweet_text)