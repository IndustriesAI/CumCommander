"""
VibeStream - EPorner Collector
This module provides functionality to collect content from the EPorner API v2
https://www.eporner.com/api/v2
"""

import os
import logging
import requests
import time
from typing import Dict, List, Any, Optional, Tuple

logger = logging.getLogger(__name__)

class EPornerCollector:
    """
    Collector for EPorner API v2
    Documentation: https://www.eporner.com/api/v2
    """
    
    BASE_URL = "https://www.eporner.com/api/v2"
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the EPorner collector
        
        Args:
            config (dict, optional): Configuration dictionary
        """
        self.config = config or {}
        self.rate_limit_delay = self.config.get('rate_limit_delay', 1.0)  # Delay between requests
        self.timeout = self.config.get('timeout', 30)  # Request timeout
        self.user_agent = self.config.get('user_agent', 'VibeStream/1.0')
        
        # Set up request headers
        self.headers = {
            'User-Agent': self.user_agent,
            'Accept': 'application/json'
        }
        
        logger.info("EPorner collector initialized")
    
    def _make_request(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Make a request to the EPorner API
        
        Args:
            endpoint (str): API endpoint to request
            params (dict, optional): Query parameters
            
        Returns:
            dict: API response
        """
        url = f"{self.BASE_URL}/{endpoint}"
        
        try:
            # Implement rate limiting
            time.sleep(self.rate_limit_delay)
            
            # Make the request
            response = requests.get(
                url,
                params=params,
                headers=self.headers,
                timeout=self.timeout
            )
            
            # Check for successful response
            response.raise_for_status()
            
            # Parse JSON response
            data = response.json()
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making request to EPorner API: {e}")
            return {"error": str(e), "success": False}
    
    def search_videos(
        self,
        query: str,
        page: int = 1,
        per_page: int = 20,
        order: str = "top-weekly",
        gay: int = 0,
        lq: int = 0,
        format: str = "json"
    ) -> Dict[str, Any]:
        """
        Search for videos using the EPorner API
        
        Args:
            query (str): Search query
            page (int): Page number (default: 1)
            per_page (int): Results per page (default: 20)
            order (str): Sort order (default: top-weekly)
                Options: top-weekly, top-monthly, top-all-time, top-rated,
                          longest, shortest, latest, viewed
            gay (int): Gay content filter (default: 0)
                Options: 0 = straight only, 1 = gay only, 2 = both
            lq (int): Low quality filter (default: 0)
                Options: 0 = include low quality, 1 = exclude low quality
            format (str): Response format (default: json)
                Options: json, xml
                
        Returns:
            dict: Search results
        """
        logger.info(f"Searching EPorner for: {query}")
        
        # Set up parameters
        params = {
            'query': query,
            'page': page,
            'per_page': per_page,
            'order': order,
            'gay': gay,
            'lq': lq,
            'format': format
        }
        
        # Make the request
        return self._make_request('search', params)
    
    def get_video_details(self, id: str, thumbsize: str = 'medium', format: str = 'json') -> Dict[str, Any]:
        """
        Get details for a specific video
        
        Args:
            id (str): Video ID
            thumbsize (str): Thumbnail size (default: medium)
                Options: small, medium, big, big2, big3
            format (str): Response format (default: json)
                Options: json, xml
                
        Returns:
            dict: Video details
        """
        logger.info(f"Getting EPorner video details for ID: {id}")
        
        # Set up parameters
        params = {
            'id': id,
            'thumbsize': thumbsize,
            'format': format
        }
        
        # Make the request
        return self._make_request('video', params)
    
    def get_video_by_id(self, video_id: str) -> Dict[str, Any]:
        """
        Get a video by its ID
        
        Args:
            video_id (str): Video ID
            
        Returns:
            dict: Video details in normalized format
        """
        # Get the video details
        video_data = self.get_video_details(video_id)
        
        if not video_data or 'error' in video_data:
            logger.error(f"Failed to get video details for ID {video_id}: {video_data.get('error', 'Unknown error')}")
            return {"success": False, "error": video_data.get('error', 'Unknown error')}
        
        # Convert to normalized format
        return self._normalize_video_data(video_data)
    
    def _normalize_video_data(self, video_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize video data to a standard format used by VibeStream
        
        Args:
            video_data (dict): Raw video data from EPorner API
            
        Returns:
            dict: Normalized video data
        """
        # Extract the video object if it exists
        video = video_data.get('video', {})
        
        if not video:
            return {"success": False, "error": "Invalid video data format"}
        
        # Normalize the data
        normalized = {
            "id": str(video.get('id', '')),
            "source": "eporner",
            "title": video.get('title', ''),
            "description": video.get('title', ''),  # EPorner doesn't provide separate descriptions
            "duration": video.get('length_sec', 0),
            "views": video.get('views', 0),
            "likes": video.get('rate', 0) * 100,  # Convert rate to likes (approximate)
            "uploaded_at": video.get('added', ''),
            "thumbnail_url": video.get('default_thumb', {}).get('src', ''),
            "video_url": f"https://www.eporner.com/hd-porn/{video.get('id', '')}/",
            "embed_url": f"https://www.eporner.com/embed/{video.get('id', '')}/",
            "tags": video.get('keywords', '').split(','),
            "categories": [video.get('category', '')],
            "success": True,
            "raw_data": video  # Store the original data for reference
        }
        
        return normalized
    
    def get_trending_videos(
        self,
        page: int = 1,
        per_page: int = 20,
        order: str = "top-weekly",
        gay: int = 0,
        lq: int = 0,
        format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get trending videos
        
        Args:
            page (int): Page number (default: 1)
            per_page (int): Results per page (default: 20)
            order (str): Sort order (default: top-weekly)
                Options: top-weekly, top-monthly, top-all-time, top-rated,
                         longest, shortest, latest, viewed
            gay (int): Gay content filter (default: 0)
                Options: 0 = straight only, 1 = gay only, 2 = both
            lq (int): Low quality filter (default: 0)
                Options: 0 = include low quality, 1 = exclude low quality
            format (str): Response format (default: json)
                Options: json, xml
                
        Returns:
            dict: Trending videos
        """
        logger.info(f"Getting trending EPorner videos with order: {order}")
        
        # Set up parameters
        params = {
            'page': page,
            'per_page': per_page,
            'order': order,
            'gay': gay,
            'lq': lq,
            'format': format
        }
        
        # Make the request
        data = self._make_request('video-by-date', params)
        
        if not data or 'error' in data:
            logger.error(f"Failed to get trending videos: {data.get('error', 'Unknown error')}")
            return {"success": False, "error": data.get('error', 'Unknown error')}
        
        # Normalize the results
        videos = []
        for video in data.get('videos', []):
            videos.append(self._normalize_video_data({"video": video}))
        
        return {
            "success": True,
            "videos": videos,
            "count": len(videos),
            "page": page,
            "per_page": per_page,
            "total": data.get('total_count', 0),
            "pages": data.get('total_pages', 0)
        }
    
    def get_videos_by_category(
        self,
        category: str,
        page: int = 1,
        per_page: int = 20,
        order: str = "latest",
        gay: int = 0,
        lq: int = 0,
        format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get videos by category
        
        Args:
            category (str): Category name
            page (int): Page number (default: 1)
            per_page (int): Results per page (default: 20)
            order (str): Sort order (default: latest)
                Options: top-weekly, top-monthly, top-all-time, top-rated,
                         longest, shortest, latest, viewed
            gay (int): Gay content filter (default: 0)
                Options: 0 = straight only, 1 = gay only, 2 = both
            lq (int): Low quality filter (default: 0)
                Options: 0 = include low quality, 1 = exclude low quality
            format (str): Response format (default: json)
                Options: json, xml
                
        Returns:
            dict: Videos in the specified category
        """
        logger.info(f"Getting EPorner videos in category: {category}")
        
        # Set up parameters
        params = {
            'category': category,
            'page': page,
            'per_page': per_page,
            'order': order,
            'gay': gay,
            'lq': lq,
            'format': format
        }
        
        # Make the request
        data = self._make_request('category', params)
        
        if not data or 'error' in data:
            logger.error(f"Failed to get videos for category {category}: {data.get('error', 'Unknown error')}")
            return {"success": False, "error": data.get('error', 'Unknown error')}
        
        # Normalize the results
        videos = []
        for video in data.get('videos', []):
            videos.append(self._normalize_video_data({"video": video}))
        
        return {
            "success": True,
            "videos": videos,
            "count": len(videos),
            "page": page,
            "per_page": per_page,
            "total": data.get('total_count', 0),
            "pages": data.get('total_pages', 0),
            "category": category
        }
    
    def get_available_categories(self, format: str = "json") -> Dict[str, Any]:
        """
        Get available categories
        
        Args:
            format (str): Response format (default: json)
                Options: json, xml
                
        Returns:
            dict: Available categories
        """
        logger.info("Getting EPorner categories")
        
        # Set up parameters
        params = {
            'format': format
        }
        
        # Make the request
        return self._make_request('categories', params)
    
    def get_pornstars(
        self,
        page: int = 1,
        per_page: int = 20,
        order: str = "top-weekly",
        format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get pornstars
        
        Args:
            page (int): Page number (default: 1)
            per_page (int): Results per page (default: 20)
            order (str): Sort order (default: top-weekly)
                Options: top-weekly, top-monthly, top-all-time, top-rated,
                         alphabetical
            format (str): Response format (default: json)
                Options: json, xml
                
        Returns:
            dict: Pornstars
        """
        logger.info(f"Getting EPorner pornstars with order: {order}")
        
        # Set up parameters
        params = {
            'page': page,
            'per_page': per_page,
            'order': order,
            'format': format
        }
        
        # Make the request
        return self._make_request('pornstars', params)
    
    def get_videos_by_pornstar(
        self,
        id: str,
        page: int = 1,
        per_page: int = 20,
        order: str = "latest",
        gay: int = 0,
        lq: int = 0,
        format: str = "json"
    ) -> Dict[str, Any]:
        """
        Get videos by pornstar
        
        Args:
            id (str): Pornstar ID
            page (int): Page number (default: 1)
            per_page (int): Results per page (default: 20)
            order (str): Sort order (default: latest)
                Options: top-weekly, top-monthly, top-all-time, top-rated,
                         longest, shortest, latest, viewed
            gay (int): Gay content filter (default: 0)
                Options: 0 = straight only, 1 = gay only, 2 = both
            lq (int): Low quality filter (default: 0)
                Options: 0 = include low quality, 1 = exclude low quality
            format (str): Response format (default: json)
                Options: json, xml
                
        Returns:
            dict: Videos for the specified pornstar
        """
        logger.info(f"Getting EPorner videos for pornstar ID: {id}")
        
        # Set up parameters
        params = {
            'id': id,
            'page': page,
            'per_page': per_page,
            'order': order,
            'gay': gay,
            'lq': lq,
            'format': format
        }
        
        # Make the request
        data = self._make_request('pornstar', params)
        
        if not data or 'error' in data:
            logger.error(f"Failed to get videos for pornstar {id}: {data.get('error', 'Unknown error')}")
            return {"success": False, "error": data.get('error', 'Unknown error')}
        
        # Normalize the results
        videos = []
        for video in data.get('videos', []):
            videos.append(self._normalize_video_data({"video": video}))
        
        return {
            "success": True,
            "videos": videos,
            "count": len(videos),
            "page": page,
            "per_page": per_page,
            "total": data.get('total_count', 0),
            "pages": data.get('total_pages', 0),
            "pornstar": data.get('pornstar', {})
        }


# Factory function to create an EPorner collector
def create_eporner_collector(config: Optional[Dict[str, Any]] = None) -> EPornerCollector:
    """
    Create an EPorner collector instance
    
    Args:
        config (dict, optional): Configuration dictionary
        
    Returns:
        EPornerCollector: Collector instance
    """
    return EPornerCollector(config)