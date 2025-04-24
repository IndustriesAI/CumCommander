"""
PoE AI Bot Integration - Flask API Server
This server handles the communication between the frontend and the Node.js PoE API relay.
"""

import os
import json
import logging
import subprocess
import threading
import time
import requests
from flask import Flask, request, jsonify, render_template, send_from_directory, redirect, url_for
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, static_folder='static', static_url_path='/static')
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)  # For proper URL generation behind proxies
CORS(app)  # Enable CORS for all routes

# PoE API relay configuration (Node.js server)
POE_RELAY_URL = os.environ.get('POE_RELAY_URL', 'http://localhost:5001')
NODE_SERVER_PROCESS = None
NODE_SERVER_STARTING = False

def start_node_server_thread():
    """Start the Node.js server in a separate thread"""
    global NODE_SERVER_PROCESS, NODE_SERVER_STARTING
    
    # If already starting, just return
    if NODE_SERVER_STARTING:
        return
        
    NODE_SERVER_STARTING = True
    
    def run_server():
        global NODE_SERVER_PROCESS, NODE_SERVER_STARTING
        try:
            logger.info("Starting Node.js server...")
            # Use shell=True so we can use npm command
            NODE_SERVER_PROCESS = subprocess.Popen(
                "cd server && node index.js",
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # We don't wait, just let it run asynchronously
            logger.info("Node.js server process started")
            
        except Exception as e:
            logger.error(f"Error starting Node.js server: {str(e)}")
            NODE_SERVER_PROCESS = None
        finally:
            NODE_SERVER_STARTING = False
    
    # Start the server in a separate thread
    threading.Thread(target=run_server, daemon=True).start()

def start_node_server():
    """Start the Node.js server if not already running"""
    global NODE_SERVER_PROCESS
    if NODE_SERVER_PROCESS is None or NODE_SERVER_PROCESS.poll() is not None:
        start_node_server_thread()

# Routes
@app.route('/')
def index():
    """Serve the landing page"""
    return render_template('index.html')

@app.route('/chat')
def chat():
    """Serve the chat interface page"""
    # Make sure Node.js server is running
    start_node_server()
    return render_template('chat.html')

@app.route('/personas')
def personas():
    """Redirect to chat page with personas section active"""
    return redirect(url_for('chat') + '?section=personas')

@app.route('/premium')
def premium():
    """Redirect to chat page with premium section active"""
    return redirect(url_for('chat') + '?section=premium')

@app.route('/checkout/success')
def checkout_success():
    """Handle successful Stripe checkout"""
    return render_template('checkout_success.html')

@app.route('/checkout/cancel')
def checkout_cancel():
    """Handle canceled Stripe checkout"""
    return render_template('checkout_cancel.html')

@app.route('/api/poe-chat', methods=['POST'])
def relay_poe_chat():
    """Relay chat requests to the Node.js PoE API server"""
    try:
        # Ensure Node.js server is running
        start_node_server()
        
        # Get the request data
        data = request.json
        logger.debug(f"Received chat request: {data}")
        
        # Validate required fields
        if not data or 'prompt' not in data:
            return jsonify({'success': False, 'message': 'Prompt is required'}), 400
            
        # Forward the request to the Node.js relay
        try:
            response = requests.post(f"{POE_RELAY_URL}/api/poe-chat", json=data, timeout=10)
            # Return the response from the relay
            return response.json(), response.status_code
        except requests.RequestException as e:
            logger.error(f"Error connecting to Node.js server: {str(e)}")
            # Try to restart the server
            start_node_server()
            return jsonify({'success': False, 'message': 'Connection to AI service failed, please try again'}), 503
        
    except Exception as e:
        logger.error(f"Error in relay_poe_chat: {str(e)}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/api/poe/prompts/<persona>', methods=['GET'])
def get_persona_prompts(persona):
    """Get suggested prompts for a specific persona"""
    try:
        # Ensure Node.js server is running
        start_node_server()
        
        # Forward the request to the Node.js relay
        try:
            response = requests.get(f"{POE_RELAY_URL}/api/poe/prompts/{persona}", timeout=10)
            # Return the response from the relay
            return response.json(), response.status_code
        except requests.RequestException as e:
            logger.error(f"Error connecting to Node.js server: {str(e)}")
            # Try to restart the server
            start_node_server()
            return jsonify({'success': False, 'message': 'Connection to AI service failed, please try again'}), 503
        
    except Exception as e:
        logger.error(f"Error in get_persona_prompts: {str(e)}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/api/payment/create-checkout-session', methods=['POST'])
def create_checkout_session():
    """Create a Stripe checkout session for premium subscription"""
    try:
        # Ensure Node.js server is running
        start_node_server()
        
        # Forward the request to the Node.js relay
        try:
            response = requests.post(
                f"{POE_RELAY_URL}/api/payment/create-checkout-session", 
                json=request.json,
                timeout=10
            )
            # Return the response from the relay
            return response.json(), response.status_code
        except requests.RequestException as e:
            logger.error(f"Error connecting to Node.js server: {str(e)}")
            return jsonify({'success': False, 'message': 'Payment service unavailable, please try again'}), 503
        
    except Exception as e:
        logger.error(f"Error in create_checkout_session: {str(e)}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/api/payment/subscription-success', methods=['GET'])
def subscription_success():
    """Handle successful Stripe subscription"""
    session_id = request.args.get('session_id')
    user_id = request.args.get('user_id')
    
    if not session_id or not user_id:
        return jsonify({'success': False, 'message': 'Missing parameters'}), 400
    
    try:
        # Forward the request to the Node.js relay
        response = requests.get(
            f"{POE_RELAY_URL}/api/payment/subscription-success?session_id={session_id}&user_id={user_id}",
            timeout=10
        )
        
        # Return the response from the relay
        return response.json(), response.status_code
    except Exception as e:
        logger.error(f"Error in subscription_success: {str(e)}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    node_status = "up" if NODE_SERVER_PROCESS and NODE_SERVER_PROCESS.poll() is None else "down"
    return jsonify({
        'status': 'ok',
        'node_server': node_status,
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
    })

@app.route('/static/css/styles.css')
def serve_css():
    """Serve CSS files"""
    return send_from_directory('static/css', 'styles.css')

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    return render_template('error.html', code=404, message="Page Not Found"), 404

@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return render_template('error.html', code=500, message="Internal Server Error"), 500

def create_static_dirs():
    """Create static directories if they don't exist"""
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('static/img', exist_ok=True)
    
    # Create a basic CSS file if it doesn't exist
    if not os.path.exists('static/css/styles.css'):
        with open('static/css/styles.css', 'w') as f:
            f.write('''
/* Base styles */
body {
    font-family: 'Inter', 'Segoe UI', sans-serif;
    line-height: 1.6;
    margin: 0;
    padding: 0;
}
            ''')

if __name__ == '__main__':
    # Create necessary directories and files
    create_static_dirs()
    os.makedirs('templates', exist_ok=True)
    
    # Start the Node.js server
    threading.Thread(target=start_node_server, daemon=True).start()
    
    # Run the server
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)