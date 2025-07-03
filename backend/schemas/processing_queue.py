
"""
Processing queue-related schemas
"""
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl, validator
from datetime import datetime


class ProcessingQueueBaseSchema(BaseModel):
    """Base processing queue schema"""
    source_id: str = Field(min_length=1, max_length=64, description="Source video ID")
    source_platform: str = Field(min_length=1, max_length=32, description="Source platform")
    source_url: Optional[HttpUrl] = Field(None, description="Source video URL")
    priority: int = Field(0, ge=0, description="Processing priority")


class ProcessingQueueCreateSchema(ProcessingQueueBaseSchema):
    """Schema for creating processing queue entries"""
    max_attempts: int = Field(3, ge=1, le=10, description="Maximum processing attempts")


class ProcessingQueueUpdateSchema(BaseModel):
    """Schema for updating processing queue entries"""
    status: Optional[str] = Field(None, regex="^(pending|processing|completed|failed)$")
    error: Optional[str] = Field(None, description="Error message")
    priority: Optional[int] = Field(None, ge=0, description="Processing priority")
    max_attempts: Optional[int] = Field(None, ge=1, le=10, description="Maximum processing attempts")


class ProcessingQueueSchema(ProcessingQueueBaseSchema):
    """Schema for processing queue data response"""
    id: int = Field(description="Queue entry ID")
    status: str = Field(description="Processing status")
    error: Optional[str] = Field(None, description="Error message")
    attempts: int = Field(0, ge=0, description="Current attempt count")
    max_attempts: int = Field(3, ge=1, description="Maximum attempts allowed")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")
    started_at: Optional[datetime] = Field(None, description="Processing start timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    
    class Config:
        from_attributes = True


class ProcessingQueueStatsSchema(BaseModel):
    """Schema for processing queue statistics"""
    total: int = Field(ge=0, description="Total queue entries")
    pending: int = Field(ge=0, description="Pending entries")
    processing: int = Field(ge=0, description="Currently processing")
    completed: int = Field(ge=0, description="Completed entries")
    failed: int = Field(ge=0, description="Failed entries")
    average_processing_time: Optional[float] = Field(None, description="Average processing time in seconds")
    success_rate: Optional[float] = Field(None, ge=0, le=1, description="Success rate percentage")


class ProcessingQueueListSchema(BaseModel):
    """Schema for processing queue list response"""
    items: list[ProcessingQueueSchema] = Field(description="Queue entries")
    stats: ProcessingQueueStatsSchema = Field(description="Queue statistics")
    total: int = Field(ge=0, description="Total entries")


class ProcessingQueueBatchSchema(BaseModel):
    """Schema for batch operations on processing queue"""
    ids: list[int] = Field(min_items=1, description="List of queue entry IDs")
    action: str = Field(regex="^(retry|delete|reset|prioritize)$", description="Batch action")
    priority: Optional[int] = Field(None, ge=0, description="New priority for prioritize action")
    
    @validator('priority')
    def validate_priority_for_action(cls, v, values):
        if values.get('action') == 'prioritize' and v is None:
            raise ValueError('Priority is required for prioritize action')
        return v
