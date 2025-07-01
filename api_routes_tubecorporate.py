"""
VibeStream - TubeCorporate API Routes
Routes for searching, importing, and managing TubeCorporate video content
"""
import logging
from flask import Blueprint, request, jsonify, session
from functools import wraps
from tubecorporate_client import TubeCorporateClient
from db_manager import Video, Category, db
import os
from datetime import datetime

# Set up logging
logger = logging.getLogger(__name__)

# Initialize TubeCorporate client
tube_client: TubeCorporateClient = TubeCorporateClient()

def init_services():
    """Initialize services if not already done"""
    global tube_client
    if tube_client is None:
        tube_client = TubeCorporateClient()
        logger.info("TubeCorporate client initialized")

def admin_required(f):
    """Ensure the user is an admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return jsonify({"error": "Admin access required"}), 401
        return f(*args, **kwargs)
    return decorated_function

# Create blueprint
tubecorporate_bp = Blueprint('tubecorporate', __name__, url_prefix='/api/tubecorporate')

@tubecorporate_bp.route('/search', methods=['GET'])
def search_videos():
    """
    Search for videos on TubeCorporate
    
    Query parameters:
    - q: Search query
    - page: Page number (default: 1)
    - limit: Results per page (default: 20)
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    query = request.args.get('q', '')
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 20))
    
    if not query:
        return jsonify({"error": "Search query required"}), 400
    
    try:
        result = tube_client.search_videos(query, page, limit)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate search error: {e}")
        return jsonify({"error": "Search failed"}), 500

@tubecorporate_bp.route('/videos', methods=['GET'])
def get_videos():
    """
    Get videos from TubeCorporate
    
    Query parameters:
    - category: Video category filter
    - page: Page number (default: 1)
    - limit: Results per page (default: 20)
    - order: Sort order (newest, popular, trending)
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    category = request.args.get('category', '')
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 20))
    days = int(request.args.get('days', 7))
    sorting = request.args.get('sorting', 'post_date')
    
    try:
        result = tube_client.get_videos(days=days, page=page, limit=limit, 
                                       sorting=sorting, categories=category)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate get videos error: {e}")
        return jsonify({"error": "Failed to fetch videos"}), 500

@tubecorporate_bp.route('/trending', methods=['GET'])
def get_trending_videos():
    """
    Get trending videos from TubeCorporate
    
    Query parameters:
    - timeframe: Trending timeframe (day, week, month) - default: day
    - limit: Number of videos (default: 20)
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    timeframe = request.args.get('timeframe', 'day')
    limit = int(request.args.get('limit', 20))
    
    try:
        result = tube_client.get_trending_videos(timeframe, limit)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate trending videos error: {e}")
        return jsonify({"error": "Failed to fetch trending videos"}), 500

@tubecorporate_bp.route('/categories', methods=['GET'])
def get_categories():
    """
    Get available categories from TubeCorporate
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    try:
        result = tube_client.get_categories()
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate categories error: {e}")
        return jsonify({"error": "Failed to fetch categories"}), 500

@tubecorporate_bp.route('/category/<category_id>', methods=['GET'])
def get_videos_by_category(category_id):
    """
    Get videos by category from TubeCorporate
    
    Query parameters:
    - page: Page number (default: 1)
    - limit: Results per page (default: 20)
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 20))
    
    try:
        result = tube_client.get_videos_by_category(category_id, page, limit)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate category videos error: {e}")
        return jsonify({"error": "Failed to fetch category videos"}), 500

@tubecorporate_bp.route('/video/<video_id>', methods=['GET'])
def get_video(video_id):
    """
    Get video details from TubeCorporate
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    try:
        result = tube_client.get_video_details(video_id)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate video details error: {e}")
        return jsonify({"error": "Failed to fetch video details"}), 500

@tubecorporate_bp.route('/embed/<video_id>', methods=['GET'])
def get_embed_code(video_id):
    """
    Get embed code for a TubeCorporate video
    
    Query parameters:
    - width: Embed width (default: 640)
    - height: Embed height (default: 360)
    - autoplay: Enable autoplay (default: false)
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    width = int(request.args.get('width', 640))
    height = int(request.args.get('height', 360))
    autoplay = request.args.get('autoplay', 'false').lower() == 'true'
    
    try:
        result = tube_client.get_embed_code(video_id, width, height, autoplay)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate embed code error: {e}")
        return jsonify({"error": "Failed to get embed code"}), 500

@tubecorporate_bp.route('/download/<video_id>', methods=['GET'])
def get_download_link(video_id):
    """
    Get download link for a TubeCorporate video
    
    Query parameters:
    - quality: Video quality (hd, sd) - default: hd
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    quality = request.args.get('quality', 'hd')
    
    try:
        result = tube_client.get_download_link(video_id, quality)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate download link error: {e}")
        return jsonify({"error": "Failed to get download link"}), 500

@tubecorporate_bp.route('/import', methods=['POST'])
@admin_required
def import_video():
    """
    Import a video from TubeCorporate to local database
    
    Request body:
    - video_id: TubeCorporate video ID
    - category_id: Local category ID (optional)
    - is_featured: Mark as featured (optional)
    - is_premium: Mark as premium (optional)
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    data = request.get_json()
    if not data or 'video_id' not in data:
        return jsonify({"error": "video_id is required"}), 400
    
    video_id = data['video_id']
    category_id = data.get('category_id')
    is_featured = data.get('is_featured', False)
    is_premium = data.get('is_premium', False)
    
    try:
        # Check if video already exists
        existing_video = Video.query.filter_by(
            source_type='tubecorporate',
            source_id=video_id
        ).first()
        
        if existing_video:
            return jsonify({"error": "Video already imported"}), 409
        
        # Get video details from TubeCorporate
        tube_video = tube_client.get_video_details(video_id)
        
        if "error" in tube_video:
            return jsonify({"error": f"Failed to fetch video: {tube_video['error']}"}), 500
        
        # Normalize video data
        normalized_video = tube_client.normalize_video_data(tube_video)
        
        if not normalized_video:
            return jsonify({"error": "Failed to normalize video data"}), 500
        
        # Create new video entry
        new_video = Video(
            title=normalized_video.get('title', 'Untitled'),
            description=normalized_video.get('description', ''),
            url=normalized_video.get('url', ''),
            embed_url=normalized_video.get('embed_url', ''),
            thumbnail_url=normalized_video.get('thumbnail_url', ''),
            duration=normalized_video.get('duration', 0),
            views=0,  # Start with 0 local views
            likes=0,  # Start with 0 local likes
            source_type='tubecorporate',
            source_id=video_id,
            category_id=category_id,
            is_featured=is_featured,
            is_premium=is_premium,
            tags=','.join(normalized_video.get('tags', [])) if normalized_video.get('tags') else '',
            created_at=datetime.utcnow()
        )
        
        db.session.add(new_video)
        db.session.commit()
        
        logger.info(f"Successfully imported TubeCorporate video: {video_id}")
        
        return jsonify({
            "message": "Video imported successfully",
            "video_id": new_video.id,
            "title": new_video.title
        })
    
    except Exception as e:
        db.session.rollback()
        logger.error(f"TubeCorporate import error: {e}")
        return jsonify({"error": "Import failed"}), 500

@tubecorporate_bp.route('/monetization/<video_id>', methods=['GET'])
def get_monetization_data(video_id):
    """
    Get monetization information for a TubeCorporate video
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    try:
        result = tube_client.get_monetization_data(video_id)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate monetization error: {e}")
        return jsonify({"error": "Failed to fetch monetization data"}), 500

@tubecorporate_bp.route('/report_view', methods=['POST'])
def report_view():
    """
    Report a video view to TubeCorporate for analytics
    
    Request body:
    - video_id: TubeCorporate video ID
    - user_ip: User IP address (optional)
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    data = request.get_json()
    if not data or 'video_id' not in data:
        return jsonify({"error": "video_id is required"}), 400
    
    video_id = data['video_id']
    user_ip = data.get('user_ip', request.remote_addr)
    
    try:
        result = tube_client.report_view(video_id, user_ip)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate view report error: {e}")
        return jsonify({"error": "Failed to report view"}), 500

@tubecorporate_bp.route('/embed', methods=['GET'])
def get_embed_feed():
    """
    Get embed feed from TubeCorporate (matches admin/feeds/embed/ endpoint)
    
    Query parameters:
    - categories: Comma-separated categories (URL encoded)
    - promo: Promo parameter for affiliate tracking
    - limit: Number of videos (default: 20)
    """
    init_services()
    
    if not tube_client.is_available():
        return jsonify({"error": "TubeCorporate API not available"}), 503
    
    categories = request.args.get('categories', '')
    promo = request.args.get('promo', '')
    limit = int(request.args.get('limit', 20))
    
    try:
        result = tube_client.get_embed_feed(categories, promo, limit)
        
        if "error" in result:
            return jsonify(result), 500
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"TubeCorporate embed feed error: {e}")
        return jsonify({"error": "Failed to fetch embed feed"}), 500

@tubecorporate_bp.route('/test_real_domain', methods=['GET'])
def test_real_domain():
    """
    Test TubeCorporate integration with the real domain format
    """
    init_services()
    
    # Test with hdzog.com format from the provided URL
    test_domain = "https://hdzog.com"
    test_categories = "Amateur,Anal,Asian,Big Tits,Blonde,Brunette"
    
    # Create a temporary client for testing
    from tubecorporate_client import TubeCorporateClient
    test_client = TubeCorporateClient(test_domain)
    
    try:
        # Test the embed feed endpoint
        result = test_client.get_embed_feed(categories=test_categories, limit=5)
        
        return jsonify({
            "test_domain": test_domain,
            "test_categories": test_categories,
            "result": result,
            "status": "success" if "error" not in result else "error"
        })
    
    except Exception as e:
        logger.error(f"TubeCorporate domain test error: {e}")
        return jsonify({
            "test_domain": test_domain,
            "error": str(e),
            "status": "error"
        }), 500

@tubecorporate_bp.route('/status', methods=['GET'])
def api_status():
    """
    Check TubeCorporate API status
    """
    init_services()
    
    try:
        is_available = tube_client.is_available()
        
        return jsonify({
            "status": "available" if is_available else "unavailable",
            "api_configured": tube_client.api_key is not None,
            "base_url": tube_client.base_url,
            "service": "TubeCorporate"
        })
    
    except Exception as e:
        logger.error(f"TubeCorporate status check error: {e}")
        return jsonify({
            "status": "error",
            "error": str(e),
            "service": "TubeCorporate"
        }), 500

@tubecorporate_bp.route('/pipeline/run', methods=['POST'])
@admin_required
def run_pipeline():
    """
    Run the complete TubeCorporate to Mirrored.to pipeline
    
    Request body:
    - categories: Comma-separated categories to target
    - days: Number of days to look back (default: 1)
    - limit: Maximum videos to process (default: 20)
    - quality_filter: Apply quality filtering (default: true)
    - auto_feature: Auto-feature high-quality videos (default: true)
    """
    init_services()
    
    data = request.get_json() or {}
    
    try:
        from tubecorporate_pipeline import TubeCorporatePipeline
        
        pipeline = TubeCorporatePipeline()
        
        config = {
            "categories": data.get("categories", ""),
            "days": data.get("days", 1),
            "limit": data.get("limit", 20),
            "quality_filter": data.get("quality_filter", True),
            "auto_feature": data.get("auto_feature", True),
            "update_sitemap": data.get("update_sitemap", False),
            "notifications": data.get("notifications", False)
        }
        
        logger.info(f"Starting pipeline with config: {config}")
        result = pipeline.run_full_pipeline(config)
        
        return jsonify({
            "status": "success",
            "pipeline_result": result,
            "config": config
        })
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@tubecorporate_bp.route('/pipeline/discover', methods=['POST'])
@admin_required
def run_discovery():
    """
    Run discovery phase only (no upload or import)
    
    Request body:
    - categories: Categories to search
    - days: Days to look back
    - limit: Maximum videos to discover
    """
    init_services()
    
    data = request.get_json() or {}
    
    try:
        from tubecorporate_pipeline import TubeCorporatePipeline
        
        pipeline = TubeCorporatePipeline()
        
        discovered_videos = pipeline.discover_videos(
            days=data.get("days", 1),
            categories=data.get("categories", ""),
            limit=data.get("limit", 50),
            quality_filter=data.get("quality_filter", True)
        )
        
        return jsonify({
            "status": "success",
            "discovered_count": len(discovered_videos),
            "videos": discovered_videos[:10],  # Return first 10 for preview
            "total_available": len(discovered_videos)
        })
        
    except Exception as e:
        logger.error(f"Discovery failed: {e}")
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@tubecorporate_bp.route('/mirrored/upload', methods=['POST'])
@admin_required
def upload_to_mirrored():
    """
    Upload a specific TubeCorporate video to Mirrored.to
    
    Request body:
    - video_id: TubeCorporate video ID
    - quality: Upload quality (hd, sd)
    """
    init_services()
    
    data = request.get_json()
    if not data or 'video_id' not in data:
        return jsonify({"error": "video_id is required"}), 400
    
    video_id = data['video_id']
    quality = data.get('quality', 'hd')
    
    try:
        # Get video details from TubeCorporate
        tube_video = tube_client.get_video_details(video_id)
        
        if "error" in tube_video:
            return jsonify({"error": f"Failed to fetch video: {tube_video['error']}"}), 500
        
        # Upload to Mirrored.to
        from mirrored_uploader import MirroredUploader
        uploader = MirroredUploader()
        
        upload_result = uploader.upload_from_tubecorporate(tube_video, quality)
        
        return jsonify({
            "status": "success" if upload_result.get("success") else "error",
            "upload_result": upload_result,
            "original_video": {
                "id": video_id,
                "title": tube_video.get("title", ""),
                "duration": tube_video.get("duration", 0)
            }
        })
        
    except Exception as e:
        logger.error(f"Mirrored.to upload failed: {e}")
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@tubecorporate_bp.route('/mirrored/bulk_upload', methods=['POST'])
@admin_required
def bulk_upload_to_mirrored():
    """
    Bulk upload multiple TubeCorporate videos to Mirrored.to
    
    Request body:
    - video_ids: List of TubeCorporate video IDs
    - quality: Upload quality (default: hd)
    - delay: Delay between uploads in seconds (default: 30)
    """
    init_services()
    
    data = request.get_json()
    if not data or 'video_ids' not in data:
        return jsonify({"error": "video_ids list is required"}), 400
    
    video_ids = data['video_ids']
    quality = data.get('quality', 'hd')
    delay = data.get('delay', 30)
    
    if not isinstance(video_ids, list):
        return jsonify({"error": "video_ids must be a list"}), 400
    
    try:
        from mirrored_uploader import MirroredUploader
        
        uploader = MirroredUploader()
        
        # Get video data for all IDs
        tube_videos = []
        for video_id in video_ids:
            tube_video = tube_client.get_video_details(video_id)
            if "error" not in tube_video:
                tube_videos.append(tube_video)
        
        # Bulk upload
        upload_results = uploader.bulk_upload(tube_videos, delay)
        
        successful_uploads = len([r for r in upload_results if r.get("success")])
        
        return jsonify({
            "status": "completed",
            "total_requested": len(video_ids),
            "total_processed": len(tube_videos),
            "successful_uploads": successful_uploads,
            "upload_results": upload_results
        })
        
    except Exception as e:
        logger.error(f"Bulk upload failed: {e}")
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@tubecorporate_bp.route('/pipeline/status', methods=['GET'])
def pipeline_status():
    """
    Get status of pipeline services
    """
    try:
        from mirrored_uploader import MirroredUploader
        
        # Check TubeCorporate status
        tube_status = tube_client.is_available() if tube_client else False
        
        # Check Mirrored.to status
        uploader = MirroredUploader()
        mirrored_status = uploader.is_available()
        
        # Check AI service status
        from ai_service import AIService
        ai_service = AIService()
        ai_status = ai_service.is_available()
        
        return jsonify({
            "pipeline_status": "ready" if all([tube_status, mirrored_status]) else "partial",
            "services": {
                "tubecorporate": {
                    "status": "available" if tube_status else "unavailable",
                    "configured": tube_client.base_url is not None if tube_client else False
                },
                "mirrored_to": {
                    "status": "available" if mirrored_status else "unavailable",
                    "configured": True
                },
                "ai_service": {
                    "status": "available" if ai_status else "unavailable",
                    "configured": ai_status
                }
            },
            "pipeline_features": {
                "video_discovery": tube_status,
                "mirrored_upload": mirrored_status,
                "ai_enhancement": ai_status,
                "database_import": True
            }
        })
        
    except Exception as e:
        logger.error(f"Pipeline status check failed: {e}")
        return jsonify({
            "pipeline_status": "error",
            "error": str(e)
        }), 500

def register_routes(app):
    """Register TubeCorporate routes with the app"""
    app.register_blueprint(tubecorporate_bp)
    logger.info("TubeCorporate API routes registered")