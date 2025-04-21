"""
VibeStream - API Routes
"""
import math
from datetime import datetime
from flask import Blueprint, jsonify, request, current_app
from sqlalchemy import desc, func, or_
from flask_login import login_required, current_user
from models import db, Video, Category, ProcessingQueue, VideoMonetization

# Create blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/videos', methods=['GET'])
def get_videos():
    """Get a list of videos with pagination and filtering"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 24, type=int), 100)  # Cap at 100
    category_id = request.args.get('category_id', type=int)
    
    query = Video.query.filter(Video.is_active == True)
    
    # Apply category filter if provided
    if category_id:
        query = query.filter(Video.category_id == category_id)
    
    # Get total count and paginate
    total = query.count()
    videos = query.order_by(desc(Video.created_at)).paginate(page=page, per_page=per_page)
    
    result = {
        'items': [video_to_dict(video) for video in videos.items],
        'page': page,
        'per_page': per_page,
        'total': total,
        'total_pages': math.ceil(total / per_page)
    }
    
    return jsonify(result)


@api_bp.route('/videos/trending', methods=['GET'])
def get_trending_videos():
    """Get trending videos"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 24, type=int), 100)  # Cap at 100
    
    query = Video.query.filter(Video.is_active == True, Video.is_trending == True)
    
    # Get total count and paginate
    total = query.count()
    videos = query.order_by(desc(Video.views)).paginate(page=page, per_page=per_page)
    
    result = {
        'items': [video_to_dict(video) for video in videos.items],
        'page': page,
        'per_page': per_page,
        'total': total,
        'total_pages': math.ceil(total / per_page)
    }
    
    return jsonify(result)


@api_bp.route('/videos/newest', methods=['GET'])
def get_newest_videos():
    """Get newest videos"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 24, type=int), 100)  # Cap at 100
    
    query = Video.query.filter(Video.is_active == True)
    
    # Get total count and paginate
    total = query.count()
    videos = query.order_by(desc(Video.created_at)).paginate(page=page, per_page=per_page)
    
    result = {
        'items': [video_to_dict(video) for video in videos.items],
        'page': page,
        'per_page': per_page,
        'total': total,
        'total_pages': math.ceil(total / per_page)
    }
    
    return jsonify(result)


@api_bp.route('/videos/featured', methods=['GET'])
def get_featured_videos():
    """Get featured videos"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 8, type=int), 100)  # Cap at 100
    
    query = Video.query.filter(Video.is_active == True, Video.is_featured == True)
    
    # Get total count and paginate
    total = query.count()
    videos = query.order_by(desc(Video.created_at)).paginate(page=page, per_page=per_page)
    
    result = {
        'items': [video_to_dict(video) for video in videos.items],
        'page': page,
        'per_page': per_page,
        'total': total,
        'total_pages': math.ceil(total / per_page)
    }
    
    return jsonify(result)


@api_bp.route('/videos/<int:video_id>', methods=['GET'])
def get_video(video_id):
    """Get a specific video by ID"""
    video = Video.query.filter_by(id=video_id, is_active=True).first_or_404()
    
    # Increment view count (in a real app, this should be done more carefully)
    video.views += 1
    db.session.commit()
    
    return jsonify(video_to_dict(video, include_related=True))


@api_bp.route('/videos/<int:video_id>/related', methods=['GET'])
def get_related_videos(video_id):
    """Get related videos"""
    limit = min(request.args.get('limit', 8, type=int), 20)  # Cap at 20
    category_id = request.args.get('category_id', type=int)
    
    video = Video.query.get_or_404(video_id)
    
    # If category_id is not provided, use the video's category
    if not category_id and video.category_id:
        category_id = video.category_id
    
    query = Video.query.filter(
        Video.is_active == True,
        Video.id != video_id  # Exclude current video
    )
    
    if category_id:
        query = query.filter(Video.category_id == category_id)
    
    # Get related videos
    related_videos = query.order_by(func.random()).limit(limit).all()
    
    return jsonify([video_to_dict(v) for v in related_videos])


@api_bp.route('/videos/<int:video_id>/like', methods=['POST'])
def like_video(video_id):
    """Increment like count for a video"""
    video = Video.query.get_or_404(video_id)
    
    # Increment like count (in a real app, this should track users)
    video.likes += 1
    db.session.commit()
    
    return jsonify({'success': True, 'likes': video.likes})


@api_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get list of categories"""
    categories = Category.query.filter_by(is_active=True).all()
    return jsonify([category_to_dict(c) for c in categories])


@api_bp.route('/categories/<string:slug>', methods=['GET'])
def get_category(slug):
    """Get a specific category by slug"""
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    return jsonify(category_to_dict(category))


@api_bp.route('/categories/<string:slug>/videos', methods=['GET'])
def get_category_videos(slug):
    """Get videos in a specific category"""
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 24, type=int), 100)  # Cap at 100
    
    query = Video.query.filter_by(category_id=category.id, is_active=True)
    
    # Get total count and paginate
    total = query.count()
    videos = query.order_by(desc(Video.created_at)).paginate(page=page, per_page=per_page)
    
    result = {
        'items': [video_to_dict(video) for video in videos.items],
        'page': page,
        'per_page': per_page,
        'total': total,
        'total_pages': math.ceil(total / per_page)
    }
    
    return jsonify(result)


@api_bp.route('/search', methods=['GET'])
def search():
    """Search for videos"""
    query_term = request.args.get('q', '')
    if not query_term:
        return jsonify({'error': 'No search query provided'}), 400
    
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 24, type=int), 100)  # Cap at 100
    
    # Search in title and tags
    search_query = Video.query.filter(
        Video.is_active == True,
        or_(
            Video.title.ilike(f'%{query_term}%'),
            Video.tags.ilike(f'%{query_term}%')
        )
    )
    
    # Get total count and paginate
    total = search_query.count()
    videos = search_query.order_by(desc(Video.created_at)).paginate(page=page, per_page=per_page)
    
    result = {
        'items': [video_to_dict(video) for video in videos.items],
        'page': page,
        'per_page': per_page,
        'total': total,
        'total_pages': math.ceil(total / per_page)
    }
    
    return jsonify(result)


# Admin API endpoints
@api_bp.route('/admin/fetch-videos', methods=['POST'])
@login_required
def admin_fetch_videos():
    """Manually trigger video fetching"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    # This would normally call a background task
    # For now, just return success
    return jsonify({'success': True, 'message': 'Video fetching initiated'})


@api_bp.route('/admin/process-queue', methods=['POST'])
@login_required
def admin_process_queue():
    """Manually trigger queue processing"""
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    # This would normally call a background task
    # For now, just return success
    return jsonify({'success': True, 'message': 'Queue processing initiated'})


# Helper functions
def video_to_dict(video, include_related=False):
    """Convert Video model to dictionary"""
    result = {
        'id': video.id,
        'source_id': video.source_id,
        'source_platform': video.source_platform,
        'title': video.title,
        'duration': video.duration,
        'thumbnail_url': video.thumbnail_url,
        'streamtape_url': video.streamtape_url,
        'streamtape_id': video.streamtape_id,
        'category_id': video.category_id,
        'tags': video.get_tags() if hasattr(video, 'get_tags') and callable(video.get_tags) else [],
        'views': video.views,
        'likes': video.likes,
        'created_at': video.created_at.isoformat(),
        'is_active': video.is_active,
        'is_featured': video.is_featured,
        'is_trending': video.is_trending,
        'seo_title': video.seo_title,
        'seo_description': video.seo_description,
        'get_slug': video.get_slug() if hasattr(video, 'get_slug') and callable(video.get_slug) else '',
    }
    
    # Include related objects if requested
    if include_related:
        if video.category:
            result['category'] = category_to_dict(video.category)
        
        # Include monetization
        monetizations = []
        for m in video.monetizations:
            monetization = {
                'id': m.id,
                'video_id': m.video_id,
                'monetization_type': m.monetization_type,
                'ad_frequency': m.ad_frequency,
                'is_active': m.is_active,
                'created_at': m.created_at.isoformat(),
                'updated_at': m.updated_at.isoformat(),
            }
            
            if m.primary_link:
                monetization['primary_link'] = {
                    'id': m.primary_link.id,
                    'name': m.primary_link.name,
                    'base_url': m.primary_link.base_url,
                    'affiliate_id': m.primary_link.affiliate_id,
                    'is_active': m.primary_link.is_active,
                    'get_redirect_url': m.primary_link.get_redirect_url(source_video_id=video.id)
                }
            
            if m.secondary_link:
                monetization['secondary_link'] = {
                    'id': m.secondary_link.id,
                    'name': m.secondary_link.name,
                    'base_url': m.secondary_link.base_url,
                    'affiliate_id': m.secondary_link.affiliate_id,
                    'is_active': m.secondary_link.is_active,
                    'get_redirect_url': m.secondary_link.get_redirect_url(source_video_id=video.id)
                }
            
            monetizations.append(monetization)
        
        result['monetizations'] = monetizations
    
    return result


def category_to_dict(category):
    """Convert Category model to dictionary"""
    return {
        'id': category.id,
        'name': category.name,
        'slug': category.slug,
        'description': category.description,
        'is_active': category.is_active,
        'created_at': category.created_at.isoformat()
    }