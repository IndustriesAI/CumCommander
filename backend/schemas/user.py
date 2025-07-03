
"""
User-related schemas
"""
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime


class UserBaseSchema(BaseModel):
    """Base user schema"""
    username: str = Field(min_length=3, max_length=64, description="Unique username")
    email: EmailStr = Field(description="User email address")
    is_admin: bool = Field(False, description="Admin privileges")
    is_active: bool = Field(True, description="Account active status")


class UserCreateSchema(UserBaseSchema):
    """Schema for creating a new user"""
    password: str = Field(min_length=8, max_length=128, description="User password")
    confirm_password: str = Field(min_length=8, max_length=128, description="Password confirmation")
    
    @validator('confirm_password')
    def passwords_match(cls, v, values, **kwargs):
        if 'password' in values and v != values['password']:
            raise ValueError('Passwords do not match')
        return v


class UserUpdateSchema(BaseModel):
    """Schema for updating user information"""
    username: Optional[str] = Field(None, min_length=3, max_length=64)
    email: Optional[EmailStr] = Field(None)
    is_admin: Optional[bool] = Field(None)
    is_active: Optional[bool] = Field(None)
    password: Optional[str] = Field(None, min_length=8, max_length=128)


class UserLoginSchema(BaseModel):
    """Schema for user login"""
    username: str = Field(min_length=3, max_length=64, description="Username or email")
    password: str = Field(min_length=1, max_length=128, description="User password")
    remember_me: bool = Field(False, description="Remember login session")


class UserSchema(UserBaseSchema):
    """Schema for user data response"""
    id: int = Field(description="User ID")
    created_at: datetime = Field(description="Account creation timestamp")
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")
    updated_at: datetime = Field(description="Last update timestamp")
    total_revenue: Optional[float] = Field(None, description="Total revenue earned")
    pending_revenue: Optional[float] = Field(None, description="Pending revenue")
    
    class Config:
        from_attributes = True


class UserProfileSchema(UserSchema):
    """Extended user profile schema"""
    video_count: Optional[int] = Field(None, description="Number of uploaded videos")
    referral_count: Optional[int] = Field(None, description="Number of referrals")
    conversion_rate: Optional[float] = Field(None, description="Referral conversion rate")
    
    class Config:
        from_attributes = True


class UserStatsSchema(BaseModel):
    """Schema for user statistics"""
    total_users: int = Field(ge=0, description="Total registered users")
    active_users: int = Field(ge=0, description="Active users")
    admin_users: int = Field(ge=0, description="Admin users")
    new_users_today: int = Field(ge=0, description="New registrations today")
    new_users_week: int = Field(ge=0, description="New registrations this week")
