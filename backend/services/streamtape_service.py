"""
StreamTape API service for video hosting
"""
import requests
import logging
import time
from urllib.parse import urlencode

from backend.core.config import Config

logger = logging.getLogger(__name__)


class StreamTapeAPI:
    """Class for interacting with the StreamTape API"""
    
    @staticmethod
    def _get_base_params():
        """Get base parameters required for all API calls"""
        return {
            'login': Config.STREAMTAPE_API_LOGIN,
            'key': Config.STREAMTAPE_API_KEY
        }
    
    @staticmethod
    def upload_video(video_url, name=None):
        """Upload a video to StreamTape from a URL"""
        # Get remote upload URL
        params = StreamTapeAPI._get_base_params()
        
        try:
            response = requests.get(
                f"{Config.STREAMTAPE_BASE_URL}/remotedl/add",
                params=params
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') != 200:
                logger.error(f"StreamTape API error: {data.get('msg')}")
                return None
            
            # Extract upload URL and add video
            upload_url = data.get('result', {}).get('url')
            if not upload_url:
                logger.error("No upload URL returned from StreamTape")
                return None
            
            # Add video URL to upload
            upload_params = {
                'url': video_url
            }
            
            if name:
                upload_params['name'] = name
            
            response = requests.get(
                upload_url,
                params=upload_params
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') != 200:
                logger.error(f"StreamTape upload error: {data.get('msg')}")
                return None
            
            # Wait for upload to process
            upload_id = data.get('result', {}).get('id')
            if not upload_id:
                logger.error("No upload ID returned from StreamTape")
                return None
            
            # Check upload status a few times
            for _ in range(5):
                time.sleep(Config.REQUEST_DELAY)
                status = StreamTapeAPI.get_upload_status(upload_id)
                
                if not status:
                    continue
                
                if status.get('status') == 'finished':
                    file_id = status.get('file', {}).get('filecode')
                    if file_id:
                        return {
                            'id': file_id,
                            'url': f"https://streamtape.com/v/{file_id}"
                        }
                elif status.get('status') == 'error':
                    logger.error(f"StreamTape upload error: {status.get('message')}")
                    return None
            
            # Return upload ID even if not finished yet
            return {
                'id': upload_id,
                'status': 'processing'
            }
            
        except Exception as e:
            logger.error(f"Error uploading to StreamTape: {str(e)}")
            return None
    
    @staticmethod
    def get_upload_status(id):
        """Check the status of a remote upload"""
        params = StreamTapeAPI._get_base_params()
        
        try:
            response = requests.get(
                f"{Config.STREAMTAPE_BASE_URL}/remotedl/status",
                params={**params, 'id': id}
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') != 200:
                logger.error(f"StreamTape API error: {data.get('msg')}")
                return None
            
            return data.get('result', {}).get(id)
        except Exception as e:
            logger.error(f"Error checking StreamTape upload status: {str(e)}")
            return None
    
    @staticmethod
    def get_video_details(file_id):
        """Get details for a specific video"""
        params = StreamTapeAPI._get_base_params()
        
        try:
            response = requests.get(
                f"{Config.STREAMTAPE_BASE_URL}/file/info",
                params={**params, 'file': file_id}
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') != 200:
                logger.error(f"StreamTape API error: {data.get('msg')}")
                return None
            
            return data.get('result', {}).get(file_id)
        except Exception as e:
            logger.error(f"Error getting StreamTape video details: {str(e)}")
            return None
    
    @staticmethod
    def get_embed_code(file_id):
        """Get the embed code for a video"""
        params = StreamTapeAPI._get_base_params()
        
        try:
            response = requests.get(
                f"{Config.STREAMTAPE_BASE_URL}/file/info",
                params={**params, 'file': file_id}
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') != 200:
                logger.error(f"StreamTape API error: {data.get('msg')}")
                return None
            
            # Create embed code manually if needed
            result = data.get('result', {}).get(file_id, {})
            
            if 'embed' not in result:
                # Create embed code
                embed_url = f"https://streamtape.com/e/{file_id}"
                embed_code = f'<iframe src="{embed_url}" width="100%" height="100%" style="border:none;overflow:hidden" allowfullscreen></iframe>'
                result['embed'] = embed_code
            
            return result
        except Exception as e:
            logger.error(f"Error getting StreamTape embed code: {str(e)}")
            return None