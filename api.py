"""
VibeStream - API Routes Blueprint
This module defines Flask API routes for video upload, import, and monetization
"""
import os
import logging
import tempfile
import uuid
import json
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename

# Import Crux framework
from crux.crux_manager import CruxManager
from crux.processors.video_upload_processor import VideoFileProcessor
from crux.models.content import HostingProvider, VideoSource

# Configure logging
logger = logging.getLogger(__name__)

# Create Blueprint
api = Blueprint('api', __name__, url_prefix='/api')

# Initialize Crux manager with configuration
crux_manager = None
video_processor = None

def get_crux_manager():
    """Get or create a Crux manager instance"""
    global crux_manager, video_processor
    
    if crux_manager is None:
        # Initialize with configuration from environment variables
        config = {
            'STREAMTAPE_LOGIN': os.environ.get('STREAMTAPE_LOGIN', ''),
            'STREAMTAPE_KEY': os.environ.get('STREAMTAPE_KEY', ''),
            'DOODSTREAM_API_KEY': os.environ.get('DOODSTREAM_API_KEY', ''),
            'REDTUBE_API_KEY': os.environ.get('REDTUBE_API_KEY', ''),
            'REQUEST_DELAY': int(os.environ.get('REQUEST_DELAY', 2))
        }
        
        crux_manager = CruxManager(config)
        video_processor = VideoFileProcessor(crux_manager, config)
        
    return crux_manager

@api.route('/search', methods=['GET'])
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
    query = request.args.get('q', '')
    category = request.args.get('category', None)
    tags_param = request.args.get('tags', None)
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 20))
    
    # Parse tags from comma-separated string
    tags = None
    if tags_param:
        tags = [tag.strip() for tag in tags_param.split(',')]
    
    # Get Crux manager
    crux = get_crux_manager()
    
    # Search for videos
    videos = crux.search_content(query, 'redtube', category, tags, page, limit)
    
    # Convert to JSON-serializable format
    results = []
    for video in videos:
        results.append(video.to_dict())
    
    return jsonify({
        'success': True,
        'count': len(results),
        'results': results
    })

@api.route('/import', methods=['POST'])
def import_video():
    """
    Import a video from an external source
    
    Request body:
    - video_id: Video ID
    - source: Content source (default: redtube)
    - providers: List of hosting providers (default: ["streamtape", "doodstream"])
    """
    data = request.json or {}
    
    video_id = data.get('video_id')
    source = data.get('source', 'redtube')
    providers = data.get('providers', ["streamtape", "doodstream"])
    
    if not video_id:
        return jsonify({
            'success': False,
            'error': 'Missing video_id parameter'
        }), 400
    
    # Get Crux manager
    crux = get_crux_manager()
    
    # Get video by ID
    content = crux.get_content_by_id(video_id, source)
    
    if not content:
        return jsonify({
            'success': False,
            'error': f'Video not found with ID: {video_id}'
        }), 404
    
    # Process the import
    processor = video_processor
    result = processor.process_url_import(content.source.source_url, providers)
    
    if result and result.get('success'):
        return jsonify(result)
    else:
        error_msg = result.get('error', 'Unknown error during import')
        return jsonify({
            'success': False,
            'error': error_msg
        }), 500

@api.route('/import/url', methods=['POST'])
def import_video_by_url():
    """
    Import a video from an external URL
    
    Request body:
    - url: Video URL
    - providers: List of hosting providers (default: ["streamtape", "doodstream"])
    """
    data = request.json or {}
    
    url = data.get('url')
    providers = data.get('providers', ["streamtape", "doodstream"])
    
    if not url:
        return jsonify({
            'success': False,
            'error': 'Missing url parameter'
        }), 400
    
    # Process the import
    processor = video_processor or VideoFileProcessor(get_crux_manager())
    result = processor.process_url_import(url, providers)
    
    if result and result.get('success'):
        return jsonify(result)
    else:
        error_msg = result.get('error', 'Unknown error during import')
        return jsonify({
            'success': False,
            'error': error_msg
        }), 500

def allowed_file(filename):
    """Check if file has an allowed extension"""
    allowed_extensions = {'mp4', 'avi', 'mov', 'mkv', 'webm'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

@api.route('/upload', methods=['POST'])
def upload_video():
    """
    Upload a video file
    
    Form data:
    - file: Video file
    - title: Video title
    - description: Video description
    - providers: Comma-separated list of hosting providers (default: "streamtape,doodstream")
    """
    # Check if the request has the file part
    if 'file' not in request.files:
        return jsonify({
            'success': False,
            'error': 'No file part in the request'
        }), 400
    
    file = request.files['file']
    
    # Check if file is selected
    if file.filename == '':
        return jsonify({
            'success': False,
            'error': 'No file selected'
        }), 400
    
    # Check if file has allowed extension
    if not allowed_file(file.filename):
        return jsonify({
            'success': False,
            'error': 'File type not allowed'
        }), 400
    
    # Get metadata from form
    title = request.form.get('title', file.filename)
    description = request.form.get('description', '')
    providers_param = request.form.get('providers', 'streamtape,doodstream')
    
    # Parse providers from comma-separated string
    providers = [p.strip() for p in providers_param.split(',')]
    
    # Create metadata
    metadata = {
        'title': title,
        'description': description,
        'tags': request.form.get('tags', '').split(',') if request.form.get('tags') else [],
        'categories': request.form.get('categories', '').split(',') if request.form.get('categories') else []
    }
    
    # Process upload with VideoFileProcessor
    processor = video_processor or VideoFileProcessor(get_crux_manager())
    
    try:
        # Save file to temporary location
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(secure_filename(file.filename))[1])
        file.save(temp_file.name)
        temp_file.close()
        
        # Process the upload
        result = processor.process_upload(temp_file.name, metadata, providers)
        
        # Clean up temporary file
        os.unlink(temp_file.name)
        
        if result and result.get('success'):
            return jsonify(result)
        else:
            error_msg = result.get('error', 'Unknown error during upload')
            return jsonify({
                'success': False,
                'error': error_msg
            }), 500
            
    except Exception as e:
        logger.error(f"Error processing upload: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@api.route('/status/<job_id>', methods=['GET'])
def check_processing_status(job_id):
    """
    Check the status of a processing job
    """
    processor = video_processor or VideoFileProcessor(get_crux_manager())
    status = processor.get_job_status(job_id)
    
    return jsonify(status)

@api.route('/monetize/<content_id>', methods=['POST'])
def monetize_video(content_id):
    """
    Create monetized links for a video
    """
    data = request.json or {}
    platforms = data.get('platforms', None)  # Optional list of specific platforms to monetize
    
    crux = get_crux_manager()
    
    # Generate monetization links
    content = crux.generate_monetization_links(content_id, platforms)
    
    if not content:
        return jsonify({
            'success': False,
            'error': f'Content not found: {content_id}'
        }), 404
    
    # Extract monetization information
    monetization_info = {}
    for hosted_video in content.hosting_providers:
        if hosted_video.monetized and hosted_video.monetization_links:
            monetization_info[hosted_video.provider.value] = hosted_video.monetization_links
    
    return jsonify({
        'success': True,
        'content_id': content_id,
        'monetization': monetization_info
    })

@api.route('/credentials/status', methods=['GET'])
def get_credentials_status():
    """
    Check which API credentials are configured
    """
    status = {
        'streamtape': bool(os.environ.get('STREAMTAPE_LOGIN') and os.environ.get('STREAMTAPE_KEY')),
        'doodstream': bool(os.environ.get('DOODSTREAM_API_KEY')),
        'redtube': bool(os.environ.get('REDTUBE_API_KEY'))
    }
    
    return jsonify({
        'success': True,
        'credentials': status
    })

@api.route('/categories', methods=['GET'])
def get_categories():
    """
    Get list of available video categories
    """
    crux = get_crux_manager()
    categories = crux.get_categories('redtube')
    
    return jsonify({
        'success': True,
        'categories': categories
    })

@api.route('/tags', methods=['GET'])
def get_tags():
    """
    Get list of available video tags
    
    Query parameters:
    - category: Optional category to filter tags
    """
    category = request.args.get('category', None)
    
    crux = get_crux_manager()
    tags = crux.get_tags('redtube', category)
    
    return jsonify({
        'success': True,
        'tags': tags
    })