"""
VibeStream - RedTube Collector
This module handles fetching video content from RedTube
"""
import os
import logging
import json
import requests
import time
import re
from urllib.parse import quote_plus, urlparse, parse_qs
from ..models.content import VideoContent, VideoMetadata, VideoSource

logger = logging.getLogger(__name__)

class RedtubeCollector:
    """Collector for RedTube video content"""
    
    def __init__(self, config=None):
        """Initialize RedTube collector"""
        self.base_url = "https://api.redtube.com"
        self.config = config or {}
        self.request_delay = int(self.config.get('REQUEST_DELAY', 2))
        
    def _make_request(self, endpoint, params=None):
        """Make a request to the RedTube API with rate limiting"""
        params = params or {}
        params['output'] = 'json'
        params['thumbsize'] = 'big'
        
        url = f"{self.base_url}/{endpoint}"
        
        try:
            time.sleep(self.request_delay)  # Rate limiting
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making request to RedTube API: {e}")
            return None
        except json.JSONDecodeError:
            logger.error("Error decoding JSON response from RedTube API")
            return None
            
    def search_videos(self, query, category=None, tags=None, page=1, limit=20):
        """
        Search for videos on RedTube
        
        Args:
            query (str): Search query
            category (str, optional): Category to filter by
            tags (list, optional): List of tags to filter by
            page (int, optional): Page number. Defaults to 1.
            limit (int, optional): Results per page. Defaults to 20.
            
        Returns:
            list: List of video content objects
        """
        params = {
            'data': 'redtube.Videos.searchVideos',
            'search': query,
            'page': page,
            'thumbsize': 'big'
        }
        
        if category:
            params['category'] = category
            
        if tags:
            params['tags[]'] = tags
            
        result = self._make_request('', params)
        
        if not result or 'videos' not in result:
            logger.warning(f"No videos found for query: {query}")
            return []
            
        videos = []
        for video_data in result['videos']:
            try:
                video = self._parse_video_data(video_data)
                if video:
                    videos.append(video)
            except Exception as e:
                logger.error(f"Error parsing video data: {e}")
                
        return videos
        
    def get_video_by_id(self, video_id):
        """
        Get a specific video by ID
        
        Args:
            video_id (str): RedTube video ID
            
        Returns:
            VideoContent: Video content object or None
        """
        params = {
            'data': 'redtube.Videos.getVideoById',
            'video_id': video_id,
            'thumbsize': 'big'
        }
        
        result = self._make_request('', params)
        
        if not result or 'video' not in result:
            logger.warning(f"Video not found with ID: {video_id}")
            return None
            
        try:
            return self._parse_video_data(result['video'])
        except Exception as e:
            logger.error(f"Error parsing video data: {e}")
            return None
            
    def get_video_by_url(self, url):
        """
        Get a video by its URL
        
        Args:
            url (str): RedTube video URL
            
        Returns:
            VideoContent: Video content object or None
        """
        try:
            # Extract video ID from URL
            parsed_url = urlparse(url)
            
            if 'redtube.com' not in parsed_url.netloc:
                logger.error(f"Not a RedTube URL: {url}")
                return None
                
            # Try to extract ID from path
            path_parts = parsed_url.path.strip('/').split('/')
            video_id = None
            
            # Handle different URL formats
            if len(path_parts) >= 1:
                if path_parts[0].isdigit():
                    # Format: redtube.com/123456
                    video_id = path_parts[0]
                elif len(path_parts) >= 2 and path_parts[0] == 'watch':
                    # Format: redtube.com/watch/123456
                    video_id = path_parts[1]
                    
            # If not found in path, try query params
            if not video_id and parsed_url.query:
                params = parse_qs(parsed_url.query)
                if 'id' in params:
                    video_id = params['id'][0]
                    
            if not video_id:
                logger.error(f"Could not extract video ID from URL: {url}")
                return None
                
            return self.get_video_by_id(video_id)
            
        except Exception as e:
            logger.error(f"Error parsing RedTube URL: {e}")
            return None
            
    def get_trending_videos(self, category=None, page=1, limit=20):
        """
        Get trending videos
        
        Args:
            category (str, optional): Category to filter by
            page (int, optional): Page number. Defaults to 1.
            limit (int, optional): Results per page. Defaults to 20.
            
        Returns:
            list: List of video content objects
        """
        params = {
            'data': 'redtube.Videos.searchVideos',
            'ordering': 'mostviewed',
            'period': 'week',
            'page': page
        }
        
        if category:
            params['category'] = category
            
        result = self._make_request('', params)
        
        if not result or 'videos' not in result:
            logger.warning("No trending videos found")
            return []
            
        videos = []
        for video_data in result['videos']:
            try:
                video = self._parse_video_data(video_data)
                if video:
                    videos.append(video)
            except Exception as e:
                logger.error(f"Error parsing video data: {e}")
                
        return videos
        
    def get_categories(self):
        """
        Get list of available categories
        
        Returns:
            list: List of category dictionaries with id and name
        """
        params = {
            'data': 'redtube.Categories.getCategoriesList'
        }
        
        result = self._make_request('', params)
        
        if not result or 'categories' not in result:
            logger.warning("No categories found")
            return []
            
        categories = []
        for category_data in result['categories']:
            try:
                category = {
                    'id': category_data.get('category', ''),
                    'name': category_data.get('category', ''),
                    'count': int(category_data.get('videos', 0))
                }
                categories.append(category)
            except Exception as e:
                logger.error(f"Error parsing category data: {e}")
                
        return categories
        
    def get_tags(self, category=None):
        """
        Get list of available tags
        
        Args:
            category (str, optional): Category to filter tags
            
        Returns:
            list: List of tag dictionaries with id and name
        """
        params = {
            'data': 'redtube.Tags.getTagList'
        }
        
        if category:
            params['category'] = category
            
        result = self._make_request('', params)
        
        if not result or 'tags' not in result:
            logger.warning("No tags found")
            return []
            
        tags = []
        for tag_data in result['tags']:
            try:
                tag = {
                    'id': tag_data.get('tag', {}).get('tag_name', ''),
                    'name': tag_data.get('tag', {}).get('tag_name', ''),
                }
                tags.append(tag)
            except Exception as e:
                logger.error(f"Error parsing tag data: {e}")
                
        return tags
        
    def _parse_video_data(self, video_data):
        """
        Parse video data from RedTube API response
        
        Args:
            video_data (dict): Video data from API
            
        Returns:
            VideoContent: Parsed video content object
        """
        # Extract basic metadata
        video_id = video_data.get('video', {}).get('video_id') or video_data.get('video_id')
        title = video_data.get('video', {}).get('title') or video_data.get('title', '')
        duration = video_data.get('video', {}).get('duration') or video_data.get('duration', '0')
        views = video_data.get('video', {}).get('views') or video_data.get('views', '0')
        ratings = video_data.get('video', {}).get('ratings') or video_data.get('ratings', '0')
        ratings_up = video_data.get('video', {}).get('ratings_up') or video_data.get('ratings_up', '0')
        ratings_down = video_data.get('video', {}).get('ratings_down') or video_data.get('ratings_down', '0')
        url = video_data.get('video', {}).get('url') or video_data.get('url', '')
        
        # Extract thumbnails
        thumb = video_data.get('video', {}).get('thumb') or video_data.get('thumb', '')
        default_thumb = video_data.get('video', {}).get('default_thumb') or video_data.get('default_thumb', '')
        thumbnails = []
        
        # Handle various thumbnail formats
        if thumb:
            thumbnails.append(thumb)
        if default_thumb:
            thumbnails.append(default_thumb)
            
        # Extract tags
        tags_data = video_data.get('video', {}).get('tags', []) or video_data.get('tags', [])
        tags = []
        
        for tag_data in tags_data:
            tag_name = tag_data.get('tag_name', '')
            if tag_name:
                tags.append(tag_name)
                
        # Create VideoMetadata object
        metadata = VideoMetadata(
            title=title,
            description="",  # RedTube API doesn't provide descriptions
            duration=self._parse_duration(duration),
            tags=tags,
            categories=[]  # Will be added below if available
        )
        
        # Add additional fields
        metadata.thumbnail_url = thumbnails[0] if thumbnails else ""
        metadata.thumbnail_urls = thumbnails
        metadata.views = int(views.replace(',', '')) if isinstance(views, str) else int(views)
        metadata.likes = int(ratings_up) if ratings_up else 0
        metadata.dislikes = int(ratings_down) if ratings_down else 0
        
        # Add categories if available
        categories_data = video_data.get('video', {}).get('categories', []) or video_data.get('categories', [])
        for category_data in categories_data:
            category_name = category_data.get('category_name', '')
            if category_name:
                metadata.categories.append(category_name)
                
        # Create VideoSource object
        source = VideoSource(
            source_id=video_id,
            source_url=url,
            source_type="redtube",
            embed_url=f"https://embed.redtube.com/?id={video_id}"
        )
        
        # Create and return VideoContent object
        return VideoContent(
            id=None,  # Will be set when saved to database
            metadata=metadata,
            source=source,
            hosting_providers=[]  # Will be populated by uploaders
        )
        
    def _parse_duration(self, duration_str):
        """
        Parse duration string to seconds
        
        Args:
            duration_str (str): Duration string (e.g. "12:34")
            
        Returns:
            int: Duration in seconds
        """
        try:
            # Handle MM:SS format
            if ':' in str(duration_str):
                parts = str(duration_str).split(':')
                if len(parts) == 2:
                    minutes, seconds = parts
                    return int(minutes) * 60 + int(seconds)
                elif len(parts) == 3:
                    hours, minutes, seconds = parts
                    return int(hours) * 3600 + int(minutes) * 60 + int(seconds)
            
            # Handle seconds only
            return int(duration_str)
        except (ValueError, TypeError):
            return 0