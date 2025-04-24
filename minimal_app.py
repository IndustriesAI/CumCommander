"""
VibeStream - Minimal Application
A super lightweight Flask application to test EPorner API integration.
Designed to start quickly on Replit.
"""
import os
import flask
from flask import Flask, jsonify, request, render_template_string

# Create a minimal Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "vibestream_test_key")

# Basic homepage HTML template
HOME_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>VibeStream - EPorner API Test</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        h1 { color: #333; }
        .card { background: #f5f5f5; padding: 15px; margin: 15px 0; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .endpoints { margin-top: 20px; }
        .endpoint { margin: 10px 0; }
        pre { background: #eee; padding: 10px; border-radius: 3px; overflow-x: auto; }
        .btn { display: inline-block; background: #4CAF50; color: white; padding: 8px 16px; 
               text-decoration: none; border-radius: 4px; margin-top: 10px; }
        .btn:hover { background: #45a049; }
    </style>
</head>
<body>
    <h1>VibeStream - EPorner API Test</h1>
    
    <div class="card">
        <h2>About</h2>
        <p>This is a minimal application to test the EPorner API integration.</p>
        <p>Use the endpoints below to test various API features.</p>
    </div>
    
    <div class="card endpoints">
        <h2>API Endpoints</h2>
        <div class="endpoint">
            <h3>Search Videos</h3>
            <pre>/api/eporner/search?q=nature&page=1&per_page=5</pre>
            <a href="/api/eporner/search?q=nature&page=1&per_page=5" class="btn">Try it</a>
        </div>
        
        <div class="endpoint">
            <h3>Trending Videos</h3>
            <pre>/api/eporner/trending?page=1&per_page=5</pre>
            <a href="/api/eporner/trending?page=1&per_page=5" class="btn">Try it</a>
        </div>
        
        <div class="endpoint">
            <h3>Categories</h3>
            <pre>/api/eporner/categories</pre>
            <a href="/api/eporner/categories" class="btn">Try it</a>
        </div>
    </div>
    
    <div class="card">
        <h2>Test Import</h2>
        <p>To test video import, first search for a video or get trending videos, then use the video ID in this endpoint:</p>
        <pre>POST /api/eporner/import
Content-Type: application/json

{
  "video_id": "VIDEO_ID",
  "providers": ["streamtape", "doodstream"]
}</pre>
    </div>
    
    <div class="card">
        <h2>API Status</h2>
        <p>Use this endpoint to check if the API is working properly:</p>
        <pre>/health</pre>
        <a href="/health" class="btn">Check Health</a>
    </div>
</body>
</html>
"""

# Placeholder for EPorner collector
eporner_collector = None

def init_eporner():
    """Initialize EPorner collector"""
    global eporner_collector
    
    if eporner_collector is None:
        try:
            from crux.collectors.eporner_collector import create_eporner_collector
            eporner_collector = create_eporner_collector({
                'rate_limit_delay': 1.0  # Be nice to the API
            })
            print("EPorner collector initialized")
            return True
        except ImportError as e:
            print(f"Failed to import EPorner collector: {e}")
            return False
        except Exception as e:
            print(f"Error initializing EPorner collector: {e}")
            return False
    
    return True

# Define routes
@app.route('/')
def index():
    """Render homepage"""
    return render_template_string(HOME_TEMPLATE)

@app.route('/api/eporner/search')
def search_videos():
    """Search for videos on EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    query = request.args.get('q', '')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 5))
    order = request.args.get('order', 'top-weekly')
    
    if not query:
        return jsonify({"success": False, "error": "Search query is required"}), 400
    
    try:
        results = eporner_collector.search_videos(
            query=query,
            page=page,
            per_page=per_page,
            order=order
        )
        return jsonify(results)
    except Exception as e:
        print(f"Error searching videos: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/eporner/trending')
def trending_videos():
    """Get trending videos from EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 5))
    order = request.args.get('order', 'top-weekly')
    
    try:
        results = eporner_collector.get_trending_videos(
            page=page,
            per_page=per_page,
            order=order
        )
        return jsonify(results)
    except Exception as e:
        print(f"Error getting trending videos: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/eporner/categories')
def get_categories():
    """Get available categories from EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    try:
        results = eporner_collector.get_available_categories()
        return jsonify(results)
    except Exception as e:
        print(f"Error getting categories: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/eporner/categories/<category>')
def get_videos_by_category(category):
    """Get videos by category from EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 5))
    order = request.args.get('order', 'latest')
    
    try:
        results = eporner_collector.get_videos_by_category(
            category=category,
            page=page,
            per_page=per_page,
            order=order
        )
        return jsonify(results)
    except Exception as e:
        print(f"Error getting videos by category: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/eporner/video/<video_id>')
def get_video(video_id):
    """Get video details from EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    try:
        results = eporner_collector.get_video_by_id(video_id)
        return jsonify(results)
    except Exception as e:
        print(f"Error getting video details: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/eporner/import', methods=['POST'])
def import_video():
    """Import a video from EPorner to hosting providers"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    # Check API credentials
    streamtape_login = os.environ.get('STREAMTAPE_LOGIN')
    streamtape_key = os.environ.get('STREAMTAPE_KEY')
    doodstream_key = os.environ.get('DOODSTREAM_API_KEY')
    
    if not (streamtape_login and streamtape_key and doodstream_key):
        return jsonify({
            "success": False, 
            "error": "API credentials not configured. Make sure STREAMTAPE_LOGIN, STREAMTAPE_KEY, and DOODSTREAM_API_KEY are set in environment variables."
        }), 401
    
    # Get request data
    data = request.json
    if not data or 'video_id' not in data:
        return jsonify({"success": False, "error": "Video ID is required"}), 400
    
    video_id = data.get('video_id')
    providers = data.get('providers', ['streamtape', 'doodstream'])
    
    try:
        # Get video details
        video = eporner_collector.get_video_by_id(video_id)
        if not video or 'streams' not in video:
            return jsonify({"success": False, "error": "Video not found or no streams available"}), 404
        
        # Initialize results
        results = {
            "success": True,
            "video": video,
            "uploads": {}
        }
        
        # Import to StreamTape if requested
        if 'streamtape' in providers:
            try:
                from crux.collectors.streamtape_service import StreamtapeService
                streamtape = StreamtapeService(streamtape_login, streamtape_key)
                
                # Select the highest quality stream
                stream_url = None
                for quality in ['1080', '720', '480', '360', '240']:
                    if quality in video.get('streams', {}):
                        stream_url = video['streams'][quality]
                        break
                
                if stream_url:
                    streamtape_result = streamtape.remote_upload(
                        url=stream_url,
                        folder=None,
                        name=f"{video.get('title', 'EPorner Video')} - {video_id}"
                    )
                    results['uploads']['streamtape'] = {
                        "success": True,
                        **streamtape_result
                    }
                else:
                    results['uploads']['streamtape'] = {
                        "success": False,
                        "error": "No suitable stream found"
                    }
            except Exception as e:
                results['uploads']['streamtape'] = {
                    "success": False,
                    "error": str(e)
                }
        
        # Import to DoodStream if requested
        if 'doodstream' in providers:
            try:
                from crux.collectors.doodstream_service import DoodStreamService
                doodstream = DoodStreamService(doodstream_key)
                
                # Select the highest quality stream
                stream_url = None
                for quality in ['1080', '720', '480', '360', '240']:
                    if quality in video.get('streams', {}):
                        stream_url = video['streams'][quality]
                        break
                
                if stream_url:
                    doodstream_result = doodstream.remote_upload(
                        url=stream_url,
                        return_type="json"
                    )
                    results['uploads']['doodstream'] = {
                        "success": True,
                        **doodstream_result
                    }
                else:
                    results['uploads']['doodstream'] = {
                        "success": False,
                        "error": "No suitable stream found"
                    }
            except Exception as e:
                results['uploads']['doodstream'] = {
                    "success": False,
                    "error": str(e)
                }
        
        return jsonify(results)
    except Exception as e:
        print(f"Error importing video: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "eporner_collector": eporner_collector is not None,
        "version": "0.1.0"
    })

if __name__ == '__main__':
    # Start the server
    app.run(host='0.0.0.0', port=5000)