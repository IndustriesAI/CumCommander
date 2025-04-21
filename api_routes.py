"""
VibeStream - API Routes
FastAPI version
"""
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from sqlalchemy import desc, or_
from datetime import datetime

from database import get_db
from models import Video, Category, User
from auth_routes import get_current_active_user

# Create router
router = APIRouter()

# Pydantic models
class VideoBase(BaseModel):
    id: int
    title: str
    duration: int
    thumbnail_url: str
    category_id: int
    views: int
    likes: int
    created_at: datetime
    is_featured: bool
    is_trending: bool

    class Config:
        orm_mode = True

class VideoDetail(VideoBase):
    source_id: str
    source_platform: str
    source_url: Optional[str] = None
    streamtape_url: Optional[str] = None
    streamtape_id: Optional[str] = None
    embed_code: Optional[str] = None
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    tags: List[str] = []

class CategoryBase(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str] = None
    is_active: bool

    class Config:
        orm_mode = True

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    per_page: int
    total_pages: int

# API routes
@router.get("/videos", response_model=PaginatedResponse)
async def get_videos(
    page: int = Query(1, ge=1),
    per_page: int = Query(12, ge=1, le=100),
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    sort_by: str = "newest",
    db: Session = Depends(get_db)
):
    """Get videos with pagination, filtering and sorting"""
    # Base query
    query = db.query(Video).filter(Video.is_active == True)
    
    # Apply filters
    if category_id:
        query = query.filter(Video.category_id == category_id)
    
    if search:
        query = query.filter(
            or_(
                Video.title.ilike(f"%{search}%"),
                Video.seo_title.ilike(f"%{search}%"),
                Video.seo_description.ilike(f"%{search}%")
            )
        )
    
    # Apply sorting
    if sort_by == "newest":
        query = query.order_by(desc(Video.created_at))
    elif sort_by == "popular":
        query = query.order_by(desc(Video.views))
    elif sort_by == "trending":
        query = query.filter(Video.is_trending == True).order_by(desc(Video.views))
    
    # Get total
    total = query.count()
    
    # Paginate
    videos = query.offset((page - 1) * per_page).limit(per_page).all()
    
    # Calculate total pages
    total_pages = (total + per_page - 1) // per_page if total > 0 else 1
    
    # Create response
    return {
        "items": videos,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages
    }

@router.get("/videos/{video_id}", response_model=VideoDetail)
async def get_video(video_id: int, db: Session = Depends(get_db)):
    """Get video details by ID"""
    video = db.query(Video).filter(Video.id == video_id, Video.is_active == True).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Increment view count
    video.views += 1
    db.commit()
    
    return video

@router.get("/videos/related/{video_id}", response_model=List[VideoBase])
async def get_related_videos(
    video_id: int,
    limit: int = Query(6, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """Get related videos by ID"""
    # Get video
    video = db.query(Video).filter(Video.id == video_id, Video.is_active == True).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Get related videos from same category
    related = db.query(Video).filter(
        Video.category_id == video.category_id,
        Video.id != video_id,
        Video.is_active == True
    ).order_by(desc(Video.views)).limit(limit).all()
    
    # If not enough related videos, get popular videos
    if len(related) < limit:
        additional = limit - len(related)
        excluded_ids = [v.id for v in related] + [video_id]
        
        more_videos = db.query(Video).filter(
            Video.id.notin_(excluded_ids),
            Video.is_active == True
        ).order_by(desc(Video.views)).limit(additional).all()
        
        related.extend(more_videos)
    
    return related

@router.post("/videos/{video_id}/like")
async def like_video(
    video_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Like a video"""
    video = db.query(Video).filter(Video.id == video_id, Video.is_active == True).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Increment like count
    video.likes += 1
    db.commit()
    
    return {"success": True, "likes": video.likes}

@router.get("/categories", response_model=List[CategoryBase])
async def get_categories(db: Session = Depends(get_db)):
    """Get all active categories"""
    categories = db.query(Category).filter(Category.is_active == True).all()
    return categories

@router.get("/categories/{category_id}", response_model=CategoryBase)
async def get_category(category_id: int, db: Session = Depends(get_db)):
    """Get category by ID"""
    category = db.query(Category).filter(
        Category.id == category_id,
        Category.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    return category

@router.get("/categories/slug/{slug}", response_model=CategoryBase)
async def get_category_by_slug(slug: str, db: Session = Depends(get_db)):
    """Get category by slug"""
    category = db.query(Category).filter(
        Category.slug == slug,
        Category.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    return category

@router.get("/trending", response_model=List[VideoBase])
async def get_trending(
    limit: int = Query(8, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get trending videos"""
    videos = db.query(Video).filter(
        Video.is_active == True,
        Video.is_trending == True
    ).order_by(desc(Video.views)).limit(limit).all()
    
    return videos

@router.get("/newest", response_model=List[VideoBase])
async def get_newest(
    limit: int = Query(8, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get newest videos"""
    videos = db.query(Video).filter(
        Video.is_active == True
    ).order_by(desc(Video.created_at)).limit(limit).all()
    
    return videos

@router.get("/featured", response_model=List[VideoBase])
async def get_featured(
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """Get featured videos"""
    videos = db.query(Video).filter(
        Video.is_active == True,
        Video.is_featured == True
    ).order_by(desc(Video.created_at)).limit(limit).all()
    
    return videos