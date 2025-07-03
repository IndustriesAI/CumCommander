
"""
API v1 Blueprint
Main API routes for version 1
"""
from flask import Blueprint, jsonify

# Create the blueprint
bp = Blueprint('api_v1', __name__)

@bp.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0',
        'service': 'VibeStream API v1'
    })

@bp.route('/status')
def status():
    """Status endpoint with basic info"""
    try:
        from backend.models import get_model_stats
        stats = get_model_stats()
        return jsonify({
            'status': 'operational',
            'database': 'connected',
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

# Import and register endpoint modules
try:
    from . import hclips
    from .endpoints import admin, videos, categories, monetization
    
    # Register endpoint blueprints
    bp.register_blueprint(admin.bp, url_prefix='/admin')
    bp.register_blueprint(videos.bp, url_prefix='/videos')
    bp.register_blueprint(categories.bp, url_prefix='/categories')
    bp.register_blueprint(monetization.bp, url_prefix='/monetization')
    
except ImportError as e:
    print(f"⚠️ Some API endpoints not loaded: {e}")

__all__ = ['bp']
