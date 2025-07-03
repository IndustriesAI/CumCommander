
"""
Video-related schemas
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, HttpUrl, validator
from datetime import datetime


class VideoBaseSchema(BaseModel):
    """Base video schema"""
    title: str = Field(min_length=1, max_length=256, description="Video title")
    duration: Optional[int] = Field(None, ge=0, description="Video duration in seconds")
    category_id: Optional[int] = Field(None, ge=1, description="Category ID")
    tags: Optional[List[str]] = Field(None, description="Video tags")
    is_active: bool = Field(True, description="Video active status")
    is_featured: bool = Field(False, description="Featured status")
    is_trending: bool = Field(False, description="Trending status")


class VideoCreateSchema(VideoBaseSchema):
    """Schema for creating a new video"""
    source_id: str = Field(min_length=1, max_length=64, description="Source platform video ID")
    source_platform: str = Field(min_length=1, max_length=32, description="Source platform name")
    source_url: Optional[HttpUrl] = Field(None, description="Original video URL")
    thumbnail_url: Optional[HttpUrl] = Field(None, description="Thumbnail image URL")
    streamtape_url: Optional[HttpUrl] = Field(None, description="Streamtape video URL")
    streamtape_id: Optional[str] = Field(None, max_length=64, description="Streamtape video ID")
    embed_code: Optional[str] = Field(None, description="Video embed code")
    seo_title: Optional[str] = Field(None, max_length=256, description="SEO optimized title")
    seo_description: Optional[str] = Field(None, description="SEO optimized description")


class VideoUpdateSchema(BaseModel):
    """Schema for updating video information"""
    title: Optional[str] = Field(None, min_length=1, max_length=256)
    category_id: Optional[int] = Field(None, ge=1)
    tags: Optional[List[str]] = Field(None)
    is_active: Optional[bool] = Field(None)
    is_featured: Optional[bool] = Field(None)
    is_trending: Optional[bool] = Field(None)
    thumbnail_url: Optional[HttpUrl] = Field(None)
    streamtape_url: Optional[HttpUrl] = Field(None)
    streamtape_id: Optional[str] = Field(None, max_length=64)
    embed_code: Optional[str] = Field(None)
    seo_title: Optional[str] = Field(None, max_length=256)
    seo_description: Optional[str] = Field(None)


class VideoSchema(VideoBaseSchema):
    """Schema for video data response"""
    id: int = Field(description="Video ID")
    source_id: str = Field(description="Source platform video ID")
    source_platform: str = Field(description="Source platform name")
    source_url: Optional[str] = Field(None, description="Original video URL")
    thumbnail_url: Optional[str] = Field(None, description="Thumbnail image URL")
    streamtape_url: Optional[str] = Field(None, description="Streamtape video URL")
    streamtape_id: Optional[str] = Field(None, description="Streamtape video ID")
    embed_code: Optional[str] = Field(None, description="Video embed code")
    views: int = Field(0, ge=0, description="View count")
    likes: int = Field(0, ge=0, description="Like count")
    created_at: datetime = Field(description="Creation timestamp")
    processed_at: Optional[datetime] = Field(None, description="Processing completion timestamp")
    seo_title: Optional[str] = Field(None, description="SEO optimized title")
    seo_description: Optional[str] = Field(None, description="SEO optimized description")
    category: Optional[str] = Field(None, description="Category name")
    landing_page_url: Optional[str] = Field(None, description="Monetized landing page URL")
    slug: Optional[str] = Field(None, description="URL-friendly slug")
    
    class Config:
        from_attributes = True


class VideoDetailSchema(VideoSchema):
    """Extended video detail schema"""
    related_videos: Optional[List['VideoSchema']] = Field(None, description="Related videos")
    monetization: Optional['VideoMonetizationSchema'] = Field(None, description="Monetization settings")
    
    class Config:
        from_attributes = True


class VideoMonetizationSchema(BaseModel):
    """Schema for video monetization settings"""
    id: int = Field(description="Monetization ID")
    video_id: int = Field(description="Video ID")
    monetization_type: str = Field(description="Monetization type")
    ad_frequency: int = Field(30, ge=0, description="Ad frequency in seconds")
    primary_link_id: Optional[int] = Field(None, description="Primary monetization link ID")
    secondary_link_id: Optional[int] = Field(None, description="Secondary monetization link ID")
    is_active: bool = Field(True, description="Monetization active status")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")
    
    class Config:
        from_attributes = True


class VideoStatsSchema(BaseModel):
    """Schema for video statistics"""
    total: int = Field(ge=0, description="Total videos")
    active: int = Field(ge=0, description="Active videos")
    featured: int = Field(ge=0, description="Featured videos")
    trending: int = Field(ge=0, description="Trending videos")
    processed: int = Field(ge=0, description="Processed videos")
    pending: int = Field(ge=0, description="Pending videos")
    total_views: int = Field(ge=0, description="Total view count")
    total_likes: int = Field(ge=0, description="Total like count")


class VideoSearchSchema(BaseModel):
    """Schema for video search parameters"""
    q: Optional[str] = Field(None, min_length=1, max_length=100)
    category_id: Optional[int] = Field(None, ge=1)
    tags: Optional[List[str]] = Field(None)
    is_active: Optional[bool] = Field(None)
    is_featured: Optional[bool] = Field(None)
    is_trending: Optional[bool] = Field(None)
    min_duration: Optional[int] = Field(None, ge=0)
    max_duration: Optional[int] = Field(None, ge=0)
    min_views: Optional[int] = Field(None, ge=0)
    sort_by: str = Field("created_at", description="Sort field")
    sort_order: str = Field("desc", regex="^(asc|desc)$")
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)
    
    @validator('max_duration')
    def validate_duration_range(cls, v, values):
        if v is not None and 'min_duration' in values and values['min_duration'] is not None:
            if v < values['min_duration']:
                raise ValueError('max_duration must be greater than min_duration')
        return v
