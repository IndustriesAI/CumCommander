"""
VibeStream - Content Models
Defines data models for content objects in the Crux format
"""
import json
from enum import Enum
from datetime import datetime
from typing import Dict, List, Optional, Any, Union

class ContentSource(Enum):
    """Sources of content"""
    REDTUBE = "redtube"
    LOCAL = "local"
    YOUTUBE = "youtube"
    VIMEO = "vimeo"
    STREAMTAPE = "streamtape"
    DOODSTREAM = "doodstream"
    EXTERNAL = "external"

class ProcessingStatus(Enum):
    """Processing status values"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    MONETIZED = "monetized"

class ContentType(Enum):
    """Types of content"""
    VIDEO = "video"
    AUDIO = "audio"
    IMAGE = "image"
    TEXT = "text"

class VideoMetadata:
    """
    Metadata for video content
    """
    
    def __init__(
        self,
        source_id: str,
        source: ContentSource,
        title: str,
        description: str = "",
        url: str = "",
        thumbnail_url: str = "",
        duration: int = 0,
        views: int = 0,
        ratings: int = 0,
        tags: List[str] = None,
        categories: List[str] = None,
        date_published: str = "",
        author_id: str = "",
        author_name: str = "",
        width: int = 0,
        height: int = 0,
        fps: float = 0,
        video_codec: str = "",
        audio_codec: str = "",
        size_bytes: int = 0,
        external_id: str = ""
    ):
        """
        Initialize video metadata
        
        Args:
            source_id: Original ID from the source
            source: Content source
            title: Video title
            description: Video description
            url: Original video URL
            thumbnail_url: URL of video thumbnail
            duration: Duration in seconds
            views: View count
            ratings: Rating count (likes)
            tags: List of tags
            categories: List of categories
            date_published: Publication date string
            author_id: Author/uploader ID
            author_name: Author/uploader name
            width: Video width in pixels
            height: Video height in pixels
            fps: Frames per second
            video_codec: Video codec
            audio_codec: Audio codec
            size_bytes: File size in bytes
            external_id: ID in external system
        """
        self.source_id = source_id
        self.source = source
        self.title = title
        self.description = description
        self.url = url
        self.thumbnail_url = thumbnail_url
        self.duration = duration
        self.views = views
        self.ratings = ratings
        self.tags = tags or []
        self.categories = categories or []
        self.date_published = date_published
        self.author_id = author_id
        self.author_name = author_name
        self.width = width
        self.height = height
        self.fps = fps
        self.video_codec = video_codec
        self.audio_codec = audio_codec
        self.size_bytes = size_bytes
        self.external_id = external_id
        self.created_at = datetime.utcnow().isoformat()
        self.updated_at = self.created_at
        
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "source_id": self.source_id,
            "source": self.source.value,
            "title": self.title,
            "description": self.description,
            "url": self.url,
            "thumbnail_url": self.thumbnail_url,
            "duration": self.duration,
            "views": self.views,
            "ratings": self.ratings,
            "tags": self.tags,
            "categories": self.categories,
            "date_published": self.date_published,
            "author_id": self.author_id,
            "author_name": self.author_name,
            "width": self.width,
            "height": self.height,
            "fps": self.fps,
            "video_codec": self.video_codec,
            "audio_codec": self.audio_codec,
            "size_bytes": self.size_bytes,
            "external_id": self.external_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
        
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict())
        
    @classmethod
    def from_dict(cls, data: Dict) -> 'VideoMetadata':
        """Create from dictionary"""
        source = ContentSource(data.get("source")) if data.get("source") else ContentSource.EXTERNAL
        
        return cls(
            source_id=data.get("source_id", ""),
            source=source,
            title=data.get("title", ""),
            description=data.get("description", ""),
            url=data.get("url", ""),
            thumbnail_url=data.get("thumbnail_url", ""),
            duration=data.get("duration", 0),
            views=data.get("views", 0),
            ratings=data.get("ratings", 0),
            tags=data.get("tags", []),
            categories=data.get("categories", []),
            date_published=data.get("date_published", ""),
            author_id=data.get("author_id", ""),
            author_name=data.get("author_name", ""),
            width=data.get("width", 0),
            height=data.get("height", 0),
            fps=data.get("fps", 0),
            video_codec=data.get("video_codec", ""),
            audio_codec=data.get("audio_codec", ""),
            size_bytes=data.get("size_bytes", 0),
            external_id=data.get("external_id", "")
        )
        
    @classmethod
    def from_json(cls, json_str: str) -> 'VideoMetadata':
        """Create from JSON string"""
        return cls.from_dict(json.loads(json_str))

class HostingInfo:
    """
    Information about a video on a hosting provider
    """
    
    def __init__(
        self,
        provider: str,
        file_id: str,
        url: str,
        embed_url: str = "",
        thumbnail_url: str = "",
        monetized_url: str = "",
        is_active: bool = True,
        status: str = "ready",
        metadata: Dict = None
    ):
        """
        Initialize hosting info
        
        Args:
            provider: Hosting provider name
            file_id: File ID on the provider
            url: Video URL
            embed_url: Embed URL
            thumbnail_url: Thumbnail URL
            monetized_url: Monetized URL
            is_active: Whether the hosting is active
            status: Status of the video on the provider
            metadata: Additional provider-specific metadata
        """
        self.provider = provider
        self.file_id = file_id
        self.url = url
        self.embed_url = embed_url
        self.thumbnail_url = thumbnail_url
        self.monetized_url = monetized_url
        self.is_active = is_active
        self.status = status
        self.metadata = metadata or {}
        self.created_at = datetime.utcnow().isoformat()
        self.updated_at = self.created_at
        
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "provider": self.provider,
            "file_id": self.file_id,
            "url": self.url,
            "embed_url": self.embed_url,
            "thumbnail_url": self.thumbnail_url,
            "monetized_url": self.monetized_url,
            "is_active": self.is_active,
            "status": self.status,
            "metadata": self.metadata,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
        
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict())
        
    @classmethod
    def from_dict(cls, data: Dict) -> 'HostingInfo':
        """Create from dictionary"""
        return cls(
            provider=data.get("provider", ""),
            file_id=data.get("file_id", ""),
            url=data.get("url", ""),
            embed_url=data.get("embed_url", ""),
            thumbnail_url=data.get("thumbnail_url", ""),
            monetized_url=data.get("monetized_url", ""),
            is_active=data.get("is_active", True),
            status=data.get("status", "ready"),
            metadata=data.get("metadata", {})
        )
        
    @classmethod
    def from_json(cls, json_str: str) -> 'HostingInfo':
        """Create from JSON string"""
        return cls.from_dict(json.loads(json_str))

class Video:
    """
    Video content object in Crux format
    """
    
    def __init__(
        self,
        id: str,
        title: str,
        description: str = "",
        metadata: Union[VideoMetadata, Dict] = None,
        hosting: List[Union[HostingInfo, Dict]] = None,
        status: ProcessingStatus = ProcessingStatus.PENDING,
        tags: List[str] = None,
        categories: List[str] = None,
        is_featured: bool = False,
        is_monetized: bool = False,
        is_active: bool = True,
        author_id: str = "",
        author_name: str = "",
        views: int = 0,
        likes: int = 0,
        dislikes: int = 0,
        external_id: str = ""
    ):
        """
        Initialize video
        
        Args:
            id: Unique ID in our system
            title: Video title
            description: Video description
            metadata: Video metadata
            hosting: Hosting information
            status: Processing status
            tags: List of tags
            categories: List of categories
            is_featured: Whether the video is featured
            is_monetized: Whether the video is monetized
            is_active: Whether the video is active
            author_id: Author/uploader ID
            author_name: Author/uploader name
            views: View count
            likes: Like count
            dislikes: Dislike count
            external_id: ID in external system
        """
        self.id = id
        self.title = title
        self.description = description
        
        # Handle metadata
        if isinstance(metadata, VideoMetadata):
            self.metadata = metadata
        elif isinstance(metadata, dict):
            self.metadata = VideoMetadata.from_dict(metadata)
        else:
            self.metadata = VideoMetadata(
                source_id=id,
                source=ContentSource.EXTERNAL,
                title=title,
                description=description
            )
            
        # Handle hosting info
        self.hosting = []
        if hosting:
            for host in hosting:
                if isinstance(host, HostingInfo):
                    self.hosting.append(host)
                elif isinstance(host, dict):
                    self.hosting.append(HostingInfo.from_dict(host))
                    
        self.status = status
        self.tags = tags or []
        self.categories = categories or []
        self.is_featured = is_featured
        self.is_monetized = is_monetized
        self.is_active = is_active
        self.author_id = author_id
        self.author_name = author_name
        self.views = views
        self.likes = likes
        self.dislikes = dislikes
        self.external_id = external_id
        self.created_at = datetime.utcnow().isoformat()
        self.updated_at = self.created_at
        
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "metadata": self.metadata.to_dict(),
            "hosting": [host.to_dict() for host in self.hosting],
            "status": self.status.value,
            "tags": self.tags,
            "categories": self.categories,
            "is_featured": self.is_featured,
            "is_monetized": self.is_monetized,
            "is_active": self.is_active,
            "author_id": self.author_id,
            "author_name": self.author_name,
            "views": self.views,
            "likes": self.likes,
            "dislikes": self.dislikes,
            "external_id": self.external_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
        
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict())
        
    @classmethod
    def from_dict(cls, data: Dict) -> 'Video':
        """Create from dictionary"""
        # Handle metadata
        metadata = None
        if "metadata" in data:
            metadata = VideoMetadata.from_dict(data["metadata"])
            
        # Handle hosting
        hosting = []
        if "hosting" in data and isinstance(data["hosting"], list):
            for host in data["hosting"]:
                hosting.append(HostingInfo.from_dict(host))
                
        # Handle status
        status = ProcessingStatus.PENDING
        if "status" in data:
            try:
                status = ProcessingStatus(data["status"])
            except ValueError:
                pass
                
        return cls(
            id=data.get("id", ""),
            title=data.get("title", ""),
            description=data.get("description", ""),
            metadata=metadata,
            hosting=hosting,
            status=status,
            tags=data.get("tags", []),
            categories=data.get("categories", []),
            is_featured=data.get("is_featured", False),
            is_monetized=data.get("is_monetized", False),
            is_active=data.get("is_active", True),
            author_id=data.get("author_id", ""),
            author_name=data.get("author_name", ""),
            views=data.get("views", 0),
            likes=data.get("likes", 0),
            dislikes=data.get("dislikes", 0),
            external_id=data.get("external_id", "")
        )
        
    @classmethod
    def from_json(cls, json_str: str) -> 'Video':
        """Create from JSON string"""
        return cls.from_dict(json.loads(json_str))
    
    def get_best_thumbnail(self) -> str:
        """Get the best available thumbnail URL"""
        # Check if any hosting has a thumbnail
        for host in self.hosting:
            if host.thumbnail_url:
                return host.thumbnail_url
                
        # Fall back to metadata thumbnail
        return self.metadata.thumbnail_url
    
    def get_best_streaming_url(self) -> str:
        """Get the best available streaming URL"""
        # Check if any hosting is active
        active_hosts = [host for host in self.hosting if host.is_active]
        
        if not active_hosts:
            return self.metadata.url
            
        # Prefer certain providers
        for provider in [ContentSource.STREAMTAPE.value, ContentSource.DOODSTREAM.value]:
            for host in active_hosts:
                if host.provider == provider:
                    return host.url
                    
        # Fall back to first active host
        return active_hosts[0].url
    
    def get_best_embed_url(self) -> str:
        """Get the best available embed URL"""
        # Check if any hosting is active
        active_hosts = [host for host in self.hosting if host.is_active]
        
        if not active_hosts:
            return ""
            
        # Prefer certain providers
        for provider in [ContentSource.STREAMTAPE.value, ContentSource.DOODSTREAM.value]:
            for host in active_hosts:
                if host.provider == provider and host.embed_url:
                    return host.embed_url
                    
        # Fall back to first active host with embed URL
        for host in active_hosts:
            if host.embed_url:
                return host.embed_url
                
        return ""
    
    def get_best_monetized_url(self) -> str:
        """Get the best available monetized URL"""
        # Check if any hosting is active
        active_hosts = [host for host in self.hosting if host.is_active]
        
        if not active_hosts:
            return ""
            
        # Prefer certain providers
        for provider in [ContentSource.STREAMTAPE.value, ContentSource.DOODSTREAM.value]:
            for host in active_hosts:
                if host.provider == provider and host.monetized_url:
                    return host.monetized_url
                    
        # Fall back to first active host with monetized URL
        for host in active_hosts:
            if host.monetized_url:
                return host.monetized_url
                
        return ""