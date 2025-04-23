"""
VibeStream - DoodStream Integration Service
Handles video uploads to DoodStream and retrieves monetized links
"""
import os
import requests
import logging
import json
import time
from urllib.parse import urlencode

logger = logging.getLogger(__name__)

class DoodStreamService:
    """Service for interacting with DoodStream API for video uploads and monetization"""
    
    def __init__(self, api_key=None):
        """
        Initialize the DoodStream service
        
        Args:
            api_key: DoodStream API key (optional, falls back to env var)
        """
        self.api_key = api_key or os.environ.get('DOODSTREAM_API_KEY')
        self.base_url = 'https://doodapi.com/api'
        
        if not self.api_key:
            logger.warning("DoodStream API key not provided")
    
    def upload_video(self, file_path, folder_id=None):
        """
        Upload a video file to DoodStream
        
        Args:
            file_path: Path to the local video file
            folder_id: Optional DoodStream folder ID
            
        Returns:
            dict: Response with upload status and video info
        """
        if not self.api_key:
            return {"error": "API key not available"}
            
        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}
            
        try:
            # Get upload URL
            url = f"{self.base_url}/upload/server"
            params = {"api_key": self.api_key}
            
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Failed to get upload URL: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            upload_url = data.get("result")
            if not upload_url:
                return {"error": "No upload URL received"}
                
            # Prepare upload request
            upload_params = {"api_key": self.api_key}
            
            if folder_id:
                upload_params["fld_id"] = folder_id
                
            # Upload the file
            with open(file_path, 'rb') as file:
                files = {'file': (os.path.basename(file_path), file)}
                upload_response = requests.post(
                    upload_url,
                    data=upload_params,
                    files=files
                )
                
            if not upload_response.ok:
                return {"error": f"Upload failed: {upload_response.status_code}"}
                
            result = upload_response.json()
            if result.get("status") != 200:
                return {"error": f"Upload error: {result.get('msg', 'Unknown error')}"}
                
            file_code = result.get("result", {}).get("filecode")
            if not file_code:
                return {"error": "No file code received"}
                
            # Return file info
            return {
                "success": True,
                "file_code": file_code,
                "download_url": result.get("result", {}).get("download_url", ""),
                "protected_embed": result.get("result", {}).get("protected_embed", ""),
                "splash_img": result.get("result", {}).get("splash_img", ""),
                "size": result.get("result", {}).get("size", "")
            }
            
        except Exception as e:
            logger.error(f"Error uploading video to DoodStream: {str(e)}")
            return {"error": str(e)}
    
    def upload_from_url(self, video_url, folder_id=None, title=None):
        """
        Upload a video to DoodStream from a remote URL
        
        Args:
            video_url: URL of the video to upload
            folder_id: Optional DoodStream folder ID
            title: Optional title for the video
            
        Returns:
            dict: Response with upload status and video info
        """
        if not self.api_key:
            return {"error": "API key not available"}
            
        try:
            # Request remote upload
            url = f"{self.base_url}/upload/url"
            params = {
                "api_key": self.api_key,
                "url": video_url
            }
            
            if folder_id:
                params["fld_id"] = folder_id
                
            if title:
                params["title"] = title
                
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Remote upload request failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            # Get the file code(s)
            file_codes = []
            if "result" in data and isinstance(data["result"], dict):
                for file_code, file_data in data["result"].items():
                    file_codes.append(file_code)
            
            if not file_codes:
                return {"error": "No file codes received"}
                
            # Return information about the first file
            return {
                "success": True,
                "message": "Remote upload initiated",
                "file_codes": file_codes,
                "status": "processing",
                "url": video_url
            }
            
        except Exception as e:
            logger.error(f"Error initiating remote upload to DoodStream: {str(e)}")
            return {"error": str(e)}
    
    def check_upload_status(self, file_code):
        """
        Check the status of a file upload
        
        Args:
            file_code: DoodStream file code
            
        Returns:
            dict: Status of the file upload
        """
        if not self.api_key:
            return {"error": "API key not available"}
            
        try:
            # Check file status
            url = f"{self.base_url}/file/info"
            params = {
                "api_key": self.api_key,
                "file_code": file_code
            }
            
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Status check failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            result = data.get("result", {})
            if not result or not isinstance(result, list) or len(result) == 0:
                return {"error": "No file information received"}
                
            file_info = result[0]
            
            # Format for our use
            status_info = {
                "file_code": file_code,
                "status": file_info.get("status"),
                "title": file_info.get("title", ""),
                "length": file_info.get("length", ""),
                "size": file_info.get("size", ""),
                "created": file_info.get("uploaded", ""),
                "views": file_info.get("views", 0),
                "last_view": file_info.get("last_view", ""),
                "download_url": file_info.get("download_url", ""),
                "protected_embed": file_info.get("protected_embed", ""),
                "splash_img": file_info.get("splash_img", ""),
                "single_img": file_info.get("single_img", "")
            }
            
            return status_info
            
        except Exception as e:
            logger.error(f"Error checking DoodStream file status: {str(e)}")
            return {"error": str(e)}
    
    def get_all_files(self, page=1, per_page=100):
        """
        Get list of all files in account
        
        Args:
            page: Page number (default: 1)
            per_page: Results per page (default: 100, max 100)
            
        Returns:
            dict: List of files
        """
        if not self.api_key:
            return {"error": "API key not available"}
            
        try:
            url = f"{self.base_url}/file/list"
            params = {
                "api_key": self.api_key,
                "page": page,
                "per_page": per_page
            }
            
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"List request failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            result = data.get("result", {})
            
            return {
                "success": True,
                "files": result.get("files", []),
                "count": result.get("total_count", 0),
                "page": page,
                "total_pages": (result.get("total_count", 0) // per_page) + 1,
                "per_page": per_page
            }
            
        except Exception as e:
            logger.error(f"Error getting DoodStream files: {str(e)}")
            return {"error": str(e)}
    
    def create_direct_link(self, file_code, valid_for=24, download=False):
        """
        Create a direct download link for a file
        
        Args:
            file_code: DoodStream file code
            valid_for: Hours the link is valid for (default: 24)
            download: Whether link is for download or streaming (default: False - streaming)
            
        Returns:
            dict: Direct link information
        """
        if not self.api_key:
            return {"error": "API key not available"}
            
        try:
            url = f"{self.base_url}/file/direct"
            params = {
                "api_key": self.api_key,
                "file_code": file_code,
                "valid_until": valid_for
            }
            
            if download:
                params["download"] = 1
                
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Direct link request failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            result = data.get("result", [])
            if not result or len(result) == 0:
                return {"error": "No direct link received"}
                
            return {
                "success": True,
                "file_code": file_code,
                "direct_link": result[0].get("download_url"),
                "valid_until": result[0].get("valid_until", "")
            }
            
        except Exception as e:
            logger.error(f"Error creating DoodStream direct link: {str(e)}")
            return {"error": str(e)}
    
    def get_stats(self):
        """
        Get account statistics
        
        Returns:
            dict: Account statistics
        """
        if not self.api_key:
            return {"error": "API key not available"}
            
        try:
            url = f"{self.base_url}/account/stats"
            params = {"api_key": self.api_key}
            
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Stats request failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            result = data.get("result", {})
            
            return {
                "success": True,
                "storage": {
                    "used": result.get("storage", {}).get("used", 0),
                    "total": result.get("storage", {}).get("total", 0),
                    "percentage": result.get("storage", {}).get("percentage", 0)
                },
                "bandwidth": {
                    "used": result.get("bandwidth", {}).get("used", 0),
                    "total": result.get("bandwidth", {}).get("total", 0),
                    "percentage": result.get("bandwidth", {}).get("percentage", 0)
                },
                "earnings": result.get("earnings", {}),
                "files_count": result.get("files_count", 0),
                "total_views": result.get("total_views", 0)
            }
            
        except Exception as e:
            logger.error(f"Error getting DoodStream stats: {str(e)}")
            return {"error": str(e)}
    
    def get_earnings(self, date_from=None, date_to=None):
        """
        Get earnings for a specific date range
        
        Args:
            date_from: Start date (format: YYYY-MM-DD)
            date_to: End date (format: YYYY-MM-DD)
            
        Returns:
            dict: Earnings information
        """
        if not self.api_key:
            return {"error": "API key not available"}
            
        try:
            url = f"{self.base_url}/earnings/list"
            params = {"api_key": self.api_key}
            
            if date_from:
                params["date_from"] = date_from
                
            if date_to:
                params["date_to"] = date_to
                
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Earnings request failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            result = data.get("result", {})
            
            return {
                "success": True,
                "earnings": result.get("earnings", []),
                "total": result.get("total", 0)
            }
            
        except Exception as e:
            logger.error(f"Error getting DoodStream earnings: {str(e)}")
            return {"error": str(e)}