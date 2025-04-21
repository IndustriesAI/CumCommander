"""
API v1 package initialization
"""
from flask import Blueprint

# Create API blueprint
api_bp = Blueprint('api', __name__)

# Import API routes
from backend.api.v1.endpoints import videos, categories, admin, monetization

# Import route modules to register them with the blueprint
from backend.api.v1 import routes