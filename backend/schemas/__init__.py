
"""
Backend Schemas Module
Pydantic schemas for data validation and serialization
"""
from .user import UserSchema, UserCreateSchema, UserUpdateSchema, UserLoginSchema
from .video import VideoSchema, VideoCreateSchema, VideoUpdateSchema, VideoMonetizationSchema
from .category import CategorySchema, CategoryCreateSchema, CategoryUpdateSchema
from .monetization import (
    MonetizationSettingsSchema, ReferralLinkSchema, RevenueSchema,
    MonetizationLinkSchema, ConversionSchema, GeoTargetingSchema
)
from .processing_queue import ProcessingQueueSchema, ProcessingQueueCreateSchema
from .setting import SettingSchema, SettingCreateSchema, SettingUpdateSchema
from .common import PaginationSchema, ResponseSchema, ErrorSchema

__all__ = [
    'UserSchema', 'UserCreateSchema', 'UserUpdateSchema', 'UserLoginSchema',
    'VideoSchema', 'VideoCreateSchema', 'VideoUpdateSchema', 'VideoMonetizationSchema',
    'CategorySchema', 'CategoryCreateSchema', 'CategoryUpdateSchema',
    'MonetizationSettingsSchema', 'ReferralLinkSchema', 'RevenueSchema',
    'MonetizationLinkSchema', 'ConversionSchema', 'GeoTargetingSchema',
    'ProcessingQueueSchema', 'ProcessingQueueCreateSchema',
    'SettingSchema', 'SettingCreateSchema', 'SettingUpdateSchema',
    'PaginationSchema', 'ResponseSchema', 'ErrorSchema'
]
