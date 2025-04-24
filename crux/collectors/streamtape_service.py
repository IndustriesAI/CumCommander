"""
VibeStream - StreamTape Service
This module handles uploading and accessing videos on StreamTape
"""
import os
import logging
import requests
import time
import json
from typing import Dict, Any, Optional, List, Tuple
from urllib.parse import urljoin
from ..models.content import HostingProvider, HostedVideo

logger = logging.getLogger(__name__)

class StreamtapeService:
    """Service for uploading and processing videos on StreamTape"""
    
    def __init__(self, config=None):
        """
        Initialize StreamTape service
        
        Args:
            config (dict, optional): Configuration with StreamTape credentials
        """
        self.config = config or {}
        self.login = self.config.get('STREAMTAPE_LOGIN', os.environ.get('STREAMTAPE_LOGIN', ''))
        self.key = self.config.get('STREAMTAPE_KEY', os.environ.get('STREAMTAPE_KEY', ''))
        self.base_url = self.config.get('STREAMTAPE_BASE_URL', 'https://api.streamtape.com')
        self.request_delay = int(self.config.get('REQUEST_DELAY', 2))
        
        if not self.login or not self.key:
            logger.warning("StreamTape credentials not configured. Some features will be unavailable.")
            
    def _make_request(self, endpoint, params=None, method='get', files=None, data=None, timeout=30):
        """
        Make a request to the StreamTape API with rate limiting
        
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
        params['login'] = self.login
        params['key'] = self.key
        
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
            
            if response_data.get('status') != 200:
                logger.error(f"StreamTape API error: {response_data.get('msg', 'Unknown error')}")
                return None
                
            return response_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making request to StreamTape API: {e}")
            return None
        except json.JSONDecodeError:
            logger.error("Error decoding JSON response from StreamTape API")
            return None
            
    def get_upload_link(self) -> Optional[str]:
        """
        Get a temporary upload link from StreamTape
        
        Returns:
            str: Upload URL or None on error
        """
        endpoint = "/file/ul"
        result = self._make_request(endpoint)
        
        if not result or 'result' not in result:
            logger.error("Failed to get upload link from StreamTape")
            return None
            
        return result['result'].get('url')
        
    def upload_file(self, file_path: str, folder_id: str = None, video_title: str = None) -> Optional[Dict[str, Any]]:
        """
        Upload a video file to StreamTape
        
        Args:
            file_path (str): Path to the video file
            folder_id (str, optional): StreamTape folder ID. Defaults to None.
            video_title (str, optional): Video title. Defaults to None.
            
        Returns:
            dict: Upload details or None on error
        """
        # Get temporary upload URL
        upload_url = self.get_upload_link()
        if not upload_url:
            return None
            
        # Parse upload URL to extract endpoint and parameters
        try:
            # Extract the upload URL parameters to prepare for direct upload
            # Upload URL is typically something like:
            # https://uploader-XX.streamtape.com/upload?&acce1ae...
            params = {}
            
            # Prepare files for upload
            with open(file_path, 'rb') as f:
                files = {'file1': f}
                
                logger.info(f"Uploading file to StreamTape: {file_path}")
                
                try:
                    # Direct upload using the provided URL
                    response = requests.post(upload_url, files=files, timeout=600)
                    response.raise_for_status()
                    response_data = response.json()
                    
                    if response_data.get('status') != 200:
                        logger.error(f"StreamTape upload error: {response_data.get('msg', 'Unknown error')}")
                        return None
                        
                    logger.info(f"File uploaded successfully to StreamTape: {file_path}")
                    
                    # Return the result with file details
                    return response_data.get('result', {})
                    
                except requests.exceptions.RequestException as e:
                    logger.error(f"Error uploading file to StreamTape: {e}")
                    return None
                except json.JSONDecodeError:
                    logger.error("Error decoding JSON response from StreamTape upload")
                    return None
                    
        except Exception as e:
            logger.error(f"Error preparing StreamTape upload: {e}")
            return None
            
    def upload_from_url(self, url: str, folder_id: str = None) -> Optional[Dict[str, Any]]:
        """
        Upload a video from a direct URL to StreamTape
        
        Args:
            url (str): Direct URL to the video file
            folder_id (str, optional): StreamTape folder ID. Defaults to None.
            
        Returns:
            dict: Upload details or None on error
        """
        endpoint = "/remotedl/add"
        params = {
            'url': url
        }
        
        if folder_id:
            params['folder'] = folder_id
            
        result = self._make_request(endpoint, params)
        
        if not result or 'result' not in result:
            logger.error(f"Failed to add remote download from URL: {url}")
            return None
            
        return result['result']
        
    def get_file_info(self, file_id: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a file on StreamTape
        
        Args:
            file_id (str): StreamTape file ID
            
        Returns:
            dict: File information or None on error
        """
        endpoint = "/file/info"
        params = {
            'file': file_id
        }
        
        result = self._make_request(endpoint, params)
        
        if not result or 'result' not in result:
            logger.error(f"Failed to get file info for ID: {file_id}")
            return None
            
        return result['result'].get(file_id, {})
        
    def get_download_ticket(self, file_id: str) -> Optional[Tuple[str, str]]:
        """
        Get a download ticket for a file (required for generating direct download links)
        
        Args:
            file_id (str): StreamTape file ID
            
        Returns:
            tuple: (ticket, ticket_wait_time) or None on error
        """
        endpoint = "/file/dlticket"
        params = {
            'file': file_id
        }
        
        result = self._make_request(endpoint, params)
        
        if not result or 'result' not in result:
            logger.error(f"Failed to get download ticket for ID: {file_id}")
            return None
            
        ticket = result['result'].get('ticket')
        wait_time = int(result['result'].get('wait_time', 0))
        
        return (ticket, wait_time)
        
    def get_download_link(self, file_id: str, ticket: str) -> Optional[str]:
        """
        Get a direct download link for a file using a ticket
        
        Args:
            file_id (str): StreamTape file ID
            ticket (str): Download ticket
            
        Returns:
            str: Direct download URL or None on error
        """
        endpoint = "/file/dl"
        params = {
            'file': file_id,
            'ticket': ticket
        }
        
        result = self._make_request(endpoint, params)
        
        if not result or 'result' not in result:
            logger.error(f"Failed to get download link for ID: {file_id}")
            return None
            
        download_url = result['result'].get('url')
        if download_url:
            # StreamTape returns URLs with escaped parameters
            download_url = download_url.replace('\\', '')
            
        return download_url
        
    def delete_file(self, file_id: str) -> bool:
        """
        Delete a file from StreamTape
        
        Args:
            file_id (str): StreamTape file ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        endpoint = "/file/remove"
        params = {
            'file': file_id
        }
        
        result = self._make_request(endpoint, params)
        
        if not result or result.get('status') != 200:
            logger.error(f"Failed to delete file with ID: {file_id}")
            return False
            
        return True
        
    def create_hosted_video(self, file_id: str, title: str = None) -> Optional[HostedVideo]:
        """
        Create a HostedVideo object for a StreamTape file
        
        Args:
            file_id (str): StreamTape file ID
            title (str, optional): Video title. Defaults to None.
            
        Returns:
            HostedVideo: Hosted video object or None on error
        """
        # Get file info
        file_info = self.get_file_info(file_id)
        if not file_info:
            return None
            
        # Get download link for direct access
        download_url = None
        ticket_result = self.get_download_ticket(file_id)
        if ticket_result:
            ticket, wait_time = ticket_result
            if isinstance(wait_time, str):
                wait_time = int(wait_time) if wait_time.isdigit() else 0
                
            if wait_time > 0:
                logger.info(f"Waiting {wait_time} seconds for download ticket")
                time.sleep(float(wait_time))
            download_url = self.get_download_link(file_id, ticket)
            
        # Create HostedVideo object
        return HostedVideo(
            provider=HostingProvider.STREAMTAPE,
            provider_id=file_id,
            url=f"https://streamtape.com/v/{file_id}/{title or ''}",
            embed_url=f"https://streamtape.com/e/{file_id}",
            direct_url=download_url,
            thumbnail_url=None,  # StreamTape doesn't provide thumbnails via API
            download_url=download_url,
            status="ready" if file_info.get('status') == 'OK' else "error",
            monetized=False
        )
        
    def generate_monetization_link(self, file_id: str) -> Optional[Dict[str, str]]:
        """
        Generate a monetized link for a StreamTape file
        
        Args:
            file_id (str): StreamTape file ID
            
        Returns:
            dict: Monetization details or None on error
        """
        endpoint = "/file/monetize"
        params = {
            'file': file_id
        }
        
        result = self._make_request(endpoint, params)
        
        if not result or 'result' not in result:
            logger.error(f"Failed to generate monetization link for ID: {file_id}")
            return None
            
        monetization_info = result['result']
        return {
            'type': 'streamtape_monetized',
            'url': monetization_info.get('link', ''),
            'created_at': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
    def upload_and_monetize(self, file_path: str, title: str = None) -> Optional[HostedVideo]:
        """
        Upload a file to StreamTape and generate a monetized link
        
        Args:
            file_path (str): Path to the video file
            title (str, optional): Video title. Defaults to None.
            
        Returns:
            HostedVideo: Hosted video object with monetization info, or None on error
        """
        # Upload the file
        upload_result = self.upload_file(file_path, video_title=title)
        if not upload_result:
            logger.error(f"Failed to upload file: {file_path}")
            return None
            
        file_id = upload_result.get('filecode')
        if not file_id:
            logger.error("Missing file ID in upload result")
            return None
            
        # Wait for file to be processed
        logger.info(f"Waiting for file to be processed: {file_id}")
        time.sleep(5)  # Give StreamTape time to process
        
        # Create hosted video object
        hosted_video = self.create_hosted_video(file_id, title)
        if not hosted_video:
            logger.error(f"Failed to get hosted video info for ID: {file_id}")
            return None
            
        # Generate monetization link
        monetization_info = self.generate_monetization_link(file_id)
        if monetization_info:
            hosted_video.monetized = True
            hosted_video.monetization_links.append(monetization_info)
            logger.info(f"Generated monetization link for ID: {file_id}")
            
        return hosted_video