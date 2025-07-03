
"""
Monetization-related schemas
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, HttpUrl, validator
from datetime import datetime


class MonetizationSettingsSchema(BaseModel):
    """Schema for monetization settings"""
    id: int = Field(description="Setting ID")
    key: str = Field(description="Setting key")
    value: Optional[str] = Field(None, description="Setting value")
    description: Optional[str] = Field(None, description="Setting description")
    is_active: bool = Field(True, description="Setting active status")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")
    
    class Config:
        from_attributes = True


class MonetizationSettingsCreateSchema(BaseModel):
    """Schema for creating monetization settings"""
    key: str = Field(min_length=1, max_length=64, description="Setting key")
    value: str = Field(description="Setting value")
    description: Optional[str] = Field(None, description="Setting description")
    is_active: bool = Field(True, description="Setting active status")


class MonetizationSettingsUpdateSchema(BaseModel):
    """Schema for updating monetization settings"""
    value: Optional[str] = Field(None, description="Setting value")
    description: Optional[str] = Field(None, description="Setting description")
    is_active: Optional[bool] = Field(None, description="Setting active status")


class ReferralLinkSchema(BaseModel):
    """Schema for referral links"""
    id: int = Field(description="Referral link ID")
    user_id: int = Field(description="User ID")
    code: str = Field(description="Referral code")
    clicks: int = Field(0, ge=0, description="Click count")
    conversions: int = Field(0, ge=0, description="Conversion count")
    commission_rate: float = Field(0.1, ge=0, le=1, description="Commission rate")
    is_active: bool = Field(True, description="Link active status")
    created_at: datetime = Field(description="Creation timestamp")
    conversion_rate: Optional[float] = Field(None, description="Calculated conversion rate")
    
    class Config:
        from_attributes = True


class ReferralLinkCreateSchema(BaseModel):
    """Schema for creating referral links"""
    user_id: int = Field(ge=1, description="User ID")
    commission_rate: float = Field(0.1, ge=0, le=1, description="Commission rate")
    is_active: bool = Field(True, description="Link active status")


class RevenueSchema(BaseModel):
    """Schema for revenue records"""
    id: int = Field(description="Revenue record ID")
    user_id: Optional[int] = Field(None, description="User ID")
    video_id: Optional[int] = Field(None, description="Video ID")
    referral_id: Optional[int] = Field(None, description="Referral link ID")
    amount: float = Field(description="Revenue amount")
    currency: str = Field("USD", min_length=3, max_length=3, description="Currency code")
    revenue_type: str = Field(description="Revenue type")
    status: str = Field("pending", description="Payment status")
    created_at: datetime = Field(description="Creation timestamp")
    paid_at: Optional[datetime] = Field(None, description="Payment timestamp")
    
    class Config:
        from_attributes = True


class RevenueCreateSchema(BaseModel):
    """Schema for creating revenue records"""
    user_id: Optional[int] = Field(None, ge=1)
    video_id: Optional[int] = Field(None, ge=1)
    referral_id: Optional[int] = Field(None, ge=1)
    amount: float = Field(gt=0, description="Revenue amount")
    currency: str = Field("USD", min_length=3, max_length=3)
    revenue_type: str = Field(description="Revenue type")
    status: str = Field("pending", regex="^(pending|paid|cancelled)$")


class MonetizationLinkSchema(BaseModel):
    """Schema for monetization links"""
    id: int = Field(description="Link ID")
    name: str = Field(description="Link name")
    base_url: str = Field(description="Base URL")
    affiliate_id: Optional[str] = Field(None, description="Affiliate ID")
    tracking_params: Optional[Dict[str, Any]] = Field(None, description="Tracking parameters")
    is_active: bool = Field(True, description="Link active status")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last update timestamp")
    
    class Config:
        from_attributes = True


class MonetizationLinkCreateSchema(BaseModel):
    """Schema for creating monetization links"""
    name: str = Field(min_length=1, max_length=64, description="Link name")
    base_url: HttpUrl = Field(description="Base URL")
    affiliate_id: Optional[str] = Field(None, max_length=128, description="Affiliate ID")
    tracking_params: Optional[Dict[str, str]] = Field(None, description="Tracking parameters")
    is_active: bool = Field(True, description="Link active status")


class ConversionSchema(BaseModel):
    """Schema for conversion tracking"""
    id: int = Field(description="Conversion ID")
    tracking_id: str = Field(description="Tracking ID")
    video_id: Optional[int] = Field(None, description="Video ID")
    link_id: Optional[int] = Field(None, description="Link ID")
    ip_address: Optional[str] = Field(None, description="IP address")
    user_agent: Optional[str] = Field(None, description="User agent")
    referrer: Optional[str] = Field(None, description="Referrer URL")
    country_code: Optional[str] = Field(None, description="Country code")
    campaign: Optional[str] = Field(None, description="Campaign name")
    event_type: str = Field("click", description="Event type")
    created_at: datetime = Field(description="Creation timestamp")
    
    class Config:
        from_attributes = True


class ConversionCreateSchema(BaseModel):
    """Schema for creating conversion records"""
    tracking_id: str = Field(min_length=1, max_length=32, description="Tracking ID")
    video_id: Optional[int] = Field(None, ge=1)
    link_id: Optional[int] = Field(None, ge=1)
    ip_address: Optional[str] = Field(None, max_length=45)
    user_agent: Optional[str] = Field(None, max_length=256)
    referrer: Optional[str] = Field(None, max_length=512)
    country_code: Optional[str] = Field(None, min_length=2, max_length=2)
    campaign: Optional[str] = Field(None, max_length=64)
    event_type: str = Field("click", regex="^(click|conversion)$")


class GeoTargetingSchema(BaseModel):
    """Schema for geo-targeting rules"""
    id: int = Field(description="Geo-targeting rule ID")
    country_code: str = Field(description="Country code")
    link_id: int = Field(description="Monetization link ID")
    priority: int = Field(0, description="Priority level")
    is_active: bool = Field(True, description="Rule active status")
    created_at: datetime = Field(description="Creation timestamp")
    
    class Config:
        from_attributes = True


class GeoTargetingCreateSchema(BaseModel):
    """Schema for creating geo-targeting rules"""
    country_code: str = Field(min_length=2, max_length=2, description="Country code")
    link_id: int = Field(ge=1, description="Monetization link ID")
    priority: int = Field(0, ge=0, description="Priority level")
    is_active: bool = Field(True, description="Rule active status")


class MonetizationStatsSchema(BaseModel):
    """Schema for monetization statistics"""
    total_revenue: float = Field(ge=0, description="Total revenue")
    pending_revenue: float = Field(ge=0, description="Pending revenue")
    paid_revenue: float = Field(ge=0, description="Paid revenue")
    total_clicks: int = Field(ge=0, description="Total clicks")
    total_conversions: int = Field(ge=0, description="Total conversions")
    conversion_rate: float = Field(ge=0, le=1, description="Overall conversion rate")
    active_links: int = Field(ge=0, description="Active monetization links")
    active_referrals: int = Field(ge=0, description="Active referral links")
