"""
VibeStream - Crux Manager
Central manager for Crux framework functionality that coordinates collectors and processors
"""
import os
import logging
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any, Union

from crux.models.content import (
    Video, VideoMetadata, HostingInfo, 
    ContentSource, ProcessingStatus, ContentType
)
from crux.collectors.streamtape_service import StreamtapeService
from crux.collectors.doodstream_service import DoodStreamService
from crux.collectors.redtube_collector import RedtubeCollector
from crux.processors.video_upload_processor import VideoUploadProcessor, HostingProvider

logger = logging.getLogger(__name__)

class CruxManager:
    """
    Central manager for Crux framework functionality
    Coordinates collectors, processors, and data storage
    """
    
    def __init__(self, 
                 database=None,
                 config: Dict = None):
        """
        Initialize the Crux Manager
        
        Args:
            database: Database connection or session
            config: Configuration options
        """
        self.database = database
        self.config = config or {}
        
        # Initialize API services
        self.streamtape = StreamtapeService(
            api_login=self.config.get('STREAMTAPE_LOGIN'),
            api_key=self.config.get('STREAMTAPE_KEY')
        )
        
        self.doodstream = DoodStreamService(
            api_key=self.config.get('DOODSTREAM_API_KEY')
        )
        
        self.redtube = RedtubeCollector(
            api_key=self.config.get('REDTUBE_API_KEY')
        )
        
        # Initialize video upload processor
        self.upload_processor = VideoUploadProcessor(
            streamtape_api_login=self.config.get('STREAMTAPE_LOGIN'),
            streamtape_api_key=self.config.get('STREAMTAPE_KEY'),
            doodstream_api_key=self.config.get('DOODSTREAM_API_KEY'),
            redtube_api_key=self.config.get('REDTUBE_API_KEY')
        )
        
        # Keep track of processing jobs
        self.processing_jobs = {}
    
    def search_videos(self, 
                      query: str = None, 
                      category: str = None,
                      tags: List[str] = None,
                      page: int = 1,
                      limit: int = 20) -> Dict:
        """
        Search for videos from external sources
        
        Args:
            query: Search query
            category: Video category
            tags: List of tags
            page: Page number
            limit: Results per page
            
        Returns:
            dict: Search results
        """
        results = self.redtube.search_videos(
            query=query,
            category=category,
            tags=tags,
            page=page,
            limit=limit
        )
        
        return results
    
    def get_video_details(self, video_id: str, source: ContentSource = ContentSource.REDTUBE) -> Dict:
        """
        Get detailed information about a video
        
        Args:
            video_id: Video ID
            source: Content source
            
        Returns:
            dict: Video details
        """
        if source == ContentSource.REDTUBE:
            return self.redtube.get_video_details(video_id)
        else:
            return {"error": f"Unsupported source: {source.value}"}
    
    def import_video(self, 
                     video_id: str, 
                     source: ContentSource = ContentSource.REDTUBE,
                     providers: List[HostingProvider] = None) -> Dict:
        """
        Import a video from an external source
        
        Args:
            video_id: Video ID
            source: Content source
            providers: List of hosting providers
            
        Returns:
            dict: Processing job information
        """
        if not providers:
            providers = [HostingProvider.STREAMTAPE, HostingProvider.DOODSTREAM]
            
        # Start processing job
        if source == ContentSource.REDTUBE:
            job = self.upload_processor.process_redtube_video(video_id, providers)
        else:
            return {"error": f"Unsupported source: {source.value}"}
            
        # Store job for tracking
        if job and "id" in job:
            self.processing_jobs[job["id"]] = job
            
        return job
    
    def import_video_by_url(self, 
                           video_url: str,
                           providers: List[HostingProvider] = None) -> Dict:
        """
        Import a video from an external URL
        
        Args:
            video_url: Video URL
            providers: List of hosting providers
            
        Returns:
            dict: Processing job information
        """
        if not providers:
            providers = [HostingProvider.STREAMTAPE, HostingProvider.DOODSTREAM]
            
        # Determine source from URL
        if "redtube.com" in video_url:
            job = self.upload_processor.process_redtube_video_by_url(video_url, providers)
        else:
            return {"error": "Unsupported video URL"}
            
        # Store job for tracking
        if job and "id" in job:
            self.processing_jobs[job["id"]] = job
            
        return job
    
    def upload_local_video(self, 
                          file_path: str,
                          title: str = None,
                          description: str = None,
                          metadata: Dict = None,
                          providers: List[HostingProvider] = None) -> Dict:
        """
        Upload a local video file
        
        Args:
            file_path: Path to the local video file
            title: Video title
            description: Video description
            metadata: Additional metadata
            providers: List of hosting providers
            
        Returns:
            dict: Processing job information
        """
        if not providers:
            providers = [HostingProvider.STREAMTAPE, HostingProvider.DOODSTREAM]
            
        # Prepare metadata
        if not metadata:
            metadata = {}
            
        if title:
            metadata["title"] = title
            
        if description:
            metadata["description"] = description
            
        # Start upload job
        job = self.upload_processor.upload_local_video(file_path, metadata, providers)
        
        # Store job for tracking
        if job and "id" in job:
            self.processing_jobs[job["id"]] = job
            
        return job
    
    def check_processing_status(self, job_id: str) -> Dict:
        """
        Check the status of a processing job
        
        Args:
            job_id: Processing job ID
            
        Returns:
            dict: Updated processing job
        """
        if job_id not in self.processing_jobs:
            return {"error": f"Job not found: {job_id}"}
            
        job = self.processing_jobs[job_id]
        
        # Update job status
        updated_job = self.upload_processor.check_processing_status(job)
        self.processing_jobs[job_id] = updated_job
        
        return updated_job
    
    def create_video_from_job(self, job_id: str) -> Optional[Video]:
        """
        Create a Video object from a completed processing job
        
        Args:
            job_id: Processing job ID
            
        Returns:
            Video: Created video object, or None if job not complete
        """
        if job_id not in self.processing_jobs:
            logger.error(f"Job not found: {job_id}")
            return None
            
        job = self.processing_jobs[job_id]
        
        # Check if job is completed
        if job["status"] != ProcessingStatus.COMPLETED.value:
            logger.warning(f"Job not completed: {job_id}, status: {job['status']}")
            return None
            
        # Create hosting info
        hosting = []
        
        for provider_name, upload in job["uploads"].items():
            if upload["status"] == "success" and "file_id" in upload:
                provider = HostingProvider(provider_name)
                file_id = upload["file_id"]
                details = upload.get("details", {})
                
                url = ""
                embed_url = ""
                thumbnail_url = ""
                
                if provider == HostingProvider.STREAMTAPE:
                    url = f"https://streamtape.com/v/{file_id}"
                    embed_url = f"https://streamtape.com/e/{file_id}"
                    thumbnail_url = details.get("splash_img") or details.get("single_img") or ""
                    
                elif provider == HostingProvider.DOODSTREAM:
                    url = details.get("download_url") or f"https://dood.to/d/{file_id}"
                    embed_url = details.get("protected_embed") or ""
                    thumbnail_url = details.get("splash_img") or details.get("single_img") or ""
                
                # Get monetized URL if available
                monetized_url = ""
                if "monetized_links" in job and provider_name in job["monetized_links"]:
                    monetized_link = job["monetized_links"][provider_name]
                    if monetized_link["status"] == "success":
                        monetized_url = monetized_link["link"]
                
                hosting_info = HostingInfo(
                    provider=provider_name,
                    file_id=file_id,
                    url=url,
                    embed_url=embed_url,
                    thumbnail_url=thumbnail_url,
                    monetized_url=monetized_url,
                    is_active=True,
                    status="ready",
                    metadata=details
                )
                
                hosting.append(hosting_info)
        
        # Create metadata
        metadata = None
        if "metadata" in job:
            metadata = VideoMetadata.from_dict(job["metadata"])
        else:
            # Create basic metadata
            metadata = VideoMetadata(
                source_id=job.get("video_id") or "",
                source=ContentSource.REDTUBE if "source" in job and job["source"] == ContentSource.REDTUBE.value else ContentSource.EXTERNAL,
                title=job.get("title") or os.path.basename(job.get("file_path", "")),
                description=job.get("description") or "",
                url=job.get("download_url") or "",
                thumbnail_url="",
                duration=0,
                views=0,
                ratings=0,
                tags=[],
                categories=[]
            )
        
        # Create video object
        video = Video(
            id=str(uuid.uuid4()),
            title=metadata.title,
            description=metadata.description,
            metadata=metadata,
            hosting=hosting,
            status=ProcessingStatus.COMPLETED,
            tags=metadata.tags,
            categories=metadata.categories,
            is_featured=False,
            is_monetized=any(host.monetized_url for host in hosting),
            is_active=True,
            author_id=metadata.author_id,
            author_name=metadata.author_name,
            views=metadata.views,
            likes=metadata.ratings,
            dislikes=0
        )
        
        return video
    
    def save_video(self, video: Video) -> bool:
        """
        Save a video to the database
        
        Args:
            video: Video object
            
        Returns:
            bool: Whether the save was successful
        """
        if not self.database:
            logger.error("No database connection available")
            return False
            
        try:
            # Convert to dictionary for storage
            video_data = video.to_dict()
            
            # TODO: Implement actual database save logic based on database backend
            # For PostgreSQL with SQLAlchemy:
            # self.database.execute(
            #     "INSERT INTO videos (id, title, description, metadata, hosting, status, tags, categories, "
            #     "is_featured, is_monetized, is_active, author_id, author_name, views, likes, dislikes, "
            #     "external_id, created_at, updated_at) "
            #     "VALUES (:id, :title, :description, :metadata, :hosting, :status, :tags, :categories, "
            #     ":is_featured, :is_monetized, :is_active, :author_id, :author_name, :views, :likes, :dislikes, "
            #     ":external_id, :created_at, :updated_at)",
            #     {
            #         "id": video_data["id"],
            #         "title": video_data["title"],
            #         "description": video_data["description"],
            #         "metadata": json.dumps(video_data["metadata"]),
            #         "hosting": json.dumps(video_data["hosting"]),
            #         "status": video_data["status"],
            #         "tags": json.dumps(video_data["tags"]),
            #         "categories": json.dumps(video_data["categories"]),
            #         "is_featured": video_data["is_featured"],
            #         "is_monetized": video_data["is_monetized"],
            #         "is_active": video_data["is_active"],
            #         "author_id": video_data["author_id"],
            #         "author_name": video_data["author_name"],
            #         "views": video_data["views"],
            #         "likes": video_data["likes"],
            #         "dislikes": video_data["dislikes"],
            #         "external_id": video_data["external_id"],
            #         "created_at": video_data["created_at"],
            #         "updated_at": video_data["updated_at"]
            #     }
            # )
            
            logger.info(f"Video saved: {video.id} - {video.title}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving video: {str(e)}")
            return False
    
    def get_video(self, video_id: str) -> Optional[Video]:
        """
        Get a video from the database
        
        Args:
            video_id: Video ID
            
        Returns:
            Video: Video object, or None if not found
        """
        if not self.database:
            logger.error("No database connection available")
            return None
            
        try:
            # TODO: Implement actual database query logic based on database backend
            # For PostgreSQL with SQLAlchemy:
            # result = self.database.execute(
            #     "SELECT * FROM videos WHERE id = :id",
            #     {"id": video_id}
            # ).fetchone()
            # 
            # if not result:
            #     return None
            #
            # video_data = dict(result)
            # video_data["metadata"] = json.loads(video_data["metadata"])
            # video_data["hosting"] = json.loads(video_data["hosting"])
            # video_data["tags"] = json.loads(video_data["tags"])
            # video_data["categories"] = json.loads(video_data["categories"])
            # 
            # return Video.from_dict(video_data)
            
            logger.warning(f"Database query not implemented, video not found: {video_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error getting video: {str(e)}")
            return None
    
    def create_monetized_links(self, video_id: str) -> bool:
        """
        Create monetized links for a video
        
        Args:
            video_id: Video ID
            
        Returns:
            bool: Whether the operation was successful
        """
        video = self.get_video(video_id)
        if not video:
            logger.error(f"Video not found: {video_id}")
            return False
            
        # Create monetized links for each hosting
        updated = False
        
        for host in video.hosting:
            if not host.is_active:
                continue
                
            if host.provider == HostingProvider.STREAMTAPE.value:
                result = self.streamtape.create_monetized_link(host.file_id)
                if "error" not in result:
                    host.monetized_url = result.get("monetized_link")
                    updated = True
                    
            elif host.provider == HostingProvider.DOODSTREAM.value:
                result = self.doodstream.create_direct_link(host.file_id)
                if "error" not in result:
                    host.monetized_url = result.get("direct_link")
                    updated = True
        
        # Save if updated
        if updated:
            video.is_monetized = True
            video.updated_at = datetime.utcnow().isoformat()
            return self.save_video(video)
            
        return updated