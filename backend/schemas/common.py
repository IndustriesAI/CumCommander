
"""
Common schemas for shared functionality
"""
from typing import Any, Dict, List, Optional, Generic, TypeVar
from pydantic import BaseModel, Field
from datetime import datetime

T = TypeVar('T')


class PaginationSchema(BaseModel):
    """Schema for pagination metadata"""
    page: int = Field(ge=1, description="Current page number")
    per_page: int = Field(ge=1, le=100, description="Items per page")
    total: int = Field(ge=0, description="Total number of items")
    pages: int = Field(ge=0, description="Total number of pages")
    has_next: bool = Field(description="Whether there is a next page")
    has_prev: bool = Field(description="Whether there is a previous page")


class ResponseSchema(BaseModel, Generic[T]):
    """Generic response schema"""
    success: bool = Field(description="Whether the request was successful")
    message: Optional[str] = Field(None, description="Response message")
    data: Optional[T] = Field(None, description="Response data")
    pagination: Optional[PaginationSchema] = Field(None, description="Pagination metadata")


class ErrorSchema(BaseModel):
    """Schema for error responses"""
    error: str = Field(description="Error type")
    message: str = Field(description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")


class StatsSchema(BaseModel):
    """Schema for statistics"""
    total: int = Field(ge=0, description="Total count")
    active: int = Field(ge=0, description="Active count")
    inactive: int = Field(ge=0, description="Inactive count")
    featured: Optional[int] = Field(None, ge=0, description="Featured count")
    trending: Optional[int] = Field(None, ge=0, description="Trending count")


class SearchSchema(BaseModel):
    """Schema for search parameters"""
    q: Optional[str] = Field(None, min_length=1, max_length=100, description="Search query")
    category_id: Optional[int] = Field(None, ge=1, description="Category filter")
    tags: Optional[List[str]] = Field(None, description="Tag filters")
    is_active: Optional[bool] = Field(None, description="Active status filter")
    is_featured: Optional[bool] = Field(None, description="Featured status filter")
    is_trending: Optional[bool] = Field(None, description="Trending status filter")
    sort_by: str = Field("created_at", description="Sort field")
    sort_order: str = Field("desc", regex="^(asc|desc)$", description="Sort order")
    page: int = Field(1, ge=1, description="Page number")
    per_page: int = Field(20, ge=1, le=100, description="Items per page")
