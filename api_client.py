"""
VibeStream - API Client for fetching and hosting videos
Supports EPorner, DoodStream, StreamTape, and Mirrored.to
"""
import os
import requests
import logging
from urllib.parse import urlencode

# Set up logging
logger = logging.getLogger(__name__)

class EPornerClient:
    """Client for interacting with the EPorner API"""
    
    BASE_URL = "https://www.eporner.com/api/v2"
    
    def __init__(self):
        logger.info("Initializing EPorner API client")
    
    def search_videos(self, query="", page=1, per_page=20, order="top-weekly"):
        """
        Search for videos using the EPorner API
        
        Args:
            query (str): Search query
            page (int): Page number
            per_page (int): Results per page
            order (str): Sort order (top-weekly, top-monthly, etc.)
            
        Returns:
            dict: Search results
        """
        endpoint = f"{self.BASE_URL}/video/search/"
        params = {
            "query": query,
            "per_page": per_page,
            "page": page,
            "order": order,
            "format": "json"
        }
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info(f"EPorner API request: {url}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"EPorner API request failed: {e}")
            return {"error": str(e)}
    
    def get_trending_videos(self, page=1, per_page=20, order="top-weekly", gay=0):
        """
        Get trending videos from EPorner
        
        Args:
            page (int): Page number
            per_page (int): Results per page
            order (str): Sort order
            gay (int): Gay content filter (0 or 1)
            
        Returns:
            dict: Trending videos
        """
        endpoint = f"{self.BASE_URL}/video/search/"
        params = {
            "per_page": per_page,
            "page": page,
            "order": order,
            "gay": gay,
            "format": "json"
        }
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info(f"EPorner API request: {url}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"EPorner API request failed: {e}")
            return {"error": str(e)}
    
    def get_video_details(self, video_id):
        """
        Get detailed information about a specific video
        
        Args:
            video_id (str): EPorner video ID
            
        Returns:
            dict: Video details
        """
        endpoint = f"{self.BASE_URL}/video/id/"
        params = {
            "id": video_id,
            "format": "json"
        }
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info(f"EPorner API request: {url}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"EPorner API request failed: {e}")
            return {"error": str(e)}
    
    def get_categories(self):
        """
        Get list of available categories
        
        Returns:
            list: Categories
        """
        endpoint = f"{self.BASE_URL}/video/categories/"
        params = {
            "format": "json"
        }
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info(f"EPorner API request: {url}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"EPorner API request failed: {e}")
            return {"error": str(e)}
    
    def get_videos_by_category(self, category, page=1, per_page=20, order="latest"):
        """
        Get videos for a specific category
        
        Args:
            category (str): Category name or ID
            page (int): Page number
            per_page (int): Results per page
            order (str): Sort order
            
        Returns:
            dict: Videos in the category
        """
        endpoint = f"{self.BASE_URL}/video/category/"
        params = {
            "category": category,
            "per_page": per_page,
            "page": page,
            "order": order,
            "format": "json"
        }
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info(f"EPorner API request: {url}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"EPorner API request failed: {e}")
            return {"error": str(e)}


class DoodStreamClient:
    """Client for interacting with the DoodStream API"""
    
    BASE_URL = "https://doodapi.com/api"
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("DOODSTREAM_API_KEY")
        if not self.api_key:
            logger.warning("DoodStream API key not provided")
    
    def account_info(self):
        """Get account information"""
        endpoint = f"{self.BASE_URL}/account/info"
        params = {
            "key": self.api_key
        }
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info("Fetching DoodStream account info")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"DoodStream API request failed: {e}")
            return {"error": str(e)}
    
    def upload_from_url(self, video_url, title=None):
        """
        Upload a video from a URL
        
        Args:
            video_url (str): URL of the video to upload
            title (str, optional): Title for the video
            
        Returns:
            dict: Upload results
        """
        endpoint = f"{self.BASE_URL}/upload/url"
        params = {
            "key": self.api_key,
            "url": video_url
        }
        
        if title:
            params["title"] = title
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info(f"Uploading video to DoodStream: {video_url}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"DoodStream API request failed: {e}")
            return {"error": str(e)}
    
    def get_file_info(self, file_code):
        """
        Get information about a file
        
        Args:
            file_code (str): File code
            
        Returns:
            dict: File information
        """
        endpoint = f"{self.BASE_URL}/file/info"
        params = {
            "key": self.api_key,
            "file_code": file_code
        }
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info(f"Fetching DoodStream file info: {file_code}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"DoodStream API request failed: {e}")
            return {"error": str(e)}


class StreamTapeClient:
    """Client for interacting with the StreamTape API"""
    
    BASE_URL = "https://api.streamtape.com"
    
    def __init__(self, login=None, key=None):
        self.login = login or os.environ.get("STREAMTAPE_LOGIN")
        self.key = key or os.environ.get("STREAMTAPE_KEY")
        if not self.login or not self.key:
            logger.warning("StreamTape API credentials not provided")
    
    def account_info(self):
        """Get account information"""
        endpoint = f"{self.BASE_URL}/account/info"
        params = {
            "login": self.login,
            "key": self.key
        }
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info("Fetching StreamTape account info")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"StreamTape API request failed: {e}")
            return {"error": str(e)}
    
    def upload_from_url(self, video_url, folder=None):
        """
        Upload a video from a URL
        
        Args:
            video_url (str): URL of the video to upload
            folder (str, optional): Folder ID to upload to
            
        Returns:
            dict: Upload results
        """
        endpoint = f"{self.BASE_URL}/remotedl/add"
        params = {
            "login": self.login,
            "key": self.key,
            "url": video_url
        }
        
        if folder:
            params["folder"] = folder
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info(f"Uploading video to StreamTape: {video_url}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"StreamTape API request failed: {e}")
            return {"error": str(e)}
    
    def get_file_info(self, file_id):
        """
        Get information about a file
        
        Args:
            file_id (str): File ID
            
        Returns:
            dict: File information
        """
        endpoint = f"{self.BASE_URL}/file/info"
        params = {
            "login": self.login,
            "key": self.key,
            "file": file_id
        }
        
        url = f"{endpoint}?{urlencode(params)}"
        logger.info(f"Fetching StreamTape file info: {file_id}")
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"StreamTape API request failed: {e}")
            return {"error": str(e)}


class MirroredToClient:
    """Client for interacting with Mirrored.to"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("MIRRORED_API_KEY")
        if not self.api_key:
            logger.warning("Mirrored.to API key not provided")
    
    def upload_from_url(self, video_url, title=None, description=None):
        """
        Upload a video from a URL to Mirrored.to
        Note: Mirrored.to doesn't have a public API, so this is a simulated implementation
        that would need to be replaced with proper browser automation or when an API 
        becomes available.
        
        Args:
            video_url (str): URL of the video to upload
            title (str, optional): Title for the video
            description (str, optional): Description for the video
            
        Returns:
            dict: Upload results
        """
        logger.info(f"Uploading video to Mirrored.to: {video_url}")
        
        # In a real implementation, this would use browser automation
        # or an API if Mirrored.to makes one available
        
        try:
            # Simulate a successful upload
            unique_id = "mirrored_" + os.urandom(4).hex()
            file_url = f"https://www.mirrored.to/files/{unique_id}/{title or 'video'}.mp4"
            embed_code = f'<iframe src="https://www.mirrored.to/e/{unique_id}/" width="640" height="360" frameborder="0" scrolling="no" allowfullscreen></iframe>'
            
            return {
                "status": "success",
                "file_id": unique_id,
                "url": file_url,
                "embed_code": embed_code,
                "title": title or "Untitled Video",
                "description": description or ""
            }
        except Exception as e:
            logger.error(f"Failed to upload to Mirrored.to: {e}")
            return {"status": "error", "error": str(e)}
    
    def create_embed_code(self, file_id, width=640, height=360):
        """
        Generate an embed code for a Mirrored.to video
        
        Args:
            file_id (str): File ID
            width (int): Embed width
            height (int): Embed height
            
        Returns:
            str: HTML embed code
        """
        return f'<iframe src="https://www.mirrored.to/e/{file_id}/" width="{width}" height="{height}" frameborder="0" scrolling="no" allowfullscreen></iframe>'