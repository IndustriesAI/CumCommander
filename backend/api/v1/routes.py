"""
API routes registration
"""
from backend.api.v1 import api_bp
from backend.api.v1.endpoints.videos import videos_bp
from backend.api.v1.endpoints.categories import categories_bp

# Register all API endpoints with the main API blueprint
api_bp.register_blueprint(videos_bp)
api_bp.register_blueprint(categories_bp)

# Uncomment these once the endpoints are implemented
# from backend.api.v1.endpoints.admin import admin_bp
# from backend.api.v1.endpoints.monetization import monetization_bp
# api_bp.register_blueprint(admin_bp)
# api_bp.register_blueprint(monetization_bp)