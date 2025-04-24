"""
Lightweight Flask application for development and testing.
This version strips out complex dependencies for faster startup.
"""
import os
import logging
from flask import Flask, jsonify, request, Blueprint
from flask_login import LoginManager, current_user

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")
logger.info("VibeStream lightweight application started")

# Create Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "vibestream_secret_key")

# Initialize login manager with a simplified implementation
login_manager = LoginManager()
login_manager.init_app(app)

# Mock user class for development
class User:
    def __init__(self, id, username, email, is_admin=False):
        self.id = id
        self.username = username
        self.email = email
        self.is_admin = is_admin
        self.is_authenticated = True
        self.is_active = True
        self.is_anonymous = False
    
    def get_id(self):
        return str(self.id)

# Mock user loader
@login_manager.user_loader
def load_user(user_id):
    # For development, return a mock admin user
    if user_id == "1":
        return User(1, "admin", "admin@vibestream.io", is_admin=True)
    return None

# Simplified login_required decorator
def login_required(f):
    def decorated(*args, **kwargs):
        # For development, always allow access
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return decorated

# Simplified admin_required decorator
def admin_required(f):
    def decorated(*args, **kwargs):
        # For development, always allow access
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return decorated

# Create marketing blueprint
marketing_bp = Blueprint('marketing', __name__, url_prefix='/marketing')

# -----------------------------
# Marketing API Implementations
# -----------------------------

@marketing_bp.route('/social/platforms', methods=['GET'])
@admin_required
def get_social_platforms():
    """Get available social media platforms"""
    # Mock response for development
    return jsonify({
        "success": True,
        "platforms": ["twitter", "facebook"],
        "count": 2
    })

@marketing_bp.route('/social/post', methods=['POST'])
@admin_required
def create_social_post():
    """Create a social media post"""
    data = request.json or {}
    
    return jsonify({
        "success": True,
        "message": "Post created (development mode)",
        "post": data
    })

@marketing_bp.route('/social/schedule', methods=['POST'])
@admin_required
def schedule_social_post():
    """Schedule a social media post"""
    data = request.json or {}
    
    return jsonify({
        "success": True,
        "message": "Post scheduled (development mode)",
        "post": data
    })

@marketing_bp.route('/email/status', methods=['GET'])
@admin_required
def get_email_status():
    """Get email marketing configuration status"""
    return jsonify({
        "success": True,
        "configured": False,
        "provider": "SendGrid",
        "message": "Email marketing is simulated in development mode"
    })

@marketing_bp.route('/email/templates', methods=['GET'])
@admin_required
def get_email_templates():
    """Get available email templates"""
    # Mock templates
    templates = [
        {
            "template_id": "welcome_template",
            "subject": "Welcome to VibeStream",
            "name": "Welcome Email",
            "description": "Sent to new subscribers",
            "has_html": True,
            "has_text": True
        },
        {
            "template_id": "video_notification",
            "subject": "New Video: {{video_title}}",
            "name": "New Video Notification",
            "description": "Notifies subscribers about new videos",
            "has_html": True,
            "has_text": False
        }
    ]
    
    return jsonify({
        "success": True,
        "templates": templates,
        "count": len(templates)
    })

@marketing_bp.route('/email/campaigns', methods=['GET'])
@admin_required
def get_email_campaigns():
    """Get available email campaigns"""
    # Mock campaigns
    campaigns = [
        {
            "campaign_id": "welcome_campaign",
            "name": "Welcome Series",
            "description": "Onboarding sequence for new subscribers",
            "steps": [
                {
                    "name": "Welcome Email",
                    "template": {"template_id": "welcome_template"},
                    "delay_days": 0
                },
                {
                    "name": "Follow-up Email",
                    "template": {"template_id": "followup_template"},
                    "delay_days": 3
                }
            ],
            "step_count": 2
        }
    ]
    
    return jsonify({
        "success": True,
        "campaigns": campaigns,
        "count": len(campaigns)
    })

# Register the marketing blueprint
app.register_blueprint(marketing_bp)
logger.info("Marketing routes registered with lightweight app")

# Routes
@app.route('/')
def index():
    return """
    <html>
        <head>
            <title>VibeStream - Video Content Platform</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 0; padding: 20px; line-height: 1.6; }
                h1 { color: #2c3e50; }
                .container { max-width: 1200px; margin: 0 auto; }
                .info { background: #f8f9fa; border-left: 4px solid #007bff; padding: 15px; margin: 20px 0; }
                .feature { background: #e9ecef; padding: 15px; margin: 10px 0; border-radius: 5px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Welcome to VibeStream Platform</h1>
                <div class="info">
                    <p>This is a lightweight version of the VibeStream platform for development and testing.</p>
                    <p>The application is running successfully!</p>
                </div>
                
                <h2>Core Features:</h2>
                <div class="feature">
                    <h3>Video Content Management</h3>
                    <p>Upload, organize, and monetize video content from multiple sources</p>
                </div>
                <div class="feature">
                    <h3>Social Media Integration</h3>
                    <p>Automatically share content across Twitter, Facebook, and other platforms</p>
                </div>
                <div class="feature">
                    <h3>Email Marketing Campaigns</h3>
                    <p>Create drip campaigns and engagement strategies</p>
                </div>
                <div class="feature">
                    <h3>Containerized Deployment</h3>
                    <p>Kubernetes-ready deployment for cloud environments</p>
                </div>
            </div>
        </body>
    </html>
    """

@app.route('/api/version')
def api_version():
    return jsonify({
        "name": "VibeStream",
        "version": "0.8.0",
        "status": "development",
        "services": [
            "video_management",
            "social_media",
            "email_marketing",
            "containerization"
        ]
    })

@app.route('/health')
def health_check():
    return jsonify({"status": "ok"})

@app.route('/api/services')
def list_services():
    """List available API services"""
    return jsonify({
        "success": True,
        "services": {
            "video": "/api/videos",
            "marketing": {
                "social": "/marketing/social",
                "email": "/marketing/email"
            },
            "auth": "/api/auth",
            "admin": "/api/admin"
        }
    })

# Start the app
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)