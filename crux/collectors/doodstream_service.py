"""
VibeStream - DoodStream Service
This module handles uploading and accessing videos on DoodStream
"""
import os
import logging
import requests
import time
import json
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin
from ..models.content import HostingProvider, HostedVideo

logger = logging.getLogger(__name__)

class DoodstreamService:
    """Service for uploading and processing videos on DoodStream"""
    
    def __init__(self, config=None):
        """
        Initialize DoodStream service
        
        Args:
            config (dict, optional): Configuration with DoodStream credentials
        """
        self.config = config or {}
        self.api_key = self.config.get('DOODSTREAM_API_KEY', os.environ.get('DOODSTREAM_API_KEY', ''))
        self.base_url = "https://doodapi.com/api"
        self.request_delay = int(self.config.get('REQUEST_DELAY', 2))
        
        if not self.api_key:
            logger.warning("DoodStream API key not configured. Some features will be unavailable.")
            
    def _make_request(self, endpoint, params=None, method='get', files=None, data=None, timeout=30):
        """
        Make a request to the DoodStream API with rate limiting
        
        Args:
            endpoint (str): API endpoint
            params (dict, optional): Query parameters
            method (str, optional): HTTP method. Defaults to 'get'.
            files (dict, optional): Files to upload. Defaults to None.
            data (dict, optional): Form data. Defaults to None.
            timeout (int, optional): Request timeout in seconds. Defaults to 30.
            
        Returns:
            dict: Response data or None on error
        """
        params = params or {}
        params['key'] = self.api_key
        
        url = urljoin(self.base_url, endpoint)
        
        try:
            # Rate limiting
            time.sleep(self.request_delay)
            
            if method.lower() == 'get':
                response = requests.get(url, params=params, timeout=timeout)
            elif method.lower() == 'post':
                response = requests.post(url, params=params, files=files, data=data, timeout=timeout)
            else:
                logger.error(f"Unsupported HTTP method: {method}")
                return None
                
            response.raise_for_status()
            response_data = response.json()
            
            if response_data.get('status') != 200 and response_data.get('msg') != 'OK':
                logger.error(f"DoodStream API error: {response_data.get('msg', 'Unknown error')}")
                return None
                
            return response_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making request to DoodStream API: {e}")
            return None
        except json.JSONDecodeError:
            logger.error("Error decoding JSON response from DoodStream API")
            return None
            
    def account_info(self) -> Optional[Dict[str, Any]]:
        """
        Get account information
        
        Returns:
            dict: Account information or None on error
        """
        endpoint = "/account/info"
        result = self._make_request(endpoint)
        
        if not result or result.get('status') != 200:
            logger.error("Failed to get account information from DoodStream")
            return None
            
        return result['result']
        
    def upload_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Upload a video file to DoodStream
        
        Args:
            file_path (str): Path to the video file
            
        Returns:
            dict: Upload details or None on error
        """
        # Get upload server
        endpoint = "/upload/server"
        server_result = self._make_request(endpoint)
        
        if not server_result or server_result.get('status') != 200:
            logger.error("Failed to get upload server from DoodStream")
            return None
            
        upload_url = server_result['result'].get('uploadServer', '')
        if not upload_url:
            logger.error("Invalid upload server from DoodStream")
            return None
            
        # Prepare for upload
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                
                logger.info(f"Uploading file to DoodStream: {file_path}")
                
                try:
                    # Upload to the server
                    upload_response = requests.post(
                        upload_url, 
                        files=files, 
                        data={'api_key': self.api_key},
                        timeout=600
                    )
                    upload_response.raise_for_status()
                    upload_data = upload_response.json()
                    
                    if upload_data.get('status') != 200 and upload_data.get('msg') != 'OK':
                        logger.error(f"DoodStream upload error: {upload_data.get('msg', 'Unknown error')}")
                        return None
                        
                    logger.info(f"File uploaded successfully to DoodStream: {file_path}")
                    
                    # Return the result with file details
                    return upload_data.get('result', {})
                    
                except requests.exceptions.RequestException as e:
                    logger.error(f"Error uploading file to DoodStream: {e}")
                    return None
                except json.JSONDecodeError:
                    logger.error("Error decoding JSON response from DoodStream upload")
                    return None
        except Exception as e:
            logger.error(f"Error preparing DoodStream upload: {e}")
            return None
            
    def upload_from_url(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Upload a video from a direct URL to DoodStream
        
        Args:
            url (str): Direct URL to the video file
            
        Returns:
            dict: Upload details or None on error
        """
        endpoint = "/upload/url"
        params = {
            'url': url
        }
        
        result = self._make_request(endpoint, params)
        
        if not result or result.get('status') != 200:
            logger.error(f"Failed to add remote upload from URL: {url}")
            return None
            
        return result['result']
        
    def get_file_info(self, file_code: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a file on DoodStream
        
        Args:
            file_code (str): DoodStream file code
            
        Returns:
            dict: File information or None on error
        """
        endpoint = "/file/info"
        params = {
            'file_code': file_code
        }
        
        result = self._make_request(endpoint, params)
        
        if not result or result.get('status') != 200:
            logger.error(f"Failed to get file info for code: {file_code}")
            return None
            
        return result['result'].get(file_code, {})
        
    def get_direct_link(self, file_code: str) -> Optional[str]:
        """
        Get direct download link for a file
        
        Args:
            file_code (str): DoodStream file code
            
        Returns:
            str: Direct download URL or None on error
        """
        endpoint = "/file/direct_link"
        params = {
            'file_code': file_code
        }
        
        result = self._make_request(endpoint, params)
        
        if not result or result.get('status') != 200:
            logger.error(f"Failed to get direct link for code: {file_code}")
            return None
            
        # DoodStream returns a list of direct links in different qualities
        direct_links = result.get('result', [])
        if not direct_links:
            return None
            
        # Return the highest quality link (usually the last one)
        return direct_links[-1].get('url')
        
    def delete_file(self, file_code: str) -> bool:
        """
        Delete a file from DoodStream
        
        Args:
            file_code (str): DoodStream file code
            
        Returns:
            bool: True if successful, False otherwise
        """
        endpoint = "/file/remove"
        params = {
            'file_code': file_code
        }
        
        result = self._make_request(endpoint, params)
        
        if not result or result.get('status') != 200:
            logger.error(f"Failed to delete file with code: {file_code}")
            return False
            
        return True
        
    def create_hosted_video(self, file_code: str) -> Optional[HostedVideo]:
        """
        Create a HostedVideo object for a DoodStream file
        
        Args:
            file_code (str): DoodStream file code
            
        Returns:
            HostedVideo: Hosted video object or None on error
        """
        # Get file info
        file_info = self.get_file_info(file_code)
        if not file_info:
            return None
            
        # Get direct link
        direct_url = self.get_direct_link(file_code)
        
        # Extract information from file info
        title = file_info.get('title', '')
        status = file_info.get('status', 'error')
        thumbnail = file_info.get('splash_img', '')
        
        # Create main URL and embed URL
        url = f"https://dood.to/d/{file_code}"
        embed_url = f"https://dood.to/e/{file_code}"
        
        # Create HostedVideo object
        return HostedVideo(
            provider=HostingProvider.DOODSTREAM,
            provider_id=file_code,
            url=url,
            embed_url=embed_url,
            direct_url=direct_url,
            thumbnail_url=thumbnail,
            download_url=direct_url,
            status="ready" if status == "1" or status == 1 else "error",
            monetized=False
        )
        
    def check_upload_status(self, file_code: str) -> str:
        """
        Check the status of an uploaded file
        
        Args:
            file_code (str): DoodStream file code
            
        Returns:
            str: Status string (pending, processing, ready, error)
        """
        file_info = self.get_file_info(file_code)
        if not file_info:
            return "error"
            
        status = file_info.get('status', '')
        
        if status == "1" or status == 1:
            return "ready"
        elif status == "0" or status == 0:
            return "processing"
        else:
            return "error"
            
    def upload_and_process(self, file_path: str) -> Optional[HostedVideo]:
        """
        Upload a file to DoodStream and wait for processing
        
        Args:
            file_path (str): Path to the video file
            
        Returns:
            HostedVideo: Hosted video object or None on error
        """
        # Upload the file
        upload_result = self.upload_file(file_path)
        if not upload_result:
            logger.error(f"Failed to upload file: {file_path}")
            return None
            
        file_code = upload_result.get('filecode')
        if not file_code:
            logger.error("Missing file code in upload result")
            return None
            
        # Wait for file to be processed (with timeout)
        logger.info(f"Waiting for file to be processed: {file_code}")
        
        max_attempts = 10
        for attempt in range(max_attempts):
            status = self.check_upload_status(file_code)
            if status == "ready":
                break
            elif status == "error":
                logger.error(f"Error processing file: {file_code}")
                return None
                
            logger.info(f"File still processing ({attempt+1}/{max_attempts}): {file_code}")
            time.sleep(5)  # Wait 5 seconds between checks
            
        # Create hosted video object
        return self.create_hosted_video(file_code)