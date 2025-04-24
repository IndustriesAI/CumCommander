"""
VibeStream - Crux Manager
This module provides a central manager for Crux processing components
"""
import os
import logging
import uuid
import json
import time
import datetime
import tempfile
import requests
from typing import Dict, List, Any, Optional, Union
from urllib.parse import urlparse

# Import collectors and services
from .collectors.redtube_collector import RedtubeCollector
from .collectors.streamtape_service import StreamtapeService
from .collectors.doodstream_service import DoodstreamService
from .collectors.eporner_collector import create_eporner_collector

# Import models
from .models.content import VideoContent, HostingProvider, HostedVideo

logger = logging.getLogger(__name__)

class CruxManager:
    """
    Central manager for Crux video processing operations
    Coordinates collectors, processors, and service providers
    """
    
    def __init__(self, config=None):
        """
        Initialize the CruxManager
        
        Args:
            config (dict, optional): Configuration dictionary
        """
        self.config = config or {}
        self.temp_dir = os.path.join(os.getcwd(), 'crux/temp')
        self.data_dir = os.path.join(os.getcwd(), 'crux/data')
        
        # Initialize collectors and service providers
        self.redtube = RedtubeCollector(config)
        self.eporner = create_eporner_collector(config)
        self.streamtape = StreamtapeService(config)
        self.doodstream = DoodstreamService(config)
        
        # Make sure directories exist
        os.makedirs(self.temp_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)
        
        logger.info("CruxManager initialized")
        
    def search_content(self, query, source='redtube', category=None, tags=None, page=1, limit=20) -> List[VideoContent]:
        """
        Search for content from a specific source
        
        Args:
            query (str): Search query
            source (str, optional): Content source. Defaults to 'redtube'.
            category (str, optional): Category filter. Defaults to None.
            tags (list, optional): Tags filter. Defaults to None.
            page (int, optional): Page number. Defaults to 1.
            limit (int, optional): Results per page. Defaults to 20.
            
        Returns:
            list: List of VideoContent objects
        """
        source = source.lower()
        if source == 'redtube':
            return self.redtube.search_videos(query, category, tags, page, limit)
        elif source == 'eporner':
            # EPorner has different parameters, so we adapt them
            order = 'top-weekly'  # Default order
            results = self.eporner.search_videos(
                query=query,
                page=page,
                per_page=limit,
                order=order
            )
            # Convert to VideoContent objects (would need proper implementation)
            return results.get('videos', [])
        else:
            logger.error(f"Unsupported content source: {source}")
            return []
            
    def get_content_by_id(self, content_id, source='redtube') -> Optional[VideoContent]:
        """
        Get specific content by ID from a source
        
        Args:
            content_id (str): Content ID
            source (str, optional): Content source. Defaults to 'redtube'.
            
        Returns:
            VideoContent: Content object or None if not found
        """
        source = source.lower()
        if source == 'redtube':
            return self.redtube.get_video_by_id(content_id)
        elif source == 'eporner':
            # Get video details from EPorner
            video_data = self.eporner.get_video_by_id(content_id)
            if not video_data:
                logger.error(f"Failed to get video from EPorner with ID: {content_id}")
                return None
            
            # Convert to VideoContent object
            try:
                # Create a proper VideoContent object from the data
                from .models.content import VideoMetadata, VideoSource
                
                # Extract basic metadata
                metadata = VideoMetadata(
                    title=video_data.get('title', 'Unknown'),
                    description=video_data.get('description', ''),
                    duration=int(video_data.get('length_sec', 0)),
                    tags=video_data.get('tags', []),
                    categories=video_data.get('categories', []),
                    thumbnail_url=video_data.get('default_thumb', {}).get('src', ''),
                    thumbnail_urls=[thumb.get('src', '') for thumb in video_data.get('thumbs', [])],
                    date_added=video_data.get('added', None)
                )
                
                # Create source information
                source = VideoSource(
                    source_id=content_id,
                    source_url=video_data.get('url', ''),
                    source_type='eporner',
                    embed_url=video_data.get('embed_url', '')
                )
                
                # Create and return the VideoContent object
                return VideoContent(
                    id=content_id,
                    metadata=metadata,
                    source=source,
                    hosting_providers=[],
                    processing_status="ready",
                    created_at=None,
                    updated_at=None
                )
            except Exception as e:
                logger.error(f"Error converting EPorner data to VideoContent: {e}")
                return None
        else:
            logger.error(f"Unsupported content source: {source}")
            return None
            
    def get_content_by_url(self, url) -> Optional[VideoContent]:
        """
        Get content from a URL
        
        Args:
            url (str): Content URL
            
        Returns:
            VideoContent: Content object or None if not found
        """
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.lower()
        path = parsed_url.path
        
        if 'redtube.com' in domain:
            return self.redtube.get_video_by_url(url)
        elif 'eporner.com' in domain:
            # Try to extract the video ID from the URL
            # EPorner URLs might look like https://www.eporner.com/video-abc123/title-of-video/
            video_id = None
            
            if path.startswith('/video-'):
                # Extract ID from path like /video-abc123/title/
                parts = path.split('/')
                if len(parts) > 1 and parts[1].startswith('video-'):
                    video_id = parts[1][6:]  # Remove 'video-' prefix
            
            if not video_id:
                logger.error(f"Could not extract EPorner video ID from URL: {url}")
                return None
                
            # Get the video with the extracted ID
            return self.get_content_by_id(video_id, source='eporner')
        else:
            logger.error(f"Unsupported URL domain: {domain}")
            return None
            
    def get_categories(self, source='redtube') -> List[Dict[str, Any]]:
        """
        Get categories from a source
        
        Args:
            source (str, optional): Content source. Defaults to 'redtube'.
            
        Returns:
            list: List of category dictionaries
        """
        source = source.lower()
        if source == 'redtube':
            return self.redtube.get_categories()
        elif source == 'eporner':
            # Get categories from EPorner
            categories_data = self.eporner.get_available_categories()
            if not categories_data or not categories_data.get('categories'):
                logger.error("Failed to get categories from EPorner")
                return []
                
            # Return the categories list
            return categories_data.get('categories', [])
        else:
            logger.error(f"Unsupported content source: {source}")
            return []
            
    def get_tags(self, source='redtube', category=None) -> List[Dict[str, Any]]:
        """
        Get tags from a source
        
        Args:
            source (str, optional): Content source. Defaults to 'redtube'.
            category (str, optional): Category filter. Defaults to None.
            
        Returns:
            list: List of tag dictionaries
        """
        if source.lower() == 'redtube':
            return self.redtube.get_tags(category)
        else:
            logger.error(f"Unsupported content source: {source}")
            return []
            
    def import_from_url(self, url, providers=None) -> Optional[VideoContent]:
        """
        Import content from a URL and upload to hosting providers
        
        Args:
            url (str): Content URL
            providers (list, optional): List of hosting providers. Defaults to ['streamtape', 'doodstream'].
            
        Returns:
            VideoContent: Processed content or None on error
        """
        # Default providers if none specified
        if providers is None:
            providers = [HostingProvider.STREAMTAPE, HostingProvider.DOODSTREAM]
        elif isinstance(providers, list) and all(isinstance(p, str) for p in providers):
            # Convert string provider names to HostingProvider enum
            providers = [HostingProvider(p.lower()) for p in providers if p.lower() in ('streamtape', 'doodstream')]
        
        # Fetch content information
        content = self.get_content_by_url(url)
        if not content:
            logger.error(f"Failed to get content from URL: {url}")
            return None
            
        # Set ID if not already set
        if not content.id:
            content.id = str(uuid.uuid4())
            
        # Set creation/update timestamps
        now = datetime.datetime.now()
        content.created_at = now
        content.updated_at = now
        
        # Update processing status
        content.processing_status = "processing"
        
        # Save initial content state
        self._save_content(content)
        
        try:
            # Download video from source
            video_path = self._download_video(content)
            if not video_path:
                content.processing_status = "error"
                content.error_message = "Failed to download video from source"
                self._save_content(content)
                return content
                
            # Upload to each hosting provider
            for provider in providers:
                try:
                    hosted_video = self._upload_to_provider(video_path, content, provider)
                    if hosted_video:
                        content.hosting_providers.append(hosted_video)
                        logger.info(f"Video uploaded to {provider.value} provider: {hosted_video.provider_id}")
                except Exception as e:
                    logger.error(f"Error uploading to {provider.value}: {e}")
                    
            # Clean up temporary file
            if os.path.exists(video_path):
                os.remove(video_path)
                
            # Update content status
            if content.hosting_providers:
                content.processing_status = "ready"
            else:
                content.processing_status = "error"
                content.error_message = "Failed to upload to any hosting provider"
                
            # Save final content state
            self._save_content(content)
            return content
            
        except Exception as e:
            logger.error(f"Error processing content: {e}")
            content.processing_status = "error"
            content.error_message = str(e)
            self._save_content(content)
            return content
            
    def upload_file(self, file_path, metadata, providers=None) -> Optional[VideoContent]:
        """
        Upload a local video file to hosting providers
        
        Args:
            file_path (str): Path to the video file
            metadata (dict): Video metadata
            providers (list, optional): List of hosting providers. Defaults to ['streamtape', 'doodstream'].
            
        Returns:
            VideoContent: Processed content or None on error
        """
        # Default providers if none specified
        if providers is None:
            providers = [HostingProvider.STREAMTAPE, HostingProvider.DOODSTREAM]
        elif isinstance(providers, list) and all(isinstance(p, str) for p in providers):
            # Convert string provider names to HostingProvider enum
            providers = [HostingProvider(p.lower()) for p in providers if p.lower() in ('streamtape', 'doodstream')]
            
        # Validate file
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return None
            
        # Create content object with metadata
        from .models.content import VideoMetadata, VideoSource
        
        # Extract filename as fallback title
        filename = os.path.basename(file_path)
        title = metadata.get('title', filename)
        
        # Create metadata object
        video_metadata = VideoMetadata(
            title=title,
            description=metadata.get('description', ''),
            duration=metadata.get('duration', 0),
            tags=metadata.get('tags', []),
            categories=metadata.get('categories', []),
            thumbnail_url=metadata.get('thumbnail_url', ''),
            thumbnail_urls=metadata.get('thumbnail_urls', []),
            date_added=datetime.datetime.now()
        )
        
        # Create source information
        source = VideoSource(
            source_id=str(uuid.uuid4()),
            source_url='',  # Local file has no source URL
            source_type='upload',
            embed_url=None
        )
        
        # Create content object
        content = VideoContent(
            id=str(uuid.uuid4()),
            metadata=video_metadata,
            source=source,
            hosting_providers=[],
            processing_status="processing",
            created_at=datetime.datetime.now(),
            updated_at=datetime.datetime.now()
        )
        
        # Save initial content state
        self._save_content(content)
        
        try:
            # Upload to each hosting provider
            for provider in providers:
                try:
                    hosted_video = self._upload_to_provider(file_path, content, provider)
                    if hosted_video:
                        content.hosting_providers.append(hosted_video)
                        logger.info(f"Video uploaded to {provider.value} provider: {hosted_video.provider_id}")
                except Exception as e:
                    logger.error(f"Error uploading to {provider.value}: {e}")
                    
            # Update content status
            if content.hosting_providers:
                content.processing_status = "ready"
            else:
                content.processing_status = "error"
                content.error_message = "Failed to upload to any hosting provider"
                
            # Save final content state
            self._save_content(content)
            return content
            
        except Exception as e:
            logger.error(f"Error processing content: {e}")
            content.processing_status = "error"
            content.error_message = str(e)
            self._save_content(content)
            return content
            
    def generate_monetization_links(self, content_id, platforms=None) -> Optional[VideoContent]:
        """
        Generate monetization links for a content item
        
        Args:
            content_id (str): Content ID
            platforms (list, optional): List of platforms to monetize. Defaults to None (all available).
            
        Returns:
            VideoContent: Updated content or None on error
        """
        # Load content
        content = self._load_content(content_id)
        if not content:
            logger.error(f"Content not found: {content_id}")
            return None
            
        # Update each hosting provider
        for i, hosted_video in enumerate(content.hosting_providers):
            provider = hosted_video.provider
            
            # Skip if not in requested platforms (if specified)
            if platforms and provider.value not in platforms:
                continue
                
            # Skip if already monetized
            if hosted_video.monetized:
                continue
                
            # Generate monetization link based on provider
            if provider == HostingProvider.STREAMTAPE:
                monetization_link = self.streamtape.generate_monetization_link(hosted_video.provider_id)
                if monetization_link:
                    content.hosting_providers[i].monetized = True
                    content.hosting_providers[i].monetization_links.append(monetization_link)
                    logger.info(f"Generated monetization link for {provider.value}: {hosted_video.provider_id}")
            elif provider == HostingProvider.DOODSTREAM:
                # DoodStream doesn't have specific monetization API, use direct link
                if hosted_video.direct_url:
                    monetization_link = {
                        'type': 'doodstream_direct',
                        'url': hosted_video.direct_url,
                        'created_at': time.strftime('%Y-%m-%d %H:%M:%S')
                    }
                    content.hosting_providers[i].monetized = True
                    content.hosting_providers[i].monetization_links.append(monetization_link)
                    logger.info(f"Generated direct link for {provider.value}: {hosted_video.provider_id}")
                    
        # Save updated content
        content.updated_at = datetime.datetime.now()
        self._save_content(content)
        return content
        
    def load_content(self, content_id) -> Optional[VideoContent]:
        """
        Load content by ID
        
        Args:
            content_id (str): Content ID
            
        Returns:
            VideoContent: Content object or None if not found
        """
        return self._load_content(content_id)
        
    def get_content_status(self, content_id) -> Dict[str, Any]:
        """
        Get processing status for content
        
        Args:
            content_id (str): Content ID
            
        Returns:
            dict: Status information
        """
        content = self._load_content(content_id)
        if not content:
            return {
                'status': 'not_found',
                'message': f"Content not found: {content_id}"
            }
            
        providers_status = {}
        for hosted_video in content.hosting_providers:
            providers_status[hosted_video.provider.value] = {
                'status': hosted_video.status,
                'monetized': hosted_video.monetized,
                'links': len(hosted_video.monetization_links) if hosted_video.monetization_links else 0
            }
            
        return {
            'content_id': content.id,
            'title': content.metadata.title,
            'status': content.processing_status,
            'error': content.error_message,
            'providers': providers_status,
            'created_at': content.created_at.isoformat() if content.created_at else None,
            'updated_at': content.updated_at.isoformat() if content.updated_at else None
        }
        
    def save_content(self, content: VideoContent) -> bool:
        """
        Save content to storage
        
        Args:
            content (VideoContent): Content to save
            
        Returns:
            bool: True if successful, False otherwise
        """
        return self._save_content(content)
        
    def _download_video(self, content: VideoContent) -> Optional[str]:
        """
        Download video from source to temporary file
        
        Args:
            content (VideoContent): Content to download
            
        Returns:
            str: Path to downloaded file or None on error
        """
        source_type = content.source.source_type
        
        if source_type == 'redtube':
            # For RedTube, we need to extract the video URL from the embed page
            # This is a simplified implementation for demonstration
            try:
                # Generate a temporary file path
                temp_file = os.path.join(self.temp_dir, f"{content.id}.mp4")
                
                # Simulate download - in a real implementation, we would:
                # 1. Fetch the embed page
                # 2. Extract the video URL
                # 3. Download the video using requests
                logger.info(f"Downloading video from {source_type}: {content.source.source_id}")
                
                # For demonstration purposes only - this will not actually download a video:
                # In a real implementation, you'd fetch the actual video and save it
                with open(temp_file, 'w') as f:
                    f.write("DEMO VIDEO CONTENT")
                    
                return temp_file
                
            except Exception as e:
                logger.error(f"Error downloading video: {e}")
                return None
        else:
            logger.error(f"Unsupported source type for download: {source_type}")
            return None
            
    def _upload_to_provider(self, file_path: str, content: VideoContent, provider: HostingProvider) -> Optional[HostedVideo]:
        """
        Upload a video file to a specific hosting provider
        
        Args:
            file_path (str): Path to the video file
            content (VideoContent): Content information
            provider (HostingProvider): Hosting provider
            
        Returns:
            HostedVideo: Hosted video information or None on error
        """
        if provider == HostingProvider.STREAMTAPE:
            return self.streamtape.upload_and_monetize(file_path, content.metadata.title)
        elif provider == HostingProvider.DOODSTREAM:
            return self.doodstream.upload_and_process(file_path)
        else:
            logger.error(f"Unsupported hosting provider: {provider}")
            return None
            
    def _save_content(self, content: VideoContent) -> bool:
        """
        Save content data to file
        
        Args:
            content (VideoContent): Content to save
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Generate file path
            file_path = os.path.join(self.data_dir, f"{content.id}.json")
            
            # Convert to JSON and save
            with open(file_path, 'w') as f:
                f.write(content.to_json())
                
            return True
        except Exception as e:
            logger.error(f"Error saving content: {e}")
            return False
            
    def _load_content(self, content_id: str) -> Optional[VideoContent]:
        """
        Load content data from file
        
        Args:
            content_id (str): Content ID
            
        Returns:
            VideoContent: Content object or None if not found
        """
        try:
            # Generate file path
            file_path = os.path.join(self.data_dir, f"{content_id}.json")
            
            # Check if file exists
            if not os.path.exists(file_path):
                logger.error(f"Content file not found: {file_path}")
                return None
                
            # Load from JSON
            with open(file_path, 'r') as f:
                return VideoContent.from_json(f.read())
                
        except Exception as e:
            logger.error(f"Error loading content: {e}")
            return None