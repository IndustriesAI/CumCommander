"""
Mirrored.to Upload Service
Handles remote uploading from TubeCorporate videos to Mirrored.to for embedding
"""
import os
import requests
import logging
import time
import json
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import re

# Set up logging
logger = logging.getLogger(__name__)

class MirroredUploader:
    """
    Service for uploading videos from TubeCorporate to Mirrored.to
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize Mirrored.to uploader"""
        self.api_key = api_key or os.environ.get("MIRRORED_API_KEY")
        self.base_url = "https://mirrored.to"
        self.upload_url = f"{self.base_url}/api/upload"
        self.session = requests.Session()
        
        # Set headers for better compatibility
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin'
        })
        
        if self.api_key:
            self.session.headers['Authorization'] = f'Bearer {self.api_key}'
            
        logger.info("Mirrored.to uploader initialized")
    
    def upload_from_tubecorporate(self, tube_video_data: Dict[str, Any], 
                                 quality: str = "hd") -> Dict[str, Any]:
        """
        Upload video from TubeCorporate to Mirrored.to
        
        Args:
            tube_video_data (Dict): Video data from TubeCorporate
            quality (str): Quality preference (hd, sd)
            
        Returns:
            Dict: Upload result with Mirrored.to URLs and embed codes
        """
        try:
            video_id = tube_video_data.get("id")
            video_title = tube_video_data.get("title", "")
            video_url = tube_video_data.get("video_url") or tube_video_data.get("url")
            
            logger.info(f"Starting upload to Mirrored.to: {video_id} - {video_title[:50]}")
            
            if not video_url:
                logger.error(f"No video URL found for {video_id}")
                return {"error": "No video URL provided"}
            
            # Prepare upload data
            upload_data = {
                "url": video_url,
                "title": video_title,
                "description": tube_video_data.get("description", ""),
                "quality": quality,
                "source": "tubecorporate",
                "source_id": video_id
            }
            
            # Add API key if available
            if self.api_key:
                upload_data["api_key"] = self.api_key
            
            # Attempt upload via API
            try:
                response = self.session.post(self.upload_url, json=upload_data, timeout=30)
                
                if response.status_code == 200:
                    result = response.json()
                    return self._process_upload_result(result, tube_video_data)
                elif response.status_code == 429:
                    logger.warning("Rate limited by Mirrored.to, waiting...")
                    time.sleep(60)
                    return {"error": "Rate limited, retry later"}
                else:
                    logger.warning(f"API upload failed with status {response.status_code}")
                    
            except Exception as api_error:
                logger.warning(f"API upload failed: {api_error}")
            
            # Fallback to web-based upload if API fails
            return self._web_upload_fallback(tube_video_data, quality)
            
        except Exception as e:
            logger.error(f"Upload to Mirrored.to failed: {e}")
            return {"error": str(e)}
    
    def _process_upload_result(self, result: Dict[str, Any], 
                              original_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process successful upload result
        
        Args:
            result (Dict): API response from Mirrored.to
            original_data (Dict): Original TubeCorporate data
            
        Returns:
            Dict: Processed upload result
        """
        try:
            mirrored_id = result.get("id") or result.get("file_id")
            mirrored_url = result.get("url") or result.get("view_url")
            embed_code = result.get("embed") or result.get("embed_code")
            
            # Generate embed URL if not provided
            if not embed_code and mirrored_id:
                embed_url = f"{self.base_url}/embed/{mirrored_id}"
                embed_code = f'<iframe src="{embed_url}" width="640" height="360" frameborder="0" allowfullscreen></iframe>'
            
            processed_result = {
                "success": True,
                "mirrored_id": mirrored_id,
                "mirrored_url": mirrored_url,
                "embed_code": embed_code,
                "embed_url": f"{self.base_url}/embed/{mirrored_id}" if mirrored_id else None,
                "thumbnail_url": result.get("thumbnail") or original_data.get("thumbnail_url"),
                "duration": result.get("duration") or original_data.get("duration"),
                "upload_date": result.get("upload_date"),
                "status": result.get("status", "completed"),
                "quality": result.get("quality", "hd"),
                "file_size": result.get("file_size"),
                "original_source": "tubecorporate",
                "original_id": original_data.get("id")
            }
            
            logger.info(f"Successfully uploaded to Mirrored.to: {mirrored_id}")
            return processed_result
            
        except Exception as e:
            logger.error(f"Failed to process upload result: {e}")
            return {"error": f"Failed to process result: {e}"}
    
    def _web_upload_fallback(self, tube_video_data: Dict[str, Any], 
                            quality: str = "hd") -> Dict[str, Any]:
        """
        Fallback web-based upload method
        
        Args:
            tube_video_data (Dict): Video data
            quality (str): Quality preference
            
        Returns:
            Dict: Upload result
        """
        try:
            logger.info("Attempting web-based upload fallback")
            
            video_url = tube_video_data.get("video_url") or tube_video_data.get("url")
            video_title = tube_video_data.get("title", "")
            
            # Get upload page
            upload_page = self.session.get(f"{self.base_url}/upload")
            if upload_page.status_code != 200:
                return {"error": "Cannot access upload page"}
            
            # Parse upload form
            soup = BeautifulSoup(upload_page.content, 'html.parser')
            form = soup.find('form', {'id': 'upload-form'}) or soup.find('form')
            
            if not form:
                return {"error": "Upload form not found"}
            
            # Extract form data
            form_data = {}
            for input_field in form.find_all('input'):
                name = input_field.get('name')
                value = input_field.get('value', '')
                if name:
                    form_data[name] = value
            
            # Add video data
            form_data.update({
                'url': video_url,
                'title': video_title,
                'description': tube_video_data.get("description", "")[:500],  # Limit description
                'quality': quality
            })
            
            # Submit upload
            action_url = form.get('action') or '/upload'
            if not action_url.startswith('http'):
                action_url = urljoin(self.base_url, action_url)
            
            upload_response = self.session.post(action_url, data=form_data, timeout=60)
            
            if upload_response.status_code == 200:
                return self._parse_web_upload_response(upload_response.text, tube_video_data)
            else:
                return {"error": f"Web upload failed with status {upload_response.status_code}"}
                
        except Exception as e:
            logger.error(f"Web upload fallback failed: {e}")
            return {"error": f"Web upload failed: {e}"}
    
    def _parse_web_upload_response(self, response_html: str, 
                                  original_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse web upload response to extract Mirrored.to URLs
        
        Args:
            response_html (str): HTML response from upload
            original_data (Dict): Original video data
            
        Returns:
            Dict: Parsed upload result
        """
        try:
            soup = BeautifulSoup(response_html, 'html.parser')
            
            # Look for success indicators
            success_elements = soup.find_all(text=re.compile(r'upload.*success|success.*upload', re.I))
            
            if not success_elements:
                error_elements = soup.find_all(text=re.compile(r'error|failed|invalid', re.I))
                if error_elements:
                    return {"error": "Upload failed on Mirrored.to"}
            
            # Extract video ID from URL or response
            mirrored_id = None
            
            # Look for video URLs in links
            for link in soup.find_all('a', href=True):
                href = link['href']
                if 'mirrored.to' in href and '/v/' in href:
                    mirrored_id = href.split('/v/')[-1].split('?')[0].split('#')[0]
                    break
            
            # Look for embed codes
            embed_code = None
            for textarea in soup.find_all('textarea'):
                content = textarea.get_text()
                if 'iframe' in content and 'mirrored.to' in content:
                    embed_code = content
                    break
            
            if not mirrored_id:
                # Try to extract from JavaScript or meta tags
                scripts = soup.find_all('script')
                for script in scripts:
                    script_content = script.get_text()
                    match = re.search(r'mirrored\.to/v/([a-zA-Z0-9]+)', script_content)
                    if match:
                        mirrored_id = match.group(1)
                        break
            
            if mirrored_id:
                mirrored_url = f"{self.base_url}/v/{mirrored_id}"
                embed_url = f"{self.base_url}/embed/{mirrored_id}"
                
                if not embed_code:
                    embed_code = f'<iframe src="{embed_url}" width="640" height="360" frameborder="0" allowfullscreen></iframe>'
                
                result = {
                    "success": True,
                    "mirrored_id": mirrored_id,
                    "mirrored_url": mirrored_url,
                    "embed_code": embed_code,
                    "embed_url": embed_url,
                    "thumbnail_url": original_data.get("thumbnail_url"),
                    "duration": original_data.get("duration"),
                    "status": "completed",
                    "original_source": "tubecorporate",
                    "original_id": original_data.get("id"),
                    "upload_method": "web_fallback"
                }
                
                logger.info(f"Web upload successful: {mirrored_id}")
                return result
            else:
                return {"error": "Could not extract video ID from response"}
                
        except Exception as e:
            logger.error(f"Failed to parse web upload response: {e}")
            return {"error": f"Failed to parse response: {e}"}
    
    def get_video_info(self, mirrored_id: str) -> Dict[str, Any]:
        """
        Get information about uploaded video
        
        Args:
            mirrored_id (str): Mirrored.to video ID
            
        Returns:
            Dict: Video information
        """
        try:
            info_url = f"{self.base_url}/api/video/{mirrored_id}"
            response = self.session.get(info_url, timeout=30)
            
            if response.status_code == 200:
                return response.json()
            else:
                # Fallback to web scraping
                return self._scrape_video_info(mirrored_id)
                
        except Exception as e:
            logger.error(f"Failed to get video info for {mirrored_id}: {e}")
            return {"error": str(e)}
    
    def _scrape_video_info(self, mirrored_id: str) -> Dict[str, Any]:
        """
        Scrape video information from web page
        
        Args:
            mirrored_id (str): Video ID
            
        Returns:
            Dict: Scraped video info
        """
        try:
            video_url = f"{self.base_url}/v/{mirrored_id}"
            response = self.session.get(video_url, timeout=30)
            
            if response.status_code != 200:
                return {"error": "Video not found"}
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract video information
            title = ""
            title_tag = soup.find('title')
            if title_tag:
                title = title_tag.get_text().strip()
            
            # Look for video metadata
            duration = 0
            views = 0
            
            # Try to find duration and view information
            meta_elements = soup.find_all(['span', 'div'], class_=re.compile(r'duration|time|views', re.I))
            for element in meta_elements:
                text = element.get_text().strip()
                if ':' in text and len(text) < 10:  # Likely duration
                    try:
                        parts = text.split(':')
                        if len(parts) == 2:
                            duration = int(parts[0]) * 60 + int(parts[1])
                    except ValueError:
                        pass
                elif 'view' in text.lower():
                    # Extract view count
                    numbers = re.findall(r'\d+', text.replace(',', ''))
                    if numbers:
                        views = int(numbers[0])
            
            return {
                "id": mirrored_id,
                "title": title,
                "duration": duration,
                "views": views,
                "url": video_url,
                "embed_url": f"{self.base_url}/embed/{mirrored_id}",
                "status": "available"
            }
            
        except Exception as e:
            logger.error(f"Failed to scrape video info for {mirrored_id}: {e}")
            return {"error": str(e)}
    
    def generate_embed_code(self, mirrored_id: str, width: int = 640, 
                           height: int = 360, autoplay: bool = False) -> str:
        """
        Generate embed code for Mirrored.to video
        
        Args:
            mirrored_id (str): Video ID
            width (int): Embed width
            height (int): Embed height
            autoplay (bool): Enable autoplay
            
        Returns:
            str: HTML embed code
        """
        embed_url = f"{self.base_url}/embed/{mirrored_id}"
        
        if autoplay:
            embed_url += "?autoplay=1"
        
        embed_code = f'''<iframe src="{embed_url}" 
                         width="{width}" 
                         height="{height}" 
                         frameborder="0" 
                         allowfullscreen 
                         allow="autoplay; fullscreen">
                      </iframe>'''
        
        return embed_code
    
    def bulk_upload(self, tube_videos: List[Dict[str, Any]], 
                   delay_between_uploads: int = 30) -> List[Dict[str, Any]]:
        """
        Upload multiple videos with rate limiting
        
        Args:
            tube_videos (List[Dict]): List of TubeCorporate video data
            delay_between_uploads (int): Delay in seconds between uploads
            
        Returns:
            List[Dict]: List of upload results
        """
        results = []
        
        logger.info(f"Starting bulk upload of {len(tube_videos)} videos")
        
        for i, video_data in enumerate(tube_videos):
            logger.info(f"Processing video {i+1}/{len(tube_videos)}")
            
            try:
                result = self.upload_from_tubecorporate(video_data)
                results.append(result)
                
                # Rate limiting delay
                if i < len(tube_videos) - 1:  # Don't delay after last video
                    logger.info(f"Waiting {delay_between_uploads} seconds before next upload...")
                    time.sleep(delay_between_uploads)
                    
            except Exception as e:
                logger.error(f"Bulk upload failed for video {i+1}: {e}")
                results.append({"error": str(e), "video_id": video_data.get("id")})
        
        successful_uploads = len([r for r in results if r.get("success")])
        logger.info(f"Bulk upload completed: {successful_uploads}/{len(tube_videos)} successful")
        
        return results
    
    def is_available(self) -> bool:
        """
        Check if Mirrored.to service is available
        
        Returns:
            bool: True if service is accessible
        """
        try:
            response = self.session.get(self.base_url, timeout=10)
            return response.status_code == 200
        except Exception:
            return False

# Utility functions for integration
def create_mirrored_embed_html(mirrored_id: str, title: str = "", 
                              width: int = 640, height: int = 360) -> str:
    """
    Create complete HTML for Mirrored.to embed with error handling
    
    Args:
        mirrored_id (str): Mirrored.to video ID
        title (str): Video title for accessibility
        width (int): Player width
        height (int): Player height
        
    Returns:
        str: Complete HTML embed code
    """
    embed_url = f"https://mirrored.to/embed/{mirrored_id}"
    
    html = f'''
    <div class="video-player-container" style="position: relative; width: 100%; max-width: {width}px;">
        <iframe 
            src="{embed_url}"
            title="{title}"
            width="{width}"
            height="{height}"
            frameborder="0"
            allowfullscreen
            allow="autoplay; fullscreen; picture-in-picture"
            style="width: 100%; height: {height}px;"
            onload="this.style.opacity=1"
            onerror="this.style.display='none'; this.nextElementSibling.style.display='block'">
        </iframe>
        <div class="video-error-fallback" style="display: none; background: #f0f0f0; padding: 20px; text-align: center;">
            <p>Video player could not be loaded. <a href="https://mirrored.to/v/{mirrored_id}" target="_blank">Watch on Mirrored.to</a></p>
        </div>
    </div>
    '''
    
    return html

def extract_mirrored_id_from_url(url: str) -> Optional[str]:
    """
    Extract Mirrored.to video ID from various URL formats
    
    Args:
        url (str): Mirrored.to URL
        
    Returns:
        Optional[str]: Video ID if found
    """
    patterns = [
        r'mirrored\.to/v/([a-zA-Z0-9]+)',
        r'mirrored\.to/embed/([a-zA-Z0-9]+)',
        r'mirrored\.to/watch\?v=([a-zA-Z0-9]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    return None