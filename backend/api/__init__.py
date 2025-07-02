
"""
Backend API Module
RESTful API endpoints for the VibeStream platform
"""
from flask import Blueprint

# Create main API blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')

# Import and register sub-blueprints
from .v1 import api_bp as v1_bp
api_bp.register_blueprint(v1_bp, url_prefix='/v1')

__all__ = ['api_bp']
