"""
VibeStream - API Routes
Provides RESTful API endpoints for the VibeStream application
"""
import os
import json
import logging
from flask import Blueprint, jsonify, request, current_app, g
from werkzeug.utils import secure_filename
import uuid

# Import Crux framework components
from crux.crux_manager import CruxManager
from crux.models.content import ContentSource, ProcessingStatus
from crux.processors.video_upload_processor import HostingProvider

# Configure logging
logger = logging.getLogger(__name__)

# Create Blueprint
api = Blueprint('api', __name__, url_prefix='/api')

# Allowed file extensions
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm'}

def allowed_file(filename):
    """Check if file has an allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_crux_manager():
    """Get or create a Crux manager instance"""
    if not hasattr(g, 'crux_manager'):
        # Configure Crux manager
        config = {
            'STREAMTAPE_LOGIN': os.environ.get('STREAMTAPE_LOGIN'),
            'STREAMTAPE_KEY': os.environ.get('STREAMTAPE_KEY'),
            'DOODSTREAM_API_KEY': os.environ.get('DOODSTREAM_API_KEY'),
            'REDTUBE_API_KEY': os.environ.get('REDTUBE_API_KEY')
        }
        
        # Create instance
        g.crux_manager = CruxManager(
            database=None,  # We'll handle database access separately
            config=config
        )
        
    return g.crux_manager

# Video Search API
@api.route('/videos/search')
def search_videos():
    """
    Search for videos from external sources
    Query parameters:
    - q: Search query
    - category: Video category
    - tags: Comma-separated list of tags
    - page: Page number (default: 1)
    - limit: Results per page (default: 20)
    """
    query = request.args.get('q')
    category = request.args.get('category')
    tags_param = request.args.get('tags')
    tags = tags_param.split(',') if tags_param else None
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 20))
    
    crux = get_crux_manager()
    results = crux.search_videos(
        query=query,
        category=category,
        tags=tags,
        page=page,
        limit=limit
    )
    
    return jsonify(results)

@api.route('/videos/import', methods=['POST'])
def import_video():
    """
    Import a video from an external source
    Request body:
    - video_id: Video ID
    - source: Content source (default: redtube)
    - providers: List of hosting providers (default: ["streamtape", "doodstream"])
    """
    data = request.json
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
        
    video_id = data.get('video_id')
    source_str = data.get('source', 'redtube')
    providers_list = data.get('providers', ['streamtape', 'doodstream'])
    
    if not video_id:
        return jsonify({"error": "Missing video_id parameter"}), 400
        
    # Convert source string to enum
    try:
        source = ContentSource(source_str)
    except ValueError:
        return jsonify({"error": f"Invalid source: {source_str}"}), 400
        
    # Convert providers list to enum
    providers = []
    for provider_str in providers_list:
        try:
            providers.append(HostingProvider(provider_str))
        except ValueError:
            return jsonify({"error": f"Invalid provider: {provider_str}"}), 400
    
    # Start import process
    crux = get_crux_manager()
    result = crux.import_video(video_id, source, providers)
    
    if "error" in result:
        return jsonify(result), 400
        
    return jsonify(result)

@api.route('/videos/import-url', methods=['POST'])
def import_video_by_url():
    """
    Import a video from an external URL
    Request body:
    - url: Video URL
    - providers: List of hosting providers (default: ["streamtape", "doodstream"])
    """
    data = request.json
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
        
    video_url = data.get('url')
    providers_list = data.get('providers', ['streamtape', 'doodstream'])
    
    if not video_url:
        return jsonify({"error": "Missing url parameter"}), 400
        
    # Convert providers list to enum
    providers = []
    for provider_str in providers_list:
        try:
            providers.append(HostingProvider(provider_str))
        except ValueError:
            return jsonify({"error": f"Invalid provider: {provider_str}"}), 400
    
    # Start import process
    crux = get_crux_manager()
    result = crux.import_video_by_url(video_url, providers)
    
    if "error" in result:
        return jsonify(result), 400
        
    return jsonify(result)

@api.route('/videos/upload', methods=['POST'])
def upload_video():
    """
    Upload a video file
    Form data:
    - file: Video file
    - title: Video title
    - description: Video description
    - providers: Comma-separated list of hosting providers (default: "streamtape,doodstream")
    """
    # Check if file was uploaded
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Allowed: mp4, avi, mov, mkv, webm"}), 400
    
    # Get form data
    title = request.form.get('title')
    description = request.form.get('description')
    providers_str = request.form.get('providers', 'streamtape,doodstream')
    providers_list = providers_str.split(',')
    
    # Convert providers list to enum
    providers = []
    for provider_str in providers_list:
        try:
            providers.append(HostingProvider(provider_str))
        except ValueError:
            return jsonify({"error": f"Invalid provider: {provider_str}"}), 400
    
    # Save file temporarily
    filename = secure_filename(file.filename)
    temp_dir = current_app.config.get('UPLOAD_FOLDER', '/tmp')
    os.makedirs(temp_dir, exist_ok=True)
    
    temp_path = os.path.join(temp_dir, f"{uuid.uuid4()}_{filename}")
    file.save(temp_path)
    
    # Upload file
    crux = get_crux_manager()
    result = crux.upload_local_video(
        file_path=temp_path,
        title=title,
        description=description,
        providers=providers
    )
    
    # Clean up temp file
    try:
        os.remove(temp_path)
    except Exception as e:
        logger.warning(f"Failed to clean up temp file {temp_path}: {e}")
    
    if "error" in result:
        return jsonify(result), 400
        
    return jsonify(result)

@api.route('/processing/<job_id>')
def check_processing_status(job_id):
    """
    Check the status of a processing job
    """
    crux = get_crux_manager()
    result = crux.check_processing_status(job_id)
    
    if "error" in result:
        return jsonify(result), 404
        
    return jsonify(result)

@api.route('/videos/monetize/<video_id>', methods=['POST'])
def monetize_video(video_id):
    """
    Create monetized links for a video
    """
    crux = get_crux_manager()
    success = crux.create_monetized_links(video_id)
    
    if not success:
        return jsonify({"error": "Failed to create monetized links"}), 400
        
    return jsonify({"success": True, "message": "Monetized links created"})

# API Routes for getting credentials requirement status
@api.route('/credentials/status')
def get_credentials_status():
    """
    Check which API credentials are configured
    """
    status = {
        "streamtape": {
            "login": bool(os.environ.get('STREAMTAPE_LOGIN')),
            "key": bool(os.environ.get('STREAMTAPE_KEY')),
            "ready": bool(os.environ.get('STREAMTAPE_LOGIN') and os.environ.get('STREAMTAPE_KEY'))
        },
        "doodstream": {
            "key": bool(os.environ.get('DOODSTREAM_API_KEY')),
            "ready": bool(os.environ.get('DOODSTREAM_API_KEY'))
        },
        "redtube": {
            "key": bool(os.environ.get('REDTUBE_API_KEY')),
            "ready": bool(os.environ.get('REDTUBE_API_KEY'))
        }
    }
    
    return jsonify(status)

# Categories API
@api.route('/categories')
def get_categories():
    """
    Get list of available video categories
    """
    crux = get_crux_manager()
    categories = crux.redtube.get_categories()
    
    return jsonify(categories)

# Tags API
@api.route('/tags')
def get_tags():
    """
    Get list of available video tags
    Query parameters:
    - category: Optional category to filter tags
    """
    category = request.args.get('category')
    
    crux = get_crux_manager()
    tags = crux.redtube.get_tags(category)
    
    return jsonify(tags)