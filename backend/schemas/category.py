
"""
Category-related schemas
"""
from typing import Optional, List
from pydantic import BaseModel, Field, validator
from datetime import datetime
import re


class CategoryBaseSchema(BaseModel):
    """Base category schema"""
    name: str = Field(min_length=1, max_length=64, description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    is_active: bool = Field(True, description="Category active status")


class CategoryCreateSchema(CategoryBaseSchema):
    """Schema for creating a new category"""
    
    @validator('name')
    def validate_name(cls, v):
        # Remove extra whitespace and validate
        v = v.strip()
        if not v:
            raise ValueError('Category name cannot be empty')
        if len(v) < 1 or len(v) > 64:
            raise ValueError('Category name must be between 1 and 64 characters')
        return v


class CategoryUpdateSchema(BaseModel):
    """Schema for updating category information"""
    name: Optional[str] = Field(None, min_length=1, max_length=64)
    description: Optional[str] = Field(None)
    is_active: Optional[bool] = Field(None)
    
    @validator('name')
    def validate_name(cls, v):
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError('Category name cannot be empty')
            if len(v) < 1 or len(v) > 64:
                raise ValueError('Category name must be between 1 and 64 characters')
        return v


class CategorySchema(CategoryBaseSchema):
    """Schema for category data response"""
    id: int = Field(description="Category ID")
    slug: str = Field(description="URL-friendly slug")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")
    video_count: Optional[int] = Field(None, description="Number of videos in category")
    
    class Config:
        from_attributes = True


class CategoryDetailSchema(CategorySchema):
    """Extended category detail schema"""
    recent_videos: Optional[List['VideoSchema']] = Field(None, description="Recent videos in category")
    
    class Config:
        from_attributes = True


class CategoryStatsSchema(BaseModel):
    """Schema for category statistics"""
    total: int = Field(ge=0, description="Total categories")
    active: int = Field(ge=0, description="Active categories")
    inactive: int = Field(ge=0, description="Inactive categories")
    with_videos: int = Field(ge=0, description="Categories with videos")
    empty: int = Field(ge=0, description="Empty categories")


class CategoryListSchema(BaseModel):
    """Schema for category list response"""
    categories: List[CategorySchema] = Field(description="List of categories")
    total: int = Field(ge=0, description="Total number of categories")
    active: int = Field(ge=0, description="Number of active categories")
