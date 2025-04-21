"""
Categories API endpoints
"""
from flask import jsonify, request, Blueprint
from flask_login import login_required, current_user

from backend.app import db
from backend.models.category import Category
from backend.core.utils import slugify
from backend.core.security import verify_admin_access

# Create categories blueprint
categories_api = Blueprint('categories_api', __name__)


@categories_api.route('/api/categories', methods=['GET'])
def get_categories():
    """Get list of categories"""
    categories = Category.query.filter_by(is_active=True).all()
    result = []
    
    for category in categories:
        result.append({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description
        })
    
    return jsonify(result)


# Admin API endpoints for category management

@categories_api.route('/api/admin/categories', methods=['GET'])
@login_required
def admin_get_categories():
    """Get all categories for admin"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    categories = Category.query.all()
    result = []
    
    for category in categories:
        # Count videos in this category
        video_count = db.session.query(db.func.count()).filter_by(
            category_id=category.id
        ).scalar()
        
        result.append({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
            'is_active': category.is_active,
            'created_at': category.created_at.isoformat() if category.created_at else None,
            'video_count': video_count
        })
    
    return jsonify(result)


@categories_api.route('/api/admin/categories', methods=['POST'])
@login_required
def admin_create_category():
    """Create a new category"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Name is required'}), 400
        
    # Generate slug if not provided
    slug = data.get('slug')
    if not slug:
        slug = slugify(name)
    
    # Check for existing category with same name or slug
    existing = Category.query.filter(
        (Category.name == name) | (Category.slug == slug)
    ).first()
    if existing:
        return jsonify({'error': 'Category with this name or slug already exists'}), 400
    
    category = Category(
        name=name,
        slug=slug,
        description=data.get('description'),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(category)
    db.session.commit()
    
    return jsonify({
        'id': category.id,
        'name': category.name,
        'slug': category.slug,
        'description': category.description,
        'is_active': category.is_active,
        'created_at': category.created_at.isoformat() if category.created_at else None
    }), 201


@categories_api.route('/api/admin/categories/<int:category_id>', methods=['PUT'])
@login_required
def admin_update_category(category_id):
    """Update a category"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    category = Category.query.get_or_404(category_id)
    data = request.json
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    if 'name' in data:
        # Check for existing category with same name
        if data['name'] != category.name:
            existing = Category.query.filter_by(name=data['name']).first()
            if existing and existing.id != category.id:
                return jsonify({'error': 'Category with this name already exists'}), 400
        category.name = data['name']
    
    if 'slug' in data:
        # Check for existing category with same slug
        if data['slug'] != category.slug:
            existing = Category.query.filter_by(slug=data['slug']).first()
            if existing and existing.id != category.id:
                return jsonify({'error': 'Category with this slug already exists'}), 400
        category.slug = data['slug']
    
    if 'description' in data:
        category.description = data['description']
    
    if 'is_active' in data:
        category.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'id': category.id,
        'name': category.name,
        'slug': category.slug,
        'description': category.description,
        'is_active': category.is_active,
        'created_at': category.created_at.isoformat() if category.created_at else None
    })


@categories_api.route('/api/admin/categories/<int:category_id>', methods=['DELETE'])
@login_required
def admin_delete_category(category_id):
    """Delete a category"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    category = Category.query.get_or_404(category_id)
    
    # Check if category has videos
    from backend.models.video import Video
    video_count = Video.query.filter_by(category_id=category_id).count()
    if video_count > 0:
        return jsonify({
            'error': f'Cannot delete category with {video_count} videos attached. Reassign videos first.'
        }), 400
    
    db.session.delete(category)
    db.session.commit()
    
    return jsonify({'message': 'Category deleted successfully'})