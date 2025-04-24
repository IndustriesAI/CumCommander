"""
VibeStream - Content Models
This module defines the data models for video content processing
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum
import json
import datetime

class HostingProvider(Enum):
    """Enum for supported video hosting providers"""
    STREAMTAPE = "streamtape"
    DOODSTREAM = "doodstream"

@dataclass
class VideoMetadata:
    """Video metadata structure"""
    title: str
    description: str
    duration: int  # in seconds
    tags: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)
    thumbnail_url: str = ""
    thumbnail_urls: List[str] = field(default_factory=list)
    views: int = 0
    likes: int = 0
    dislikes: int = 0
    date_added: Optional[datetime.datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/serialization"""
        return {
            'title': self.title,
            'description': self.description,
            'duration': self.duration,
            'tags': self.tags,
            'categories': self.categories,
            'thumbnail_url': self.thumbnail_url,
            'thumbnail_urls': self.thumbnail_urls,
            'views': self.views,
            'likes': self.likes,
            'dislikes': self.dislikes,
            'date_added': self.date_added.isoformat() if self.date_added else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VideoMetadata':
        """Create from dictionary"""
        date_added = None
        if data.get('date_added'):
            try:
                date_added = datetime.datetime.fromisoformat(data['date_added'])
            except (ValueError, TypeError):
                pass
        
        return cls(
            title=data.get('title', ''),
            description=data.get('description', ''),
            duration=data.get('duration', 0),
            tags=data.get('tags', []),
            categories=data.get('categories', []),
            thumbnail_url=data.get('thumbnail_url', ''),
            thumbnail_urls=data.get('thumbnail_urls', []),
            views=data.get('views', 0),
            likes=data.get('likes', 0),
            dislikes=data.get('dislikes', 0),
            date_added=date_added
        )

@dataclass
class VideoSource:
    """Original video source information"""
    source_id: str
    source_url: str
    source_type: str  # e.g., 'redtube', 'manual_upload', etc.
    embed_url: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/serialization"""
        return {
            'source_id': self.source_id,
            'source_url': self.source_url,
            'source_type': self.source_type,
            'embed_url': self.embed_url
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VideoSource':
        """Create from dictionary"""
        return cls(
            source_id=data.get('source_id', ''),
            source_url=data.get('source_url', ''),
            source_type=data.get('source_type', ''),
            embed_url=data.get('embed_url')
        )

@dataclass
class HostedVideo:
    """Information about a hosted video on a specific provider"""
    provider: HostingProvider
    provider_id: str
    url: str
    embed_url: Optional[str] = None
    direct_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    download_url: Optional[str] = None
    status: str = "pending"  # pending, processing, ready, error
    monetized: bool = False
    monetization_links: List[Dict[str, str]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/serialization"""
        return {
            'provider': self.provider.value,
            'provider_id': self.provider_id,
            'url': self.url,
            'embed_url': self.embed_url,
            'direct_url': self.direct_url,
            'thumbnail_url': self.thumbnail_url,
            'download_url': self.download_url,
            'status': self.status,
            'monetized': self.monetized,
            'monetization_links': self.monetization_links
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'HostedVideo':
        """Create from dictionary"""
        try:
            provider = HostingProvider(data.get('provider', ''))
        except ValueError:
            provider = HostingProvider.STREAMTAPE  # Default
        
        return cls(
            provider=provider,
            provider_id=data.get('provider_id', ''),
            url=data.get('url', ''),
            embed_url=data.get('embed_url'),
            direct_url=data.get('direct_url'),
            thumbnail_url=data.get('thumbnail_url'),
            download_url=data.get('download_url'),
            status=data.get('status', 'pending'),
            monetized=data.get('monetized', False),
            monetization_links=data.get('monetization_links', [])
        )

@dataclass
class VideoContent:
    """Complete video content structure"""
    id: Optional[str]
    metadata: VideoMetadata
    source: VideoSource
    hosting_providers: List[HostedVideo] = field(default_factory=list)
    processing_status: str = "pending"  # pending, processing, ready, error
    error_message: Optional[str] = None
    created_at: Optional[datetime.datetime] = None
    updated_at: Optional[datetime.datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/serialization"""
        return {
            'id': self.id,
            'metadata': self.metadata.to_dict(),
            'source': self.source.to_dict(),
            'hosting_providers': [hp.to_dict() for hp in self.hosting_providers],
            'processing_status': self.processing_status,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict())
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VideoContent':
        """Create from dictionary"""
        created_at = None
        if data.get('created_at'):
            try:
                created_at = datetime.datetime.fromisoformat(data['created_at'])
            except (ValueError, TypeError):
                pass
        
        updated_at = None
        if data.get('updated_at'):
            try:
                updated_at = datetime.datetime.fromisoformat(data['updated_at'])
            except (ValueError, TypeError):
                pass
        
        return cls(
            id=data.get('id'),
            metadata=VideoMetadata.from_dict(data.get('metadata', {})),
            source=VideoSource.from_dict(data.get('source', {})),
            hosting_providers=[
                HostedVideo.from_dict(hp) for hp in data.get('hosting_providers', [])
            ],
            processing_status=data.get('processing_status', 'pending'),
            error_message=data.get('error_message'),
            created_at=created_at,
            updated_at=updated_at
        )
    
    @classmethod
    def from_json(cls, json_str: str) -> 'VideoContent':
        """Create from JSON string"""
        return cls.from_dict(json.loads(json_str))