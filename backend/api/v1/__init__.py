
"""
API Version 1 Module
Version 1 API endpoints
"""
from flask import Blueprint

# Create v1 API blueprint
api_bp = Blueprint('api_v1', __name__)

# Import all route modules to register them
from . import auth, admin, monetization, views, hclips

__all__ = ['api_bp']
