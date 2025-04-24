"""
Ultra-lightweight Flask app specifically for testing EPorner API routes.
This minimal version is designed to start up quickly on Replit.
"""
import os
import logging
from flask import Flask, jsonify, request

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("eporner_test_app")
logger.info("Starting EPorner test application")

# Create a minimal Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "vibestream_test_key")

# Placeholder for EPorner collector
eporner_collector = None

def init_eporner():
    """Initialize EPorner collector"""
    global eporner_collector
    
    if eporner_collector is None:
        try:
            # Try to import the collector
            from crux.collectors.eporner_collector import create_eporner_collector
            eporner_collector = create_eporner_collector({
                'rate_limit_delay': 1.0  # Be nice to the API
            })
            logger.info("EPorner collector initialized")
            return True
        except ImportError as e:
            logger.error(f"Failed to import EPorner collector: {e}")
            return False
        except Exception as e:
            logger.error(f"Error initializing EPorner collector: {e}")
            return False
    
    return True

# Define minimal routes
@app.route('/')
def index():
    """Home page with minimal HTML"""
    return """
    <html>
        <head>
            <title>EPorner API Test</title>
            <style>
                body { font-family: sans-serif; margin: 40px; }
                h1 { color: #333; }
                .card { background: #f4f4f4; padding: 15px; margin: 15px 0; border-radius: 5px; }
                .endpoints { margin-top: 20px; }
                .endpoint { margin: 5px 0; }
            </style>
        </head>
        <body>
            <h1>EPorner API Test</h1>
            <div class="card">
                <p>This is a minimal application to test the EPorner API integration.</p>
                <p>Use the endpoints below to test the API.</p>
            </div>
            <div class="endpoints">
                <h2>Available Endpoints:</h2>
                <div class="endpoint"><a href="/api/eporner/search?q=nature">/api/eporner/search?q=nature</a> - Search for videos</div>
                <div class="endpoint"><a href="/api/eporner/trending">/api/eporner/trending</a> - Get trending videos</div>
                <div class="endpoint"><a href="/api/eporner/categories">/api/eporner/categories</a> - Get categories</div>
            </div>
        </body>
    </html>
    """

@app.route('/api/eporner/search')
def search_videos():
    """Search for videos on EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    # Get query parameters
    query = request.args.get('q', '')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    order = request.args.get('order', 'top-weekly')
    
    if not query:
        return jsonify({"success": False, "error": "Search query is required"}), 400
    
    # Perform search
    try:
        results = eporner_collector.search_videos(
            query=query,
            page=page,
            per_page=per_page,
            order=order
        )
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error searching videos: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/eporner/trending')
def trending_videos():
    """Get trending videos from EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    # Get query parameters
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    order = request.args.get('order', 'top-weekly')
    
    # Get trending videos
    try:
        results = eporner_collector.get_trending_videos(
            page=page,
            per_page=per_page,
            order=order
        )
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error getting trending videos: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/eporner/categories')
def get_categories():
    """Get available categories from EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    # Get categories
    try:
        results = eporner_collector.get_available_categories()
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error getting categories: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/eporner/categories/<category>')
def get_videos_by_category(category):
    """Get videos by category from EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    # Get query parameters
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    order = request.args.get('order', 'latest')
    
    # Get videos by category
    try:
        results = eporner_collector.get_videos_by_category(
            category=category,
            page=page,
            per_page=per_page,
            order=order
        )
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error getting videos by category: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/eporner/video/<video_id>')
def get_video(video_id):
    """Get video details from EPorner"""
    if not init_eporner():
        return jsonify({"success": False, "error": "EPorner collector not initialized"}), 500
    
    # Get video details
    try:
        results = eporner_collector.get_video_by_id(video_id)
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error getting video details: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "ok"})

# Start the app
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)