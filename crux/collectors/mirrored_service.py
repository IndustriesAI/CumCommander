
"""
Mirrored.it Video Upload Service
Handles video uploads and management for the Mirrored.it platform
"""
import os
import json
import time
import logging
import requests
from typing import Dict, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class MirroredService:
    """Service for uploading and managing videos on Mirrored.it"""
    
    def __init__(self):
        self.api_key = os.getenv('MIRRORED_API_KEY')
        self.user_id = os.getenv('MIRRORED_USER_ID')
        self.base_url = "https://mirrored.it/api"
        self.session = requests.Session()
        
        if not self.api_key or not self.user_id:
            logger.error("Mirrored.it API credentials not configured")
            raise ValueError("MIRRORED_API_KEY and MIRRORED_USER_ID must be set")
        
        # Set default headers
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'User-Agent': 'VibeStream-Uploader/1.0'
        })
    
    def upload_video(self, video_path: str, metadata: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Upload a video file to Mirrored.it
        
        Args:
            video_path: Path to the video file
            metadata: Video metadata (title, description, tags, etc.)
        
        Returns:
            Dict containing upload response with video URL and details
        """
        try:
            video_file = Path(video_path)
            if not video_file.exists():
                logger.error(f"Video file not found: {video_path}")
                return None
            
            # Prepare upload data
            upload_data = {
                'user_id': self.user_id,
                'title': metadata.get('title', 'Untitled Video'),
                'description': metadata.get('description', ''),
                'tags': ','.join(metadata.get('tags', [])),
                'category': metadata.get('category', 'general'),
                'is_private': metadata.get('is_private', False),
                'enable_comments': metadata.get('enable_comments', True)
            }
            
            # Upload file
            with open(video_file, 'rb') as f:
                files = {'video': (video_file.name, f, 'video/mp4')}
                
                logger.info(f"Uploading video to Mirrored.it: {video_file.name}")
                response = self.session.post(
                    f"{self.base_url}/upload",
                    data=upload_data,
                    files=files,
                    timeout=300  # 5 minute timeout for uploads
                )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"Successfully uploaded video: {result.get('video_id')}")
                return result
            else:
                logger.error(f"Upload failed: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error uploading video to Mirrored.it: {str(e)}")
            return None
    
    def get_video_info(self, video_id: str) -> Optional[Dict[str, Any]]:
        """
        Get information about an uploaded video
        
        Args:
            video_id: The Mirrored.it video ID
        
        Returns:
            Dict containing video information
        """
        try:
            response = self.session.get(f"{self.base_url}/video/{video_id}")
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get video info: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting video info: {str(e)}")
            return None
    
    def update_video_metadata(self, video_id: str, metadata: Dict[str, Any]) -> bool:
        """
        Update video metadata on Mirrored.it
        
        Args:
            video_id: The Mirrored.it video ID
            metadata: Updated metadata
        
        Returns:
            True if successful, False otherwise
        """
        try:
            update_data = {
                'title': metadata.get('title'),
                'description': metadata.get('description'),
                'tags': ','.join(metadata.get('tags', [])) if metadata.get('tags') else None,
                'category': metadata.get('category')
            }
            
            # Remove None values
            update_data = {k: v for k, v in update_data.items() if v is not None}
            
            response = self.session.patch(
                f"{self.base_url}/video/{video_id}",
                json=update_data
            )
            
            if response.status_code == 200:
                logger.info(f"Successfully updated video metadata: {video_id}")
                return True
            else:
                logger.error(f"Failed to update metadata: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error updating video metadata: {str(e)}")
            return False
    
    def delete_video(self, video_id: str) -> bool:
        """
        Delete a video from Mirrored.it
        
        Args:
            video_id: The Mirrored.it video ID
        
        Returns:
            True if successful, False otherwise
        """
        try:
            response = self.session.delete(f"{self.base_url}/video/{video_id}")
            
            if response.status_code == 200:
                logger.info(f"Successfully deleted video: {video_id}")
                return True
            else:
                logger.error(f"Failed to delete video: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting video: {str(e)}")
            return False
    
    def get_account_info(self) -> Optional[Dict[str, Any]]:
        """
        Get account information and usage statistics
        
        Returns:
            Dict containing account information
        """
        try:
            response = self.session.get(f"{self.base_url}/account")
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get account info: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting account info: {str(e)}")
            return None
    
    def check_upload_status(self, upload_id: str) -> Optional[Dict[str, Any]]:
        """
        Check the processing status of an uploaded video
        
        Args:
            upload_id: The upload ID returned from upload_video
        
        Returns:
            Dict containing status information
        """
        try:
            response = self.session.get(f"{self.base_url}/upload/status/{upload_id}")
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to check upload status: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error checking upload status: {str(e)}")
            return None
    
    def generate_embed_code(self, video_id: str, options: Dict[str, Any] = None) -> str:
        """
        Generate embed code for a video
        
        Args:
            video_id: The Mirrored.it video ID
            options: Embedding options (width, height, autoplay, etc.)
        
        Returns:
            HTML embed code
        """
        if options is None:
            options = {}
        
        width = options.get('width', 640)
        height = options.get('height', 360)
        autoplay = 'true' if options.get('autoplay', False) else 'false'
        muted = 'true' if options.get('muted', True) else 'false'
        
        embed_code = f'''
        <iframe 
            src="https://mirrored.it/embed/{video_id}?autoplay={autoplay}&muted={muted}" 
            width="{width}" 
            height="{height}" 
            frameborder="0" 
            allowfullscreen>
        </iframe>
        '''
        
        return embed_code.strip()
    
    def test_connection(self) -> bool:
        """
        Test the connection to Mirrored.it API
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = self.session.get(f"{self.base_url}/ping")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Connection test failed: {str(e)}")
            return False
