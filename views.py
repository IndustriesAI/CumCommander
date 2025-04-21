"""
VibeStream - API Routes
"""
from flask import Blueprint, jsonify, request, current_app
from flask_login import current_user, login_required
from sqlalchemy import func, or_
from app import db
from models import Category, Video, Setting, MonetizationLink, GeoTargeting, VideoMonetization
import logging
from datetime import datetime

# Create blueprint
api_bp = Blueprint('api', __name__)

# Helper function to convert video object to dictionary
def video_to_dict(video, include_related=False):
    """Convert Video model to dictionary"""
    result = {
        "id": video.id,
        "title": video.title,
        "duration": video.duration,
        "thumbnail_url": video.thumbnail_url,
        "category_id": video.category_id,
        "views": video.views,
        "likes": video.likes,
        "created_at": video.created_at.isoformat(),
        "is_featured": video.is_featured,
        "is_trending": video.is_trending
    }
    
    if include_related:
        result.update({
            "source_id": video.source_id,
            "source_platform": video.source_platform,
            "source_url": video.source_url,
            "streamtape_url": video.streamtape_url,
            "streamtape_id": video.streamtape_id,
            "embed_code": video.embed_code,
            "seo_title": video.seo_title,
            "seo_description": video.seo_description,
            "tags": video.tags
        })
    
    return result

# Helper function to convert category object to dictionary
def category_to_dict(category):
    """Convert Category model to dictionary"""
    return {
        "id": category.id,
        "name": category.name,
        "slug": category.slug,
        "description": category.description,
        "is_active": category.is_active
    }

# API Routes

@api_bp.route('/videos')
def get_videos():
    """Get a list of videos with pagination and filtering"""
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    category_id = request.args.get('category_id', type=int)
    search = request.args.get('search', type=str)
    sort_by = request.args.get('sort_by', 'newest')
    
    # Build query
    query = Video.query.filter(Video.is_active == True)
    
    # Apply category filter
    if category_id:
        query = query.filter(Video.category_id == category_id)
    
    # Apply search filter
    if search:
        search_term = f"%{search}%"
        query = query.filter(or_(
            Video.title.ilike(search_term),
            Video.seo_title.ilike(search_term),
            Video.seo_description.ilike(search_term)
        ))
    
    # Apply sorting
    if sort_by == 'newest':
        query = query.order_by(Video.created_at.desc())
    elif sort_by == 'oldest':
        query = query.order_by(Video.created_at.asc())
    elif sort_by == 'most_viewed':
        query = query.order_by(Video.views.desc())
    elif sort_by == 'most_liked':
        query = query.order_by(Video.likes.desc())
    else:
        query = query.order_by(Video.created_at.desc())  # Default
    
    # Execute query with pagination
    paginated_videos = query.paginate(page=page, per_page=per_page)
    
    # Return response
    return jsonify({
        "status": "ok",
        "data": {
            "items": [video_to_dict(video) for video in paginated_videos.items],
            "total": paginated_videos.total,
            "page": page,
            "per_page": per_page,
            "total_pages": paginated_videos.pages
        }
    })

@api_bp.route('/videos/trending')
def get_trending_videos():
    """Get trending videos"""
    limit = request.args.get('limit', 8, type=int)
    
    trending_videos = Video.query.filter(
        Video.is_active == True, 
        Video.is_trending == True
    ).order_by(
        Video.views.desc()
    ).limit(limit).all()
    
    return jsonify({
        "status": "ok",
        "data": [video_to_dict(video) for video in trending_videos]
    })

@api_bp.route('/videos/newest')
def get_newest_videos():
    """Get newest videos"""
    limit = request.args.get('limit', 8, type=int)
    
    newest_videos = Video.query.filter(
        Video.is_active == True
    ).order_by(
        Video.created_at.desc()
    ).limit(limit).all()
    
    return jsonify({
        "status": "ok",
        "data": [video_to_dict(video) for video in newest_videos]
    })

@api_bp.route('/videos/featured')
def get_featured_videos():
    """Get featured videos"""
    limit = request.args.get('limit', 5, type=int)
    
    featured_videos = Video.query.filter(
        Video.is_active == True, 
        Video.is_featured == True
    ).order_by(
        Video.created_at.desc()
    ).limit(limit).all()
    
    return jsonify({
        "status": "ok",
        "data": [video_to_dict(video) for video in featured_videos]
    })

@api_bp.route('/videos/<int:video_id>')
def get_video(video_id):
    """Get a specific video by ID"""
    video = Video.query.get_or_404(video_id)
    
    # Increment view count
    video.views += 1
    db.session.commit()
    
    return jsonify({
        "status": "ok",
        "data": video_to_dict(video, include_related=True)
    })

@api_bp.route('/videos/<int:video_id>/related')
def get_related_videos(video_id):
    """Get related videos"""
    limit = request.args.get('limit', 6, type=int)
    
    # Get the video
    video = Video.query.get_or_404(video_id)
    
    # Get videos with the same category
    related_videos = Video.query.filter(
        Video.is_active == True,
        Video.category_id == video.category_id,
        Video.id != video.id
    ).order_by(
        Video.created_at.desc()
    ).limit(limit).all()
    
    # If we don't have enough videos, get some more
    if len(related_videos) < limit:
        additional_videos = Video.query.filter(
            Video.is_active == True,
            Video.id != video.id,
            Video.id.notin_([v.id for v in related_videos])
        ).order_by(
            Video.created_at.desc()
        ).limit(limit - len(related_videos)).all()
        
        related_videos.extend(additional_videos)
    
    return jsonify({
        "status": "ok",
        "data": [video_to_dict(video) for video in related_videos]
    })

@api_bp.route('/videos/<int:video_id>/like', methods=['POST'])
def like_video(video_id):
    """Increment like count for a video"""
    video = Video.query.get_or_404(video_id)
    
    # Increment like count
    video.likes += 1
    db.session.commit()
    
    return jsonify({
        "status": "ok",
        "likes": video.likes
    })

@api_bp.route('/categories')
def get_categories():
    """Get list of categories"""
    categories = Category.query.filter(Category.is_active == True).all()
    
    return jsonify({
        "status": "ok",
        "data": [category_to_dict(cat) for cat in categories]
    })

@api_bp.route('/categories/<int:category_id>')
def get_category(category_id):
    """Get a specific category by ID"""
    category = Category.query.get_or_404(category_id)
    
    return jsonify({
        "status": "ok",
        "data": category_to_dict(category)
    })

@api_bp.route('/categories/<string:slug>')
def get_category_by_slug(slug):
    """Get a specific category by slug"""
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    return jsonify({
        "status": "ok",
        "data": category_to_dict(category)
    })

@api_bp.route('/categories/<string:slug>/videos')
def get_category_videos(slug):
    """Get videos in a specific category"""
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    sort_by = request.args.get('sort_by', 'newest')
    
    # Get category
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    # Build query
    query = Video.query.filter(
        Video.is_active == True,
        Video.category_id == category.id
    )
    
    # Apply sorting
    if sort_by == 'newest':
        query = query.order_by(Video.created_at.desc())
    elif sort_by == 'oldest':
        query = query.order_by(Video.created_at.asc())
    elif sort_by == 'most_viewed':
        query = query.order_by(Video.views.desc())
    elif sort_by == 'most_liked':
        query = query.order_by(Video.likes.desc())
    else:
        query = query.order_by(Video.created_at.desc())  # Default
    
    # Execute query with pagination
    paginated_videos = query.paginate(page=page, per_page=per_page)
    
    # Return response
    return jsonify({
        "status": "ok",
        "category": category_to_dict(category),
        "data": {
            "items": [video_to_dict(video) for video in paginated_videos.items],
            "total": paginated_videos.total,
            "page": page,
            "per_page": per_page,
            "total_pages": paginated_videos.pages
        }
    })

@api_bp.route('/search')
def search():
    """Search for videos"""
    query = request.args.get('q', '', type=str)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    
    if not query:
        return jsonify({
            "status": "error",
            "message": "No search query provided"
        }), 400
    
    search_term = f"%{query}%"
    search_results = Video.query.filter(
        Video.is_active == True,
        or_(
            Video.title.ilike(search_term),
            Video.seo_title.ilike(search_term),
            Video.seo_description.ilike(search_term)
        )
    ).order_by(
        Video.created_at.desc()
    ).paginate(page=page, per_page=per_page)
    
    return jsonify({
        "status": "ok",
        "query": query,
        "data": {
            "items": [video_to_dict(video) for video in search_results.items],
            "total": search_results.total,
            "page": page,
            "per_page": per_page,
            "total_pages": search_results.pages
        }
    })

@api_bp.route('/settings')
def get_settings():
    """Get public settings"""
    settings = {}
    for setting in Setting.query.all():
        settings[setting.key] = setting.value
    
    return jsonify({
        "status": "ok",
        "data": settings
    })