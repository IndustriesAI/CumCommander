"""
VibeStream - RedTube API Collector
Fetches video content from RedTube API and prepares it for Crux processing
"""
import os
import requests
import logging
import json
import time
from datetime import datetime
from urllib.parse import urlencode
from crux.models.content import ContentSource, VideoMetadata

logger = logging.getLogger(__name__)

class RedtubeCollector:
    """Collector for fetching videos from RedTube API"""
    
    def __init__(self, api_key=None):
        """
        Initialize the RedTube collector
        
        Args:
            api_key: RedTube API key (optional, falls back to env var)
        """
        self.api_key = api_key or os.environ.get('REDTUBE_API_KEY')
        self.base_url = 'https://api.redtube.com'
        self.source = ContentSource.REDTUBE
        
        if not self.api_key:
            logger.warning("RedTube API key not provided")
    
    def search_videos(self, query=None, category=None, tags=None, page=1, limit=20):
        """
        Search for videos on RedTube
        
        Args:
            query: Search query
            category: Video category
            tags: List of tags
            page: Page number (default: 1)
            limit: Results per page (default: 20)
            
        Returns:
            list: List of videos matching the criteria
        """
        if not self.api_key:
            return {"error": "API key not available"}
            
        try:
            # Build API request
            url = f"{self.base_url}/?"
            params = {
                "data": "redtube.Videos.searchVideos",
                "output": "json",
                "thumbsize": "all",
                "page": page,
                "count": limit
            }
            
            if self.api_key:
                params["api_key"] = self.api_key
                
            if query:
                params["search"] = query
                
            if category:
                params["category"] = category
                
            if tags:
                if isinstance(tags, list):
                    params["tags[]"] = tags
                else:
                    params["tags[]"] = [tags]
            
            # Make the request
            response = requests.get(url + urlencode(params, doseq=True))
            
            if not response.ok:
                return {"error": f"API request failed: {response.status_code}"}
                
            data = response.json()
            
            # Parse videos from response
            videos = []
            for video in data.get("videos", []):
                video_data = self._parse_video_data(video)
                if video_data:
                    videos.append(video_data)
            
            return {
                "success": True,
                "videos": videos,
                "count": len(videos),
                "page": page,
                "total_pages": data.get("count", 0) // limit + 1
            }
            
        except Exception as e:
            logger.error(f"Error searching RedTube videos: {str(e)}")
            return {"error": str(e)}
    
    def get_video_details(self, video_id):
        """
        Get detailed information about a specific video
        
        Args:
            video_id: RedTube video ID
            
        Returns:
            dict: Video details
        """
        if not self.api_key:
            return {"error": "API key not available"}
            
        try:
            url = f"{self.base_url}/?"
            params = {
                "data": "redtube.Videos.getVideoById",
                "video_id": video_id,
                "output": "json",
                "thumbsize": "all"
            }
            
            if self.api_key:
                params["api_key"] = self.api_key
            
            response = requests.get(url + urlencode(params))
            
            if not response.ok:
                return {"error": f"API request failed: {response.status_code}"}
                
            data = response.json()
            video = data.get("video", {})
            
            if not video:
                return {"error": "Video not found"}
                
            return self._parse_video_data(video, detailed=True)
            
        except Exception as e:
            logger.error(f"Error getting RedTube video details: {str(e)}")
            return {"error": str(e)}
    
    def get_video_by_url(self, video_url):
        """
        Get video details from a RedTube URL
        
        Args:
            video_url: URL of the RedTube video
            
        Returns:
            dict: Video details
        """
        try:
            # Extract video ID from URL
            # URL format: https://www.redtube.com/123456
            video_id = video_url.split('/')[-1].split('?')[0]
            
            if not video_id.isdigit():
                return {"error": "Invalid RedTube URL"}
                
            return self.get_video_details(video_id)
            
        except Exception as e:
            logger.error(f"Error parsing RedTube URL: {str(e)}")
            return {"error": str(e)}
    
    def get_categories(self):
        """
        Get list of available categories
        
        Returns:
            list: Available categories
        """
        try:
            url = f"{self.base_url}/?"
            params = {
                "data": "redtube.Categories.getCategoriesList",
                "output": "json"
            }
            
            if self.api_key:
                params["api_key"] = self.api_key
            
            response = requests.get(url + urlencode(params))
            
            if not response.ok:
                return {"error": f"API request failed: {response.status_code}"}
                
            data = response.json()
            categories = []
            
            for category in data.get("categories", []):
                categories.append({
                    "id": category.get("category"),
                    "name": category.get("category")
                })
            
            return {
                "success": True,
                "categories": categories,
                "count": len(categories)
            }
            
        except Exception as e:
            logger.error(f"Error getting RedTube categories: {str(e)}")
            return {"error": str(e)}
    
    def get_tags(self, category=None):
        """
        Get list of available tags
        
        Args:
            category: Optional category to filter tags
            
        Returns:
            list: Available tags
        """
        try:
            url = f"{self.base_url}/?"
            params = {
                "data": "redtube.Tags.getTagList",
                "output": "json"
            }
            
            if self.api_key:
                params["api_key"] = self.api_key
                
            if category:
                params["category"] = category
            
            response = requests.get(url + urlencode(params))
            
            if not response.ok:
                return {"error": f"API request failed: {response.status_code}"}
                
            data = response.json()
            tags = []
            
            for tag in data.get("tags", []):
                tags.append({
                    "id": tag.get("tag"),
                    "name": tag.get("tag")
                })
            
            return {
                "success": True,
                "tags": tags,
                "count": len(tags)
            }
            
        except Exception as e:
            logger.error(f"Error getting RedTube tags: {str(e)}")
            return {"error": str(e)}
    
    def _parse_video_data(self, video, detailed=False):
        """
        Parse video data from API response into standardized format
        
        Args:
            video: Video data from API
            detailed: Whether this is from a detailed video request
            
        Returns:
            dict: Standardized video data
        """
        try:
            # Extract video information
            video_id = video.get("video_id")
            
            if not video_id:
                logger.warning("Video missing ID, skipping")
                return None
                
            # Get the best quality thumbnail
            thumbs = video.get("thumbs", [])
            thumbnail_url = None
            
            if thumbs:
                if isinstance(thumbs, list):
                    # For list of thumbs, get the largest
                    largest_thumb = None
                    max_size = 0
                    
                    for thumb in thumbs:
                        if "size" in thumb and "src" in thumb:
                            size_parts = thumb["size"].split("x")
                            if len(size_parts) == 2:
                                width = int(size_parts[0])
                                height = int(size_parts[1])
                                area = width * height
                                
                                if area > max_size:
                                    max_size = area
                                    largest_thumb = thumb["src"]
                    
                    thumbnail_url = largest_thumb
                elif isinstance(thumbs, dict) and "all" in thumbs:
                    # For thumbs with "all" key
                    thumbnail_url = thumbs["all"]
            
            # Get video duration in seconds
            duration = 0
            duration_str = video.get("duration", "0")
            
            if ":" in duration_str:
                # Format: MM:SS
                parts = duration_str.split(":")
                if len(parts) == 2:
                    duration = int(parts[0]) * 60 + int(parts[1])
                elif len(parts) == 3:
                    # Format: HH:MM:SS
                    duration = int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
            else:
                try:
                    duration = int(duration_str)
                except (ValueError, TypeError):
                    pass
            
            # Create standardized video object
            video_data = {
                "source_id": video_id,
                "source": self.source.value,
                "title": video.get("title", ""),
                "description": video.get("description", "") or video.get("title", ""),
                "url": video.get("url", f"https://www.redtube.com/{video_id}"),
                "embed_url": video.get("embed_url", ""),
                "thumbnail_url": thumbnail_url,
                "duration": duration,
                "views": int(video.get("views", 0)),
                "rating": float(video.get("rating", 0)),
                "ratings": int(video.get("ratings", 0)),
                "date_published": video.get("publish_date", ""),
                "tags": [tag.get("tag_name", "") for tag in video.get("tags", [])],
                "categories": [video.get("category", "")],
                "download_urls": []
            }
            
            # Add download URLs if available
            if detailed and "video_url" in video:
                video_data["download_urls"].append({
                    "quality": "default",
                    "url": video.get("video_url")
                })
                
            # Create Crux VideoMetadata object
            metadata = VideoMetadata(
                source_id=video_data["source_id"],
                source=self.source,
                title=video_data["title"],
                description=video_data["description"],
                url=video_data["url"],
                thumbnail_url=video_data["thumbnail_url"],
                duration=video_data["duration"],
                views=video_data["views"],
                ratings=video_data["ratings"],
                tags=video_data["tags"],
                categories=video_data["categories"],
                date_published=video_data["date_published"]
            )
            
            video_data["metadata"] = metadata.to_dict()
            
            return video_data
            
        except Exception as e:
            logger.error(f"Error parsing video data: {str(e)}")
            return None