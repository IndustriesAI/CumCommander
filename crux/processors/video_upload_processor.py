"""
VibeStream - Video Upload Processor
Processes videos by uploading them to hosting services and extracting metadata
"""
import os
import logging
import json
import time
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Union

from crux.models.content import VideoMetadata, ContentSource, ProcessingStatus
from crux.collectors.streamtape_service import StreamtapeService
from crux.collectors.doodstream_service import DoodStreamService
from crux.collectors.redtube_collector import RedtubeCollector

logger = logging.getLogger(__name__)

class HostingProvider(Enum):
    """Supported video hosting providers"""
    STREAMTAPE = "streamtape"
    DOODSTREAM = "doodstream"

class VideoUploadProcessor:
    """
    Processor for uploading videos to hosting services and tracking their status
    Maintains Crux format throughout the process
    """
    
    def __init__(self, 
                 providers: List[HostingProvider] = None,
                 streamtape_api_login: str = None,
                 streamtape_api_key: str = None,
                 doodstream_api_key: str = None,
                 redtube_api_key: str = None):
        """
        Initialize the Video Upload Processor
        
        Args:
            providers: List of hosting providers to use (defaults to all)
            streamtape_api_login: StreamTape API login
            streamtape_api_key: StreamTape API key
            doodstream_api_key: DoodStream API key
            redtube_api_key: RedTube API key
        """
        # Set default providers if none specified
        if providers is None:
            providers = [HostingProvider.STREAMTAPE, HostingProvider.DOODSTREAM]
        
        self.providers = providers
        
        # Initialize service clients
        self.services = {}
        
        if HostingProvider.STREAMTAPE in providers:
            self.services[HostingProvider.STREAMTAPE] = StreamtapeService(
                api_login=streamtape_api_login, 
                api_key=streamtape_api_key
            )
            
        if HostingProvider.DOODSTREAM in providers:
            self.services[HostingProvider.DOODSTREAM] = DoodStreamService(
                api_key=doodstream_api_key
            )
            
        # Initialize RedTube collector for fetching videos
        self.redtube = RedtubeCollector(api_key=redtube_api_key)
    
    def process_redtube_video(self, video_id: str, providers: List[HostingProvider] = None) -> Dict:
        """
        Process a video from RedTube by ID
        
        Args:
            video_id: RedTube video ID
            providers: Optional override for hosting providers to use
            
        Returns:
            dict: Processing result
        """
        # Use default providers if none specified
        if providers is None:
            providers = self.providers
            
        # Validate providers
        for provider in providers:
            if provider not in self.services:
                return {
                    "success": False,
                    "status": ProcessingStatus.FAILED.value,
                    "error": f"Provider not configured: {provider.value}"
                }
                
        # Fetch video details from RedTube
        logger.info(f"Fetching RedTube video with ID: {video_id}")
        video_details = self.redtube.get_video_details(video_id)
        
        if "error" in video_details:
            return {
                "success": False,
                "status": ProcessingStatus.FAILED.value,
                "error": video_details["error"]
            }
            
        # Create processing job
        processing_job = {
            "id": f"redtube_{video_id}_{int(time.time())}",
            "video_id": video_id,
            "source": ContentSource.REDTUBE.value,
            "title": video_details.get("title", ""),
            "description": video_details.get("description", ""),
            "metadata": video_details.get("metadata", {}),
            "download_url": None,
            "status": ProcessingStatus.PROCESSING.value,
            "uploads": {},
            "start_time": datetime.utcnow().isoformat(),
            "end_time": None
        }
        
        # Find best download URL
        download_urls = video_details.get("download_urls", [])
        if download_urls and len(download_urls) > 0:
            processing_job["download_url"] = download_urls[0].get("url")
        
        # If no download URL, fail processing
        if not processing_job["download_url"]:
            processing_job["status"] = ProcessingStatus.FAILED.value
            processing_job["error"] = "No download URL available"
            processing_job["end_time"] = datetime.utcnow().isoformat()
            return processing_job
            
        # Upload to each provider
        for provider in providers:
            service = self.services[provider]
            
            # Start upload
            logger.info(f"Uploading video to {provider.value}: {video_details['title']}")
            
            upload_result = service.upload_from_url(
                processing_job["download_url"],
                name=processing_job["title"]
            )
            
            if "error" in upload_result:
                processing_job["uploads"][provider.value] = {
                    "status": "failed",
                    "error": upload_result["error"]
                }
            else:
                processing_job["uploads"][provider.value] = {
                    "status": "initiated",
                    "upload_id": upload_result.get("remote_id") if provider == HostingProvider.STREAMTAPE else upload_result.get("file_codes", [])[0] if upload_result.get("file_codes") else None,
                    "details": upload_result
                }
        
        # Check if any uploads were initiated
        any_initiated = False
        for provider, upload in processing_job["uploads"].items():
            if upload.get("status") == "initiated":
                any_initiated = True
                break
                
        # Update status
        if any_initiated:
            processing_job["status"] = ProcessingStatus.PROCESSING.value
        else:
            processing_job["status"] = ProcessingStatus.FAILED.value
            processing_job["error"] = "All uploads failed"
            processing_job["end_time"] = datetime.utcnow().isoformat()
            
        return processing_job
    
    def process_redtube_video_by_url(self, video_url: str, providers: List[HostingProvider] = None) -> Dict:
        """
        Process a video from RedTube by URL
        
        Args:
            video_url: RedTube video URL
            providers: Optional override for hosting providers to use
            
        Returns:
            dict: Processing result
        """
        # Get video details from URL
        video_details = self.redtube.get_video_by_url(video_url)
        
        if "error" in video_details:
            return {
                "success": False,
                "status": ProcessingStatus.FAILED.value,
                "error": video_details["error"]
            }
            
        # Process video using the ID
        return self.process_redtube_video(video_details["source_id"], providers)
    
    def upload_local_video(self, file_path: str, metadata: Dict = None, providers: List[HostingProvider] = None) -> Dict:
        """
        Upload a local video file to hosting providers
        
        Args:
            file_path: Path to the local video file
            metadata: Optional video metadata
            providers: Optional override for hosting providers to use
            
        Returns:
            dict: Upload result
        """
        # Use default providers if none specified
        if providers is None:
            providers = self.providers
            
        # Validate providers
        for provider in providers:
            if provider not in self.services:
                return {
                    "success": False,
                    "status": ProcessingStatus.FAILED.value,
                    "error": f"Provider not configured: {provider.value}"
                }
                
        # Validate file exists
        if not os.path.exists(file_path):
            return {
                "success": False,
                "status": ProcessingStatus.FAILED.value,
                "error": f"File not found: {file_path}"
            }
            
        # Create processing job
        file_name = os.path.basename(file_path)
        processing_job = {
            "id": f"local_{int(time.time())}",
            "file_path": file_path,
            "file_name": file_name,
            "title": metadata.get("title", file_name) if metadata else file_name,
            "description": metadata.get("description", "") if metadata else "",
            "metadata": metadata or {},
            "status": ProcessingStatus.PROCESSING.value,
            "uploads": {},
            "start_time": datetime.utcnow().isoformat(),
            "end_time": None
        }
        
        # Upload to each provider
        for provider in providers:
            service = self.services[provider]
            
            # Start upload
            logger.info(f"Uploading video to {provider.value}: {file_path}")
            
            if provider == HostingProvider.STREAMTAPE:
                upload_result = service.upload_video(
                    file_path,
                    name=processing_job["title"]
                )
            elif provider == HostingProvider.DOODSTREAM:
                upload_result = service.upload_video(file_path)
            else:
                continue
            
            if "error" in upload_result:
                processing_job["uploads"][provider.value] = {
                    "status": "failed",
                    "error": upload_result["error"]
                }
            else:
                processing_job["uploads"][provider.value] = {
                    "status": "success",
                    "file_id": upload_result.get("file_id") if provider == HostingProvider.STREAMTAPE else upload_result.get("file_code"),
                    "details": upload_result
                }
        
        # Check if any uploads were successful
        any_success = False
        for provider, upload in processing_job["uploads"].items():
            if upload.get("status") == "success":
                any_success = True
                break
                
        # Update status
        if any_success:
            processing_job["status"] = ProcessingStatus.COMPLETED.value
        else:
            processing_job["status"] = ProcessingStatus.FAILED.value
            processing_job["error"] = "All uploads failed"
            
        processing_job["end_time"] = datetime.utcnow().isoformat()
        return processing_job
    
    def check_processing_status(self, processing_job: Dict) -> Dict:
        """
        Check the status of a video processing job
        
        Args:
            processing_job: Processing job information
            
        Returns:
            dict: Updated processing job
        """
        # Skip completed or failed jobs
        if processing_job["status"] in [ProcessingStatus.COMPLETED.value, ProcessingStatus.FAILED.value]:
            return processing_job
            
        # Check status of each upload
        all_completed = True
        all_failed = True
        
        for provider_name, upload in processing_job["uploads"].items():
            provider = HostingProvider(provider_name)
            
            # Skip already succeeded or failed uploads
            if upload["status"] in ["success", "failed"]:
                all_failed = all_failed and upload["status"] == "failed"
                continue
                
            # Check initiated uploads
            if upload["status"] == "initiated":
                service = self.services[provider]
                
                # Different methods for different providers
                if provider == HostingProvider.STREAMTAPE:
                    remote_id = upload.get("upload_id")
                    if remote_id:
                        status = service.check_remote_upload_status(remote_id)
                        
                        if "error" in status:
                            upload["status"] = "failed"
                            upload["error"] = status["error"]
                        elif status["status"] == "finished":
                            upload["status"] = "success"
                            upload["file_id"] = status["file_id"]
                            upload["details"] = status
                        else:
                            # Still processing
                            upload["status"] = "initiated"
                            upload["details"] = status
                            all_completed = False
                            all_failed = False
                            
                elif provider == HostingProvider.DOODSTREAM:
                    file_code = upload.get("upload_id")
                    if file_code:
                        status = service.check_upload_status(file_code)
                        
                        if "error" in status:
                            upload["status"] = "failed"
                            upload["error"] = status["error"]
                        elif status["status"] == "Ready":
                            upload["status"] = "success"
                            upload["file_id"] = file_code
                            upload["details"] = status
                        else:
                            # Still processing
                            upload["status"] = "initiated"
                            upload["details"] = status
                            all_completed = False
                            all_failed = False
            
            # Update all_completed flag
            all_completed = all_completed and upload["status"] == "success"
            all_failed = all_failed and upload["status"] == "failed"
        
        # Update overall job status
        if all_completed:
            processing_job["status"] = ProcessingStatus.COMPLETED.value
            processing_job["end_time"] = datetime.utcnow().isoformat()
        elif all_failed:
            processing_job["status"] = ProcessingStatus.FAILED.value
            processing_job["error"] = "All uploads failed"
            processing_job["end_time"] = datetime.utcnow().isoformat()
            
        return processing_job
    
    def create_monetized_links(self, processing_job: Dict) -> Dict:
        """
        Create monetized links for a completed processing job
        
        Args:
            processing_job: Completed processing job
            
        Returns:
            dict: Updated processing job with monetized links
        """
        # Skip if not completed
        if processing_job["status"] != ProcessingStatus.COMPLETED.value:
            return processing_job
            
        # Initialize monetized links
        if "monetized_links" not in processing_job:
            processing_job["monetized_links"] = {}
            
        # Create monetized links for each successful upload
        for provider_name, upload in processing_job["uploads"].items():
            # Skip failed uploads
            if upload["status"] != "success":
                continue
                
            provider = HostingProvider(provider_name)
            service = self.services[provider]
            file_id = upload.get("file_id")
            
            if not file_id:
                continue
                
            # Create monetized link
            if provider == HostingProvider.STREAMTAPE:
                result = service.create_monetized_link(file_id)
            elif provider == HostingProvider.DOODSTREAM:
                result = service.create_direct_link(file_id)
            else:
                continue
                
            # Store result
            if "error" in result:
                processing_job["monetized_links"][provider_name] = {
                    "status": "failed",
                    "error": result["error"]
                }
            else:
                processing_job["monetized_links"][provider_name] = {
                    "status": "success",
                    "link": result.get("monetized_link") if provider == HostingProvider.STREAMTAPE else result.get("direct_link"),
                    "details": result
                }
                
        return processing_job