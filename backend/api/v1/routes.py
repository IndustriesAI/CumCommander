"""
API routes registration
"""
from backend.api.v1 import api_bp
from backend.api.v1.endpoints.videos import videos_api
from backend.api.v1.endpoints.categories import categories_api
from backend.api.v1.endpoints.admin import admin_api
from backend.api.v1.endpoints.monetization import monetization_api

# Register all API endpoints with the main API blueprint
api_bp.register_blueprint(videos_api)
api_bp.register_blueprint(categories_api)
api_bp.register_blueprint(admin_api)
api_bp.register_blueprint(monetization_api)