"""
API v1 package initialization
"""
from flask import Blueprint

# Create API blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

# We need to import routes after creating the blueprint to avoid circular imports
# This is where all the endpoints are registered with the blueprint
from backend.api.v1 import routes