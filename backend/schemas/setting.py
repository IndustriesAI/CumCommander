
"""
Setting-related schemas
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator
from datetime import datetime


class SettingBaseSchema(BaseModel):
    """Base setting schema"""
    key: str = Field(min_length=1, max_length=64, description="Setting key")
    value: Optional[str] = Field(None, description="Setting value")
    description: Optional[str] = Field(None, description="Setting description")
    category: str = Field("general", max_length=32, description="Setting category")
    is_public: bool = Field(False, description="Whether setting can be accessed via API")


class SettingCreateSchema(SettingBaseSchema):
    """Schema for creating a new setting"""
    
    @validator('key')
    def validate_key(cls, v):
        # Ensure key follows a valid format (alphanumeric, underscores, dots)
        import re
        if not re.match(r'^[a-zA-Z0-9_.]+$', v):
            raise ValueError('Setting key can only contain alphanumeric characters, underscores, and dots')
        return v.lower()


class SettingUpdateSchema(BaseModel):
    """Schema for updating setting information"""
    value: Optional[str] = Field(None, description="Setting value")
    description: Optional[str] = Field(None, description="Setting description")
    category: Optional[str] = Field(None, max_length=32, description="Setting category")
    is_public: Optional[bool] = Field(None, description="Whether setting can be accessed via API")


class SettingSchema(SettingBaseSchema):
    """Schema for setting data response"""
    id: int = Field(description="Setting ID")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")
    
    class Config:
        from_attributes = True


class SettingCategorySchema(BaseModel):
    """Schema for settings grouped by category"""
    category: str = Field(description="Category name")
    settings: List[SettingSchema] = Field(description="Settings in this category")
    count: int = Field(ge=0, description="Number of settings in category")


class SettingStatsSchema(BaseModel):
    """Schema for setting statistics"""
    total: int = Field(ge=0, description="Total settings")
    public: int = Field(ge=0, description="Public settings")
    private: int = Field(ge=0, description="Private settings")
    categories: int = Field(ge=0, description="Number of categories")
    by_category: Dict[str, int] = Field(description="Settings count by category")


class SettingBulkUpdateSchema(BaseModel):
    """Schema for bulk updating settings"""
    settings: List[Dict[str, Any]] = Field(min_items=1, description="List of settings to update")
    
    @validator('settings')
    def validate_settings_format(cls, v):
        for setting in v:
            if 'key' not in setting:
                raise ValueError('Each setting must have a key')
            if 'value' not in setting:
                raise ValueError('Each setting must have a value')
        return v


class PublicSettingSchema(BaseModel):
    """Schema for public settings (limited information)"""
    key: str = Field(description="Setting key")
    value: str = Field(description="Setting value")
    description: Optional[str] = Field(None, description="Setting description")
    category: str = Field(description="Setting category")
    
    class Config:
        from_attributes = True


class SettingSearchSchema(BaseModel):
    """Schema for setting search parameters"""
    q: Optional[str] = Field(None, min_length=1, max_length=100, description="Search query")
    category: Optional[str] = Field(None, max_length=32, description="Category filter")
    is_public: Optional[bool] = Field(None, description="Public setting filter")
    sort_by: str = Field("key", description="Sort field")
    sort_order: str = Field("asc", regex="^(asc|desc)$", description="Sort order")
    page: int = Field(1, ge=1, description="Page number")
    per_page: int = Field(50, ge=1, le=100, description="Items per page")
