"""
VibeStream - Admin Panel Routes
FastAPI version
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Form, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from database import get_db
from models import Video, Category, ProcessingQueue, Setting, User, MonetizationLink
from auth_routes import get_current_user

# Create router
router = APIRouter()

# Pydantic models
class VideoUpdate(BaseModel):
    title: Optional[str] = None
    category_id: Optional[int] = None
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None
    is_trending: Optional[bool] = None
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None

class CategoryCreate(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    is_active: bool = True

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class SettingUpdate(BaseModel):
    site_name: Optional[str] = None
    site_description: Optional[str] = None
    videos_per_page: Optional[int] = None
    trending_threshold: Optional[int] = None
    fetch_interval_hours: Optional[int] = None

# Admin middleware
async def require_admin(current_user: User = Depends(get_current_user)):
    """Check if current user is admin"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user

# Admin dashboard
@router.get("/dashboard")
async def dashboard(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Admin dashboard"""
    # Get stats
    total_videos = db.query(Video).count()
    active_videos = db.query(Video).filter(Video.is_active == True).count()
    pending_videos = db.query(ProcessingQueue).filter(ProcessingQueue.processed_at == None).count()
    total_users = db.query(User).count()
    
    # Get recent videos
    recent_videos = db.query(Video).order_by(Video.created_at.desc()).limit(5).all()
    
    # Get categories
    categories = db.query(Category).all()
    
    return {
        "stats": {
            "total_videos": total_videos,
            "active_videos": active_videos,
            "pending_videos": pending_videos,
            "total_users": total_users,
            "total_categories": len(categories)
        },
        "recent_videos": recent_videos
    }

# Videos management
@router.get("/videos")
async def videos(
    page: int = 1,
    per_page: int = 20,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin videos management"""
    # Get videos with pagination
    query = db.query(Video)
    total = query.count()
    
    videos = query.order_by(Video.created_at.desc()) \
                .offset((page - 1) * per_page) \
                .limit(per_page) \
                .all()
    
    # Calculate total pages
    total_pages = (total + per_page - 1) // per_page
    
    return {
        "items": videos,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages
    }

@router.put("/videos/{video_id}")
async def update_video(
    video_id: int,
    video_data: VideoUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update video"""
    video = db.query(Video).filter(Video.id == video_id).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Update fields
    if video_data.title is not None:
        video.title = video_data.title
    
    if video_data.category_id is not None:
        # Verify category exists
        category = db.query(Category).filter(Category.id == video_data.category_id).first()
        if not category:
            raise HTTPException(status_code=400, detail="Category not found")
        video.category_id = video_data.category_id
    
    if video_data.is_active is not None:
        video.is_active = video_data.is_active
    
    if video_data.is_featured is not None:
        video.is_featured = video_data.is_featured
    
    if video_data.is_trending is not None:
        video.is_trending = video_data.is_trending
    
    if video_data.seo_title is not None:
        video.seo_title = video_data.seo_title
    
    if video_data.seo_description is not None:
        video.seo_description = video_data.seo_description
    
    db.commit()
    db.refresh(video)
    
    return video

@router.delete("/videos/{video_id}")
async def delete_video(
    video_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Delete video"""
    video = db.query(Video).filter(Video.id == video_id).first()
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    db.delete(video)
    db.commit()
    
    return {"message": "Video deleted"}

# Categories management
@router.get("/categories")
async def categories(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Admin categories management"""
    categories = db.query(Category).all()
    
    # Add video count to each category
    for category in categories:
        category.video_count = db.query(Video).filter(
            Video.category_id == category.id
        ).count()
    
    return categories

@router.post("/categories")
async def create_category(
    category: CategoryCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Create new category"""
    # Check if slug already exists
    existing = db.query(Category).filter(Category.slug == category.slug).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Slug already exists")
    
    new_category = Category(
        name=category.name,
        slug=category.slug,
        description=category.description,
        is_active=category.is_active,
        created_at=datetime.utcnow()
    )
    
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    
    return new_category

@router.put("/categories/{category_id}")
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update category"""
    category = db.query(Category).filter(Category.id == category_id).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    # Update fields
    if category_data.name is not None:
        category.name = category_data.name
    
    if category_data.slug is not None:
        # Check if slug already exists
        existing = db.query(Category).filter(
            Category.slug == category_data.slug,
            Category.id != category_id
        ).first()
        
        if existing:
            raise HTTPException(status_code=400, detail="Slug already exists")
        
        category.slug = category_data.slug
    
    if category_data.description is not None:
        category.description = category_data.description
    
    if category_data.is_active is not None:
        category.is_active = category_data.is_active
    
    db.commit()
    db.refresh(category)
    
    return category

@router.delete("/categories/{category_id}")
async def delete_category(
    category_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Delete category"""
    category = db.query(Category).filter(Category.id == category_id).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    # Check if category has videos
    video_count = db.query(Video).filter(Video.category_id == category_id).count()
    
    if video_count > 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete category with videos. Reassign videos first."
        )
    
    db.delete(category)
    db.commit()
    
    return {"message": "Category deleted"}

# Processing queue management
@router.get("/queue")
async def queue(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Admin processing queue management"""
    # Get pending items
    pending = db.query(ProcessingQueue).filter(
        ProcessingQueue.processed_at == None
    ).order_by(ProcessingQueue.created_at.asc()).all()
    
    # Get processed items
    processed = db.query(ProcessingQueue).filter(
        ProcessingQueue.processed_at != None
    ).order_by(ProcessingQueue.processed_at.desc()).limit(20).all()
    
    return {
        "pending": pending,
        "processed": processed
    }

@router.post("/queue/process")
async def process_queue(
    background_tasks: BackgroundTasks,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Manually trigger queue processing"""
    from utils import process_queue as process_queue_task
    
    # Run queue processing in background
    background_tasks.add_task(process_queue_task, db)
    
    return {"message": "Queue processing started"}

@router.delete("/queue/{queue_id}")
async def delete_queue_item(
    queue_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Delete queue item"""
    queue_item = db.query(ProcessingQueue).filter(
        ProcessingQueue.id == queue_id
    ).first()
    
    if not queue_item:
        raise HTTPException(status_code=404, detail="Queue item not found")
    
    db.delete(queue_item)
    db.commit()
    
    return {"message": "Queue item deleted"}

# Settings management
@router.get("/settings")
async def settings(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Admin settings"""
    # Get all settings
    settings = {}
    
    for setting in db.query(Setting).all():
        settings[setting.key] = setting.value
    
    return settings

@router.put("/settings")
async def update_settings(
    settings_data: SettingUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update settings"""
    updated_settings = {}
    
    # Update site_name
    if settings_data.site_name is not None:
        site_name = db.query(Setting).filter(Setting.key == "site_name").first()
        
        if site_name:
            site_name.value = settings_data.site_name
        else:
            site_name = Setting(key="site_name", value=settings_data.site_name)
            db.add(site_name)
        
        updated_settings["site_name"] = settings_data.site_name
    
    # Update site_description
    if settings_data.site_description is not None:
        site_description = db.query(Setting).filter(Setting.key == "site_description").first()
        
        if site_description:
            site_description.value = settings_data.site_description
        else:
            site_description = Setting(key="site_description", value=settings_data.site_description)
            db.add(site_description)
        
        updated_settings["site_description"] = settings_data.site_description
    
    # Update videos_per_page
    if settings_data.videos_per_page is not None:
        videos_per_page = db.query(Setting).filter(Setting.key == "videos_per_page").first()
        
        if videos_per_page:
            videos_per_page.value = str(settings_data.videos_per_page)
        else:
            videos_per_page = Setting(key="videos_per_page", value=str(settings_data.videos_per_page))
            db.add(videos_per_page)
        
        updated_settings["videos_per_page"] = settings_data.videos_per_page
    
    # Update trending_threshold
    if settings_data.trending_threshold is not None:
        trending_threshold = db.query(Setting).filter(Setting.key == "trending_threshold").first()
        
        if trending_threshold:
            trending_threshold.value = str(settings_data.trending_threshold)
        else:
            trending_threshold = Setting(key="trending_threshold", value=str(settings_data.trending_threshold))
            db.add(trending_threshold)
        
        updated_settings["trending_threshold"] = settings_data.trending_threshold
    
    # Update fetch_interval_hours
    if settings_data.fetch_interval_hours is not None:
        fetch_interval_hours = db.query(Setting).filter(Setting.key == "fetch_interval_hours").first()
        
        if fetch_interval_hours:
            fetch_interval_hours.value = str(settings_data.fetch_interval_hours)
        else:
            fetch_interval_hours = Setting(key="fetch_interval_hours", value=str(settings_data.fetch_interval_hours))
            db.add(fetch_interval_hours)
        
        updated_settings["fetch_interval_hours"] = settings_data.fetch_interval_hours
    
    db.commit()
    
    return updated_settings

# Fetch videos
@router.post("/fetch")
async def fetch_videos(
    background_tasks: BackgroundTasks,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Manually trigger video fetching"""
    from utils import fetch_videos as fetch_videos_task
    
    # Run video fetching in background
    background_tasks.add_task(fetch_videos_task, db)
    
    return {"message": "Video fetching started"}