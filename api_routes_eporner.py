"""
VibeStream - EPorner API Routes
Routes for searching, importing, and managing EPorner content
"""

import os
import logging
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

# Import Crux framework components
from crux.collectors.eporner_collector import create_eporner_collector
from crux.collectors.streamtape_service import StreamtapeService
from crux.collectors.doodstream_service import DoodStreamService

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create blueprint
eporner_bp = Blueprint('eporner', __name__, url_prefix='/api/eporner')

# Initialize collector and services
eporner_collector = None
streamtape_service = None
doodstream_service = None

def init_services():
    """Initialize services if not already done"""
    global eporner_collector, streamtape_service, doodstream_service
    
    if eporner_collector is None:
        eporner_collector = create_eporner_collector({
            'rate_limit_delay': 1.0  # Be nice to the API
        })
    
    if streamtape_service is None:
        # Get credentials from environment variables
        streamtape_login = os.environ.get('STREAMTAPE_LOGIN', '')
        streamtape_key = os.environ.get('STREAMTAPE_KEY', '')
        
        if streamtape_login and streamtape_key:
            streamtape_service = StreamtapeService(streamtape_login, streamtape_key)
    
    if doodstream_service is None:
        # Get API key from environment variables
        doodstream_api_key = os.environ.get('DOODSTREAM_API_KEY', '')
        
        if doodstream_api_key:
            doodstream_service = DoodStreamService(doodstream_api_key)

# Helper function for admin-required routes
def admin_required(f):
    """Ensure the user is an admin"""
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            return jsonify({
                "success": False,
                "error": "Admin access required"
            }), 403
        return f(*args, **kwargs)
    return decorated_function

@eporner_bp.route('/search', methods=['GET'])
def search_videos():
    """
    Search for videos on EPorner
    
    Query parameters:
    - q: Search query
    - page: Page number (default: 1)
    - per_page: Results per page (default: 20)
    - order: Sort order (default: top-weekly)
        Options: top-weekly, top-monthly, top-all-time, top-rated,
                 longest, shortest, latest, viewed
    """
    init_services()
    
    # Get query parameters
    query = request.args.get('q', '')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    order = request.args.get('order', 'top-weekly')
    
    if not query:
        return jsonify({
            "success": False,
            "error": "Search query is required"
        }), 400
    
    # Perform search
    results = eporner_collector.search_videos(
        query=query,
        page=page,
        per_page=per_page,
        order=order
    )
    
    # Return results
    return jsonify(results)

@eporner_bp.route('/trending', methods=['GET'])
def trending_videos():
    """
    Get trending videos from EPorner
    
    Query parameters:
    - page: Page number (default: 1)
    - per_page: Results per page (default: 20)
    - order: Sort order (default: top-weekly)
        Options: top-weekly, top-monthly, top-all-time, top-rated,
                 longest, shortest, latest, viewed
    """
    init_services()
    
    # Get query parameters
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    order = request.args.get('order', 'top-weekly')
    
    # Get trending videos
    results = eporner_collector.get_trending_videos(
        page=page,
        per_page=per_page,
        order=order
    )
    
    # Return results
    return jsonify(results)

@eporner_bp.route('/categories', methods=['GET'])
def get_categories():
    """
    Get available categories from EPorner
    """
    init_services()
    
    # Get categories
    results = eporner_collector.get_available_categories()
    
    # Return results
    return jsonify(results)

@eporner_bp.route('/categories/<category>', methods=['GET'])
def get_videos_by_category(category):
    """
    Get videos by category from EPorner
    
    Query parameters:
    - page: Page number (default: 1)
    - per_page: Results per page (default: 20)
    - order: Sort order (default: latest)
        Options: top-weekly, top-monthly, top-all-time, top-rated,
                 longest, shortest, latest, viewed
    """
    init_services()
    
    # Get query parameters
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    order = request.args.get('order', 'latest')
    
    # Get videos by category
    results = eporner_collector.get_videos_by_category(
        category=category,
        page=page,
        per_page=per_page,
        order=order
    )
    
    # Return results
    return jsonify(results)

@eporner_bp.route('/video/<video_id>', methods=['GET'])
def get_video(video_id):
    """
    Get video details from EPorner
    """
    init_services()
    
    # Get video details
    results = eporner_collector.get_video_by_id(video_id)
    
    # Return results
    return jsonify(results)

@eporner_bp.route('/import', methods=['POST'])
@admin_required
def import_video():
    """
    Import a video from EPorner to StreamTape and DoodStream
    
    Request body:
    - video_id: EPorner video ID
    - providers: List of hosting providers (default: ["streamtape", "doodstream"])
    """
    init_services()
    
    # Get request data
    data = request.json
    if not data:
        return jsonify({
            "success": False,
            "error": "No data provided"
        }), 400
    
    video_id = data.get('video_id')
    providers = data.get('providers', ["streamtape", "doodstream"])
    
    if not video_id:
        return jsonify({
            "success": False,
            "error": "Video ID is required"
        }), 400
    
    # Get video details from EPorner
    video_data = eporner_collector.get_video_by_id(video_id)
    
    if not video_data or not video_data.get('success', False):
        return jsonify({
            "success": False,
            "error": f"Failed to get video details: {video_data.get('error', 'Unknown error')}"
        }), 400
    
    # Check if services are initialized
    missing_services = []
    if "streamtape" in providers and streamtape_service is None:
        missing_services.append("StreamTape")
    
    if "doodstream" in providers and doodstream_service is None:
        missing_services.append("DoodStream")
    
    if missing_services:
        return jsonify({
            "success": False,
            "error": f"Missing API credentials for: {', '.join(missing_services)}"
        }), 400
    
    # Get the video URL - this would typically be the download URL for the video
    # For this example, we'll use the embed URL, but in a real implementation
    # you would use a direct download URL or scrape the website to get it
    video_url = video_data.get('embed_url', '')
    
    if not video_url:
        return jsonify({
            "success": False,
            "error": "Failed to get video URL"
        }), 400
    
    # Initialize upload results
    upload_results = {}
    
    # Upload to StreamTape if requested
    if "streamtape" in providers and streamtape_service is not None:
        try:
            streamtape_result = streamtape_service.remote_upload(video_url)
            upload_results["streamtape"] = streamtape_result
        except Exception as e:
            upload_results["streamtape"] = {
                "success": False,
                "error": str(e)
            }
    
    # Upload to DoodStream if requested
    if "doodstream" in providers and doodstream_service is not None:
        try:
            doodstream_result = doodstream_service.add_upload(video_url)
            upload_results["doodstream"] = doodstream_result
        except Exception as e:
            upload_results["doodstream"] = {
                "success": False,
                "error": str(e)
            }
    
    # Return results
    return jsonify({
        "success": True,
        "video": video_data,
        "uploads": upload_results
    })

# Register the blueprint
def register_routes(app):
    """Register EPorner routes with the app"""
    app.register_blueprint(eporner_bp)
    logger.info("EPorner routes registered")