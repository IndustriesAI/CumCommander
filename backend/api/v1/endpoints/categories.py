"""
Categories API endpoints
"""
import logging
from flask import Blueprint, jsonify, request
from flask_login import current_user

from backend.models.category import Category
from backend.models.video import Video

logger = logging.getLogger(__name__)

categories_bp = Blueprint('categories', __name__, url_prefix='/api/v1/categories')

@categories_bp.route('', methods=['GET'])
def get_categories():
    """Get list of categories"""
    # Find all active categories
    categories = Category.query.filter_by(is_active=True).all()
    
    # Format the response
    categories_data = []
    for category in categories:
        # Count videos in this category
        video_count = Video.query.filter_by(category_id=category.id, is_active=True).count()
        
        categories_data.append({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
            'video_count': video_count
        })
    
    return jsonify({
        'success': True,
        'categories': categories_data
    })

@categories_bp.route('/<path:slug>', methods=['GET'])
def get_category(slug):
    """Get a specific category by slug"""
    # Find the category
    category = Category.query.filter_by(slug=slug, is_active=True).first()
    if not category:
        return jsonify({
            'success': False,
            'error': 'Category not found'
        }), 404
    
    # Count videos in this category
    video_count = Video.query.filter_by(category_id=category.id, is_active=True).count()
    
    # Format the response
    category_data = {
        'id': category.id,
        'name': category.name,
        'slug': category.slug,
        'description': category.description,
        'video_count': video_count
    }
    
    return jsonify({
        'success': True,
        'category': category_data
    })

@categories_bp.route('/<path:slug>/videos', methods=['GET'])
def get_category_videos(slug):
    """Get videos for a specific category"""
    # Find the category
    category = Category.query.filter_by(slug=slug, is_active=True).first()
    if not category:
        return jsonify({
            'success': False,
            'error': 'Category not found'
        }), 404
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Limit per_page to avoid overloading the server
    per_page = min(per_page, 50)
    
    # Get videos in this category
    videos = Video.query.filter_by(
        category_id=category.id,
        is_active=True
    ).order_by(Video.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Format results
    videos_data = []
    for video in videos.items:
        videos_data.append({
            'id': video.id,
            'title': video.title,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'views': video.views,
            'likes': video.likes,
            'created_at': video.created_at.isoformat() if video.created_at else None,
            'category': {
                'id': category.id,
                'name': category.name,
                'slug': category.slug
            }
        })
    
    return jsonify({
        'success': True,
        'category': {
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
        },
        'videos': videos_data,
        'pagination': {
            'page': videos.page,
            'per_page': videos.per_page,
            'total': videos.total,
            'pages': videos.pages,
            'has_next': videos.has_next,
            'has_prev': videos.has_prev,
            'next_num': videos.next_num if videos.has_next else None,
            'prev_num': videos.prev_num if videos.has_prev else None
        }
    })
"""
Category API endpoints
"""
from flask import Blueprint, jsonify, request
from backend.models import Category, Video

bp = Blueprint('categories', __name__)

@bp.route('/')
def get_categories():
    """Get all categories"""
    try:
        categories = Category.query.filter_by(is_active=True).all()
        return jsonify([{
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
            'video_count': Video.query.filter_by(category_id=category.id, status='active').count()
        } for category in categories])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<slug>')
def get_category(slug):
    """Get category by slug"""
    try:
        category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
        return jsonify({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
            'video_count': Video.query.filter_by(category_id=category.id, status='active').count()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<slug>/videos')
def get_category_videos(slug):
    """Get videos in category"""
    try:
        category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        videos = Video.query.filter_by(
            category_id=category.id, 
            status='active'
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'category': {
                'id': category.id,
                'name': category.name,
                'slug': category.slug
            },
            'videos': [{
                'id': video.id,
                'title': video.title,
                'thumbnail_url': video.thumbnail_url,
                'duration': video.duration,
                'view_count': video.view_count
            } for video in videos.items],
            'total': videos.total,
            'pages': videos.pages,
            'current_page': page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
