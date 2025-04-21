"""
VibeStream - Monetization Routes
FastAPI version
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from datetime import datetime

from database import get_db
from models import Video, User, MonetizationLink, GeoTargeting, VideoMonetization
from auth_routes import get_current_user
from admin_routes import require_admin

# Create router
router = APIRouter()

# Pydantic models
class MonetizationLinkBase(BaseModel):
    name: str
    base_url: HttpUrl
    affiliate_id: Optional[str] = None
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    is_active: bool = True

class MonetizationLinkCreate(MonetizationLinkBase):
    pass

class MonetizationLinkResponse(MonetizationLinkBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

class GeoTargetingBase(BaseModel):
    country_code: str
    link_id: int
    priority: int = 0
    is_active: bool = True

class GeoTargetingCreate(GeoTargetingBase):
    pass

class GeoTargetingResponse(GeoTargetingBase):
    id: int
    link: Optional[MonetizationLinkResponse] = None
    
    class Config:
        orm_mode = True

class VideoMonetizationBase(BaseModel):
    video_id: int
    monetization_type: str  # 'default', 'ads', 'links', 'both', 'none'
    ad_frequency: Optional[int] = None
    primary_link_id: Optional[int] = None
    secondary_link_id: Optional[int] = None
    is_active: bool = True

class VideoMonetizationCreate(VideoMonetizationBase):
    pass

class VideoMonetizationResponse(VideoMonetizationBase):
    id: int
    primary_link: Optional[MonetizationLinkResponse] = None
    secondary_link: Optional[MonetizationLinkResponse] = None
    
    class Config:
        orm_mode = True

# Monetization links
@router.get("/links", response_model=List[MonetizationLinkResponse])
async def get_monetization_links(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get all monetization links"""
    links = db.query(MonetizationLink).all()
    return links

@router.post("/links", response_model=MonetizationLinkResponse)
async def create_monetization_link(
    link: MonetizationLinkCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Create new monetization link"""
    new_link = MonetizationLink(
        name=link.name,
        base_url=str(link.base_url),
        affiliate_id=link.affiliate_id,
        utm_source=link.utm_source,
        utm_medium=link.utm_medium,
        utm_campaign=link.utm_campaign,
        is_active=link.is_active,
        created_at=datetime.utcnow()
    )
    
    db.add(new_link)
    db.commit()
    db.refresh(new_link)
    
    return new_link

@router.get("/links/{link_id}", response_model=MonetizationLinkResponse)
async def get_monetization_link(
    link_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get monetization link by ID"""
    link = db.query(MonetizationLink).filter(MonetizationLink.id == link_id).first()
    
    if not link:
        raise HTTPException(status_code=404, detail="Monetization link not found")
    
    return link

@router.put("/links/{link_id}", response_model=MonetizationLinkResponse)
async def update_monetization_link(
    link_id: int,
    link_data: MonetizationLinkBase,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update monetization link"""
    link = db.query(MonetizationLink).filter(MonetizationLink.id == link_id).first()
    
    if not link:
        raise HTTPException(status_code=404, detail="Monetization link not found")
    
    # Update fields
    link.name = link_data.name
    link.base_url = str(link_data.base_url)
    link.affiliate_id = link_data.affiliate_id
    link.utm_source = link_data.utm_source
    link.utm_medium = link_data.utm_medium
    link.utm_campaign = link_data.utm_campaign
    link.is_active = link_data.is_active
    link.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(link)
    
    return link

@router.delete("/links/{link_id}")
async def delete_monetization_link(
    link_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Delete monetization link"""
    link = db.query(MonetizationLink).filter(MonetizationLink.id == link_id).first()
    
    if not link:
        raise HTTPException(status_code=404, detail="Monetization link not found")
    
    # Check if link is used in geo targeting
    geo_targeting = db.query(GeoTargeting).filter(GeoTargeting.link_id == link_id).first()
    
    if geo_targeting:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete link used in geo targeting. Remove geo targeting rules first."
        )
    
    # Check if link is used in video monetization
    video_monetization = db.query(VideoMonetization).filter(
        (VideoMonetization.primary_link_id == link_id) | 
        (VideoMonetization.secondary_link_id == link_id)
    ).first()
    
    if video_monetization:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete link used in video monetization. Update video monetization settings first."
        )
    
    db.delete(link)
    db.commit()
    
    return {"message": "Monetization link deleted"}

# Geo targeting
@router.get("/geo-targeting", response_model=List[GeoTargetingResponse])
async def get_geo_targeting_rules(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get all geo targeting rules"""
    rules = db.query(GeoTargeting).all()
    
    # Load the associated link for each rule
    for rule in rules:
        rule.link = db.query(MonetizationLink).filter(MonetizationLink.id == rule.link_id).first()
    
    return rules

@router.post("/geo-targeting", response_model=GeoTargetingResponse)
async def create_geo_targeting_rule(
    rule: GeoTargetingCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Create new geo targeting rule"""
    # Verify link exists
    link = db.query(MonetizationLink).filter(MonetizationLink.id == rule.link_id).first()
    
    if not link:
        raise HTTPException(status_code=400, detail="Monetization link not found")
    
    # Check for duplicate rule
    existing = db.query(GeoTargeting).filter(
        GeoTargeting.country_code == rule.country_code
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Geo targeting rule already exists for country code {rule.country_code}"
        )
    
    new_rule = GeoTargeting(
        country_code=rule.country_code,
        link_id=rule.link_id,
        priority=rule.priority,
        is_active=rule.is_active
    )
    
    db.add(new_rule)
    db.commit()
    db.refresh(new_rule)
    
    # Load the associated link
    new_rule.link = link
    
    return new_rule

@router.put("/geo-targeting/{rule_id}", response_model=GeoTargetingResponse)
async def update_geo_targeting_rule(
    rule_id: int,
    rule_data: GeoTargetingBase,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update geo targeting rule"""
    rule = db.query(GeoTargeting).filter(GeoTargeting.id == rule_id).first()
    
    if not rule:
        raise HTTPException(status_code=404, detail="Geo targeting rule not found")
    
    # Verify link exists
    link = db.query(MonetizationLink).filter(MonetizationLink.id == rule_data.link_id).first()
    
    if not link:
        raise HTTPException(status_code=400, detail="Monetization link not found")
    
    # Check for duplicate rule if country code changed
    if rule.country_code != rule_data.country_code:
        existing = db.query(GeoTargeting).filter(
            GeoTargeting.country_code == rule_data.country_code,
            GeoTargeting.id != rule_id
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"Geo targeting rule already exists for country code {rule_data.country_code}"
            )
    
    # Update fields
    rule.country_code = rule_data.country_code
    rule.link_id = rule_data.link_id
    rule.priority = rule_data.priority
    rule.is_active = rule_data.is_active
    
    db.commit()
    db.refresh(rule)
    
    # Load the associated link
    rule.link = link
    
    return rule

@router.delete("/geo-targeting/{rule_id}")
async def delete_geo_targeting_rule(
    rule_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Delete geo targeting rule"""
    rule = db.query(GeoTargeting).filter(GeoTargeting.id == rule_id).first()
    
    if not rule:
        raise HTTPException(status_code=404, detail="Geo targeting rule not found")
    
    db.delete(rule)
    db.commit()
    
    return {"message": "Geo targeting rule deleted"}

# Video monetization
@router.get("/videos/{video_id}", response_model=VideoMonetizationResponse)
async def get_video_monetization(
    video_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get video monetization settings"""
    # Verify video exists
    video = db.query(Video).filter(Video.id == video_id).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Get monetization settings
    monetization = db.query(VideoMonetization).filter(VideoMonetization.video_id == video_id).first()
    
    if not monetization:
        raise HTTPException(status_code=404, detail="Video monetization settings not found")
    
    # Load links
    if monetization.primary_link_id:
        monetization.primary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == monetization.primary_link_id
        ).first()
    
    if monetization.secondary_link_id:
        monetization.secondary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == monetization.secondary_link_id
        ).first()
    
    return monetization

@router.post("/videos/{video_id}", response_model=VideoMonetizationResponse)
async def create_video_monetization(
    video_id: int,
    monetization_data: VideoMonetizationCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Create video monetization settings"""
    # Verify video exists
    video = db.query(Video).filter(Video.id == video_id).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Check if settings already exist
    existing = db.query(VideoMonetization).filter(VideoMonetization.video_id == video_id).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Video monetization settings already exist. Use PUT to update."
        )
    
    # Verify links exist if provided
    if monetization_data.primary_link_id:
        primary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == monetization_data.primary_link_id
        ).first()
        
        if not primary_link:
            raise HTTPException(status_code=400, detail="Primary monetization link not found")
    
    if monetization_data.secondary_link_id:
        secondary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == monetization_data.secondary_link_id
        ).first()
        
        if not secondary_link:
            raise HTTPException(status_code=400, detail="Secondary monetization link not found")
    
    # Create monetization settings
    new_monetization = VideoMonetization(
        video_id=video_id,
        monetization_type=monetization_data.monetization_type,
        ad_frequency=monetization_data.ad_frequency,
        primary_link_id=monetization_data.primary_link_id,
        secondary_link_id=monetization_data.secondary_link_id,
        is_active=monetization_data.is_active
    )
    
    db.add(new_monetization)
    db.commit()
    db.refresh(new_monetization)
    
    # Load links
    if new_monetization.primary_link_id:
        new_monetization.primary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == new_monetization.primary_link_id
        ).first()
    
    if new_monetization.secondary_link_id:
        new_monetization.secondary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == new_monetization.secondary_link_id
        ).first()
    
    return new_monetization

@router.put("/videos/{video_id}", response_model=VideoMonetizationResponse)
async def update_video_monetization(
    video_id: int,
    monetization_data: VideoMonetizationBase,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update video monetization settings"""
    # Verify video exists
    video = db.query(Video).filter(Video.id == video_id).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Get monetization settings
    monetization = db.query(VideoMonetization).filter(VideoMonetization.video_id == video_id).first()
    
    if not monetization:
        # Create new settings if not exist
        return await create_video_monetization(video_id, monetization_data, admin, db)
    
    # Verify links exist if provided
    if monetization_data.primary_link_id:
        primary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == monetization_data.primary_link_id
        ).first()
        
        if not primary_link:
            raise HTTPException(status_code=400, detail="Primary monetization link not found")
    
    if monetization_data.secondary_link_id:
        secondary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == monetization_data.secondary_link_id
        ).first()
        
        if not secondary_link:
            raise HTTPException(status_code=400, detail="Secondary monetization link not found")
    
    # Update fields
    monetization.monetization_type = monetization_data.monetization_type
    monetization.ad_frequency = monetization_data.ad_frequency
    monetization.primary_link_id = monetization_data.primary_link_id
    monetization.secondary_link_id = monetization_data.secondary_link_id
    monetization.is_active = monetization_data.is_active
    
    db.commit()
    db.refresh(monetization)
    
    # Load links
    if monetization.primary_link_id:
        monetization.primary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == monetization.primary_link_id
        ).first()
    
    if monetization.secondary_link_id:
        monetization.secondary_link = db.query(MonetizationLink).filter(
            MonetizationLink.id == monetization.secondary_link_id
        ).first()
    
    return monetization

@router.delete("/videos/{video_id}")
async def delete_video_monetization(
    video_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Delete video monetization settings"""
    # Verify video exists
    video = db.query(Video).filter(Video.id == video_id).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Get monetization settings
    monetization = db.query(VideoMonetization).filter(VideoMonetization.video_id == video_id).first()
    
    if not monetization:
        raise HTTPException(status_code=404, detail="Video monetization settings not found")
    
    db.delete(monetization)
    db.commit()
    
    return {"message": "Video monetization settings deleted"}