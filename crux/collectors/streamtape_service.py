"""
VibeStream - StreamTape Integration Service
Handles video uploads to StreamTape and retrieves monetized links
"""
import os
import requests
import logging
import json
import time
from urllib.parse import urlencode

logger = logging.getLogger(__name__)

class StreamtapeService:
    """Service for interacting with StreamTape API for video uploads and monetization"""
    
    def __init__(self, api_login=None, api_key=None):
        """
        Initialize the StreamTape service
        
        Args:
            api_login: StreamTape API login (optional, falls back to env var)
            api_key: StreamTape API key (optional, falls back to env var)
        """
        self.api_login = api_login or os.environ.get('STREAMTAPE_LOGIN')
        self.api_key = api_key or os.environ.get('STREAMTAPE_KEY')
        self.base_url = 'https://api.streamtape.com'
        
        if not self.api_login or not self.api_key:
            logger.warning("StreamTape API credentials not provided")
    
    def upload_video(self, file_path, folder=None, name=None):
        """
        Upload a video file to StreamTape
        
        Args:
            file_path: Path to the local video file
            folder: Optional StreamTape folder ID
            name: Optional name for the video
            
        Returns:
            dict: Response with upload status and video info
        """
        if not self.api_login or not self.api_key:
            return {"error": "API credentials not available"}
            
        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}
            
        try:
            # Get upload URL
            url = f"{self.base_url}/file/ul"
            params = {
                "login": self.api_login,
                "key": self.api_key
            }
            
            if folder:
                params["folder"] = folder
                
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Failed to get upload URL: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            upload_url = data.get("result", {}).get("url")
            if not upload_url:
                return {"error": "No upload URL received"}
                
            # Upload the file
            files = {"file": (name or os.path.basename(file_path), open(file_path, "rb"))}
            upload_response = requests.post(upload_url, files=files)
            
            if not upload_response.ok:
                return {"error": f"Upload failed: {upload_response.status_code}"}
                
            # Parse upload response (usually a redirect URL with file info)
            redirect_url = upload_response.text.strip()
            
            # Extract the file ID from the redirect URL
            # Format is typically: https://streamtape.com/v/xxxxxxxxxxxx/filename.mp4
            try:
                file_id = redirect_url.split("/v/")[1].split("/")[0]
            except (IndexError, AttributeError):
                return {"error": f"Could not parse file ID from response: {redirect_url}"}
                
            # Get file info
            return self.get_file_info(file_id)
            
        except Exception as e:
            logger.error(f"Error uploading video to StreamTape: {str(e)}")
            return {"error": str(e)}
    
    def upload_from_url(self, video_url, folder=None, name=None):
        """
        Upload a video to StreamTape from a remote URL
        
        Args:
            video_url: URL of the video to upload
            folder: Optional StreamTape folder ID
            name: Optional name for the video
            
        Returns:
            dict: Response with upload status and video info
        """
        if not self.api_login or not self.api_key:
            return {"error": "API credentials not available"}
            
        try:
            # Request remote upload
            url = f"{self.base_url}/remotedl/add"
            params = {
                "login": self.api_login,
                "key": self.api_key,
                "url": video_url
            }
            
            if folder:
                params["folder"] = folder
            if name:
                params["name"] = name
                
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Remote upload request failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            # Get the remote upload ID
            remote_id = data.get("result", {}).get("id")
            if not remote_id:
                return {"error": "No remote upload ID received"}
                
            # Check status (this is just the initial status, actual upload may take time)
            status = {
                "success": True,
                "message": "Remote upload initiated",
                "remote_id": remote_id,
                "status": "pending",
                "url": video_url
            }
            
            return status
            
        except Exception as e:
            logger.error(f"Error initiating remote upload to StreamTape: {str(e)}")
            return {"error": str(e)}
    
    def check_remote_upload_status(self, remote_id):
        """
        Check the status of a remote upload
        
        Args:
            remote_id: Remote upload ID from upload_from_url
            
        Returns:
            dict: Status of the remote upload
        """
        if not self.api_login or not self.api_key:
            return {"error": "API credentials not available"}
            
        try:
            url = f"{self.base_url}/remotedl/status"
            params = {
                "login": self.api_login,
                "key": self.api_key,
                "id": remote_id
            }
            
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Status check failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            result = data.get("result", {})
            
            # Format result for our use
            status_info = {
                "remote_id": remote_id,
                "status": "unknown",
                "file_id": None,
                "progress": 0,
                "downloaded": 0,
                "size": 0,
                "name": "",
                "added": "",
                "url": "",
                "original_url": ""
            }
            
            # Extract status from the result
            remote_uploads = result.get(remote_id, {})
            if remote_uploads:
                status_info.update({
                    "status": remote_uploads.get("status", "unknown"),
                    "file_id": remote_uploads.get("filecode"),
                    "progress": remote_uploads.get("progress", 0),
                    "downloaded": remote_uploads.get("bytes_loaded", 0),
                    "size": remote_uploads.get("bytes_total", 0),
                    "name": remote_uploads.get("name", ""),
                    "added": remote_uploads.get("added", ""),
                    "url": f"https://streamtape.com/v/{remote_uploads.get('filecode')}" if remote_uploads.get("filecode") else "",
                    "original_url": remote_uploads.get("url", "")
                })
                
            return status_info
            
        except Exception as e:
            logger.error(f"Error checking remote upload status: {str(e)}")
            return {"error": str(e)}
    
    def wait_for_remote_upload(self, remote_id, timeout=3600, check_interval=30):
        """
        Wait for a remote upload to complete
        
        Args:
            remote_id: Remote upload ID from upload_from_url
            timeout: Maximum time to wait in seconds (default: 1 hour)
            check_interval: How often to check status in seconds (default: 30 seconds)
            
        Returns:
            dict: Final status of the remote upload
        """
        if not self.api_login or not self.api_key:
            return {"error": "API credentials not available"}
            
        start_time = time.time()
        elapsed = 0
        
        while elapsed < timeout:
            status = self.check_remote_upload_status(remote_id)
            
            if "error" in status:
                return status
                
            # Check if complete or failed
            if status["status"] in ["finished", "error", "failed"]:
                return status
                
            # Wait before checking again
            time.sleep(check_interval)
            elapsed = time.time() - start_time
            
        return {"error": f"Timeout waiting for remote upload to complete (ID: {remote_id})"}
    
    def get_file_info(self, file_id):
        """
        Get information about a file
        
        Args:
            file_id: StreamTape file ID
            
        Returns:
            dict: File information
        """
        if not self.api_login or not self.api_key:
            return {"error": "API credentials not available"}
            
        try:
            url = f"{self.base_url}/file/info"
            params = {
                "login": self.api_login,
                "key": self.api_key,
                "file": file_id
            }
            
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"File info request failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            result = data.get("result", {})
            if not result:
                return {"error": "No file info received"}
                
            # Format file info for our use
            file_info = {
                "file_id": file_id,
                "name": result.get("name", ""),
                "size": result.get("size", 0),
                "duration": result.get("duration", 0),
                "created": result.get("created", ""),
                "fps": result.get("fps", 0),
                "width": result.get("width", 0),
                "height": result.get("height", 0),
                "url": f"https://streamtape.com/v/{file_id}/{result.get('name', '')}",
                "embed_url": f"https://streamtape.com/e/{file_id}/{result.get('name', '')}"
            }
            
            return file_info
            
        except Exception as e:
            logger.error(f"Error getting file info from StreamTape: {str(e)}")
            return {"error": str(e)}
    
    def create_monetized_link(self, file_id):
        """
        Create a monetized link for a video
        
        Args:
            file_id: StreamTape file ID
            
        Returns:
            dict: Monetized link information
        """
        if not self.api_login or not self.api_key:
            return {"error": "API credentials not available"}
            
        try:
            # First get download ticket
            url = f"{self.base_url}/file/dlticket"
            params = {
                "login": self.api_login,
                "key": self.api_key,
                "file": file_id
            }
            
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Ticket request failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            # Get the ticket
            ticket = data.get("result", {}).get("ticket")
            wait_time = data.get("result", {}).get("wait_time", 0)
            
            if not ticket:
                return {"error": "No ticket received"}
                
            # Wait if necessary (this would be handled asynchronously in production)
            if wait_time > 0:
                logger.info(f"Waiting {wait_time} seconds for ticket to be valid")
                time.sleep(wait_time)
                
            # Get the download link
            url = f"{self.base_url}/file/dl"
            params = {
                "login": self.api_login,
                "key": self.api_key,
                "file": file_id,
                "ticket": ticket
            }
            
            response = requests.get(url, params=params)
            if not response.ok:
                return {"error": f"Download link request failed: {response.status_code}"}
                
            data = response.json()
            if data.get("status") != 200:
                return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
                
            # Return the monetized link
            monetized_link = data.get("result", {}).get("url")
            
            if not monetized_link:
                return {"error": "No monetized link received"}
                
            return {
                "success": True,
                "file_id": file_id,
                "monetized_link": monetized_link
            }
            
        except Exception as e:
            logger.error(f"Error creating monetized link: {str(e)}")
            return {"error": str(e)}