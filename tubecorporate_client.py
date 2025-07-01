"""
VibeStream - TubeCorporate API Client
Handles video content fetching and monetization from TubeCorporate
"""
import os
import requests
import logging
from urllib.parse import urlencode
from typing import Dict, List, Optional, Any

# Set up logging
logger = logging.getLogger(__name__)

class TubeCorporateClient:
    """Client for interacting with the TubeCorporate API"""
    
    # TubeCorporate uses domain-specific API endpoints
    # The API key should contain the domain URL
    def __init__(self, api_key: Optional[str] = None):
        """Initialize TubeCorporate API client"""
        self.api_key = api_key or os.environ.get("TUBECORPORATE_API_KEY")
        if not self.api_key:
            logger.warning("TubeCorporate API key/domain not found")
            self.base_url = None
        else:
            # API key should be in format: https://domain.com or just domain.com
            if not self.api_key.startswith('http'):
                self.base_url = f"https://{self.api_key}"
            else:
                self.base_url = self.api_key
            logger.info(f"TubeCorporate API client initialized for domain: {self.base_url}")
    
    def _make_request(self, endpoint: str, params: Optional[Dict[str, Any]] = None, method: str = "GET") -> Dict[str, Any]:
        """
        Make request to TubeCorporate API
        
        Args:
            endpoint (str): API endpoint (usually videos_feed.php)
            params (dict): Request parameters
            method (str): HTTP method
            
        Returns:
            dict: API response
        """
        if not self.base_url:
            return {"error": "TubeCorporate domain not configured"}
        
        url = f"{self.base_url}/api/{endpoint.lstrip('/')}"
        
        # Initialize params if None
        if params is None:
            params = {}
        
        try:
            if method.upper() == "GET":
                response = requests.get(url, params=params, timeout=30)
            elif method.upper() == "POST":
                response = requests.post(url, data=params, timeout=30)
            else:
                return {"error": f"Unsupported HTTP method: {method}"}
            
            response.raise_for_status()
            
            # Try to parse JSON response
            try:
                return response.json()
            except ValueError:
                return {"error": "Invalid JSON response", "content": response.text}
                
        except requests.RequestException as e:
            logger.error(f"TubeCorporate API request failed: {e}")
            return {"error": str(e)}
    
    def get_videos(self, days: int = 7, page: int = 1, limit: int = 20, 
                   sorting: str = "post_date", feed_format: str = "json1", 
                   categories: str = "", tags: str = "", promo: str = "") -> Dict[str, Any]:
        """
        Get videos from TubeCorporate using their feed API
        
        Args:
            days (int): Fetch videos from last N days
            page (int): Page number
            limit (int): Number of videos per page
            sorting (str): Sort order (post_date, rating, popularity, duration)
            feed_format (str): Output format (json1, csv, kvs)
            categories (str): Comma-separated categories
            tags (str): Comma-separated tags or search phrase
            promo (str): Promo parameter for affiliate tracking
            
        Returns:
            dict: Video list response
        """
        params = {
            "days": days,
            "p": page,
            "l": limit, 
            "sorting": sorting,
            "feed_format": feed_format,
            "csv_columns": "id|title|description|post_date|content_source|link|categories|models|duration|embed|main_screenshot|preview_url|video_url|rating|video_viewed"
        }
        
        if categories:
            params["categories"] = categories
        if tags:
            params["tags"] = tags
        if promo:
            params["promo"] = promo
        
        logger.info(f"Fetching videos from TubeCorporate - days: {days}, page {page}, limit {limit}")
        return self._make_request("videos_feed.php", params)
    
    def get_embed_feed(self, categories: str = "", promo: str = "", limit: int = 20) -> Dict[str, Any]:
        """
        Get embed feed from TubeCorporate (like the provided URL)
        
        Args:
            categories (str): Comma-separated categories (URL encoded)
            promo (str): Promo parameter for affiliate tracking
            limit (int): Number of videos to fetch
            
        Returns:
            dict: Embed feed response
        """
        # Use the admin/feeds/embed endpoint like in the provided URL
        params = {
            "l": limit,
            "feed_format": "json1"
        }
        
        if categories:
            params["categories"] = categories
        if promo:
            params["promo"] = promo
        
        logger.info(f"Fetching embed feed from TubeCorporate - categories: {categories[:50]}...")
        return self._make_request("admin/feeds/embed/", params)
    
    def get_video_details(self, video_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific video
        
        Args:
            video_id (str): TubeCorporate video ID
            
        Returns:
            dict: Video details
        """
        logger.info(f"Fetching video details for ID: {video_id}")
        return self._make_request(f"video/{video_id}")
    
    def search_videos(self, query: str, page: int = 1, limit: int = 20, 
                     days: int = 30, sorting: str = "post_date") -> Dict[str, Any]:
        """
        Search for videos on TubeCorporate using tags parameter
        
        Args:
            query (str): Search query (will be used as tags)
            page (int): Page number
            limit (int): Results per page
            days (int): Fetch videos from last N days
            sorting (str): Sort order
            
        Returns:
            dict: Search results
        """
        params = {
            "tags": query,
            "p": page,
            "l": limit,
            "days": days,
            "sorting": sorting,
            "feed_format": "json1",
            "csv_columns": "id|title|description|post_date|content_source|link|categories|models|duration|embed|main_screenshot|preview_url|video_url|rating|video_viewed"
        }
        
        logger.info(f"Searching TubeCorporate videos: '{query}'")
        return self._make_request("videos_feed.php", params)
    
    def get_categories(self) -> Dict[str, Any]:
        """
        Get available video categories
        
        Returns:
            dict: Categories list
        """
        logger.info("Fetching TubeCorporate categories")
        return self._make_request("categories")
    
    def get_videos_by_category(self, category_id: str, page: int = 1, 
                              limit: int = 20) -> Dict[str, Any]:
        """
        Get videos for a specific category
        
        Args:
            category_id (str): Category ID
            page (int): Page number
            limit (int): Results per page
            
        Returns:
            dict: Videos in category
        """
        params = {
            "page": page,
            "limit": limit
        }
        
        logger.info(f"Fetching videos for category: {category_id}")
        return self._make_request(f"category/{category_id}", params)
    
    def get_trending_videos(self, timeframe: str = "day", limit: int = 20) -> Dict[str, Any]:
        """
        Get trending videos
        
        Args:
            timeframe (str): Trending timeframe (day, week, month)
            limit (int): Number of videos to return
            
        Returns:
            dict: Trending videos
        """
        params = {
            "timeframe": timeframe,
            "limit": limit
        }
        
        logger.info(f"Fetching trending videos for timeframe: {timeframe}")
        return self._make_request("trending", params)
    
    def get_embed_code(self, video_id: str, width: int = 640, height: int = 360, 
                       autoplay: bool = False) -> Dict[str, Any]:
        """
        Get embed code for a video
        
        Args:
            video_id (str): Video ID
            width (int): Embed width
            height (int): Embed height
            autoplay (bool): Enable autoplay
            
        Returns:
            dict: Embed code response
        """
        params = {
            "width": width,
            "height": height,
            "autoplay": "1" if autoplay else "0"
        }
        
        logger.info(f"Getting embed code for video: {video_id}")
        return self._make_request(f"embed/{video_id}", params)
    
    def get_download_link(self, video_id: str, quality: str = "hd") -> Dict[str, Any]:
        """
        Get download link for a video
        
        Args:
            video_id (str): Video ID
            quality (str): Video quality (hd, sd)
            
        Returns:
            dict: Download link response
        """
        params = {
            "quality": quality
        }
        
        logger.info(f"Getting download link for video: {video_id}")
        return self._make_request(f"download/{video_id}", params)
    
    def report_view(self, video_id: str, user_ip: Optional[str] = None) -> Dict[str, Any]:
        """
        Report a video view for analytics
        
        Args:
            video_id (str): Video ID
            user_ip (str): User IP address (optional)
            
        Returns:
            dict: Response
        """
        params = {"video_id": video_id}
        if user_ip:
            params["ip"] = user_ip
        
        logger.info(f"Reporting view for video: {video_id}")
        return self._make_request("report_view", params, method="POST")
    
    def get_monetization_data(self, video_id: str) -> Dict[str, Any]:
        """
        Get monetization information for a video
        
        Args:
            video_id (str): Video ID
            
        Returns:
            dict: Monetization data
        """
        logger.info(f"Getting monetization data for video: {video_id}")
        return self._make_request(f"monetization/{video_id}")
    
    def is_available(self) -> bool:
        """
        Check if the TubeCorporate API is available and accessible
        
        Returns:
            bool: True if API is available
        """
        if not self.api_key:
            return False
        
        try:
            response = self._make_request("status")
            return "error" not in response
        except Exception as e:
            logger.error(f"TubeCorporate API availability check failed: {e}")
            return False
    
    def normalize_video_data(self, tube_video: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize TubeCorporate video data to match VibeStream format
        
        Args:
            tube_video (dict): Raw video data from TubeCorporate
            
        Returns:
            dict: Normalized video data
        """
        try:
            return {
                "id": tube_video.get("id", ""),
                "title": tube_video.get("title", ""),
                "description": tube_video.get("description", ""),
                "url": tube_video.get("url", ""),
                "embed_url": tube_video.get("embed_url", ""),
                "thumbnail_url": tube_video.get("thumbnail", ""),
                "duration": tube_video.get("duration", 0),
                "views": tube_video.get("views", 0),
                "likes": tube_video.get("likes", 0),
                "category": tube_video.get("category", ""),
                "tags": tube_video.get("tags", []),
                "source_type": "tubecorporate",
                "source_id": tube_video.get("id", ""),
                "is_premium": tube_video.get("premium", False),
                "created_at": tube_video.get("upload_date", ""),
                "monetization": tube_video.get("monetization", {})
            }
        except Exception as e:
            logger.error(f"Error normalizing TubeCorporate video data: {e}")
            return {}