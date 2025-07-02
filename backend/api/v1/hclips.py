
"""
VibeStream - HClips API Routes
Routes for fetching and managing HClips content feeds
"""

import logging
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

# Import Crux framework components
from crux.collectors.hclips_collector import create_hclips_collector

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create blueprint
hclips_bp = Blueprint('hclips', __name__, url_prefix='/api/hclips')

# Initialize collector
hclips_collector = None

def init_services():
    """Initialize services if not already done"""
    global hclips_collector
    
    if hclips_collector is None:
        hclips_collector = create_hclips_collector({
            'rate_limit_delay': 2.0  # Be respectful to the API
        })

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

@hclips_bp.route('/feed/promo', methods=['GET'])
@admin_required
def get_promo_feed():
    """
    Get promotional feed from HClips
    
    Query parameters:
    - categories: Comma-separated list of categories
    - limit: Maximum number of videos (default: 500)
    - only_hd: Include only HD videos (default: true)
    """
    init_services()
    
    # Get query parameters
    categories_param = request.args.get('categories', '')
    limit = int(request.args.get('limit', 500))
    only_hd = request.args.get('only_hd', 'true').lower() == 'true'
    
    # Parse categories
    categories = None
    if categories_param:
        categories = [cat.strip() for cat in categories_param.split(',') if cat.strip()]
    
    # Get feed
    if categories:
        results = hclips_collector.get_promo_feed(
            categories=categories,
            limit=limit,
            only_hd=only_hd
        )
    else:
        results = hclips_collector.get_all_categories_feed(limit=limit)
    
    # Return results
    return jsonify(results)

@hclips_bp.route('/feed/all-categories', methods=['GET'])
@admin_required
def get_all_categories_feed():
    """
    Get feed with all available categories from HClips
    
    Query parameters:
    - limit: Maximum number of videos (default: 500)
    """
    init_services()
    
    # Get query parameters
    limit = int(request.args.get('limit', 500))
    
    # Get feed with all categories
    results = hclips_collector.get_all_categories_feed(limit=limit)
    
    # Return results
    return jsonify(results)

@hclips_bp.route('/categories', methods=['GET'])
def get_available_categories():
    """
    Get list of all available HClips categories
    """
    # Return the full list of categories
    categories = [
        "African", "Albanian", "Algerian", "Amateur", "American", "Anal", "Arab", 
        "Armenian", "Asian", "Australian", "Austrian", "Azeri", "BBW", "BDSM", 
        "Ballbusting", "Bangladeshi", "Beach", "Behind The Scenes", "Belgian", 
        "Big Ass", "Big Cock", "Big Nipples", "Big Tits", "Bisexual Male", 
        "Blonde", "Blowjob", "Bolivian", "Bondage", "Bongacams", "Bosnian", 
        "Brazilian", "British", "Brunette", "Cam4", "Cambodian", "Cameltoe", 
        "Canadian", "Car", "Casting", "Celebrity", "Changing Room", "Chaturbate", 
        "Chilean", "Chinese", "Close-up", "Colombian", "Compilation", 
        "Costa Rican", "Couple", "Cowgirl", "Creampie", "Croatian", "Cuckold", 
        "Cum In Mouth", "Cumshot", "Cunnilingus", "Czech", "Deepthroat", 
        "Device Bondage", "Doggystyle", "Domination", "Double Penetration", 
        "Ebony", "Ecuadorian", "Egyptian", "Emo Girl", "Estonian", "European", 
        "Exhibitionism", "Face Sitting", "Facial", "Female Orgasm", "Femdom", 
        "Fetish", "Fingering", "Finnish", "Fisting", "Foot Fetish", "Footjob", 
        "French", "Funny", "Gagging", "Gangbang", "Gaping", "German", "Granny", 
        "Greek", "Group Sex", "Guatemalan", "HD", "Hairy", "Handcuffs", 
        "Handjob", "Hanging", "Hardcore", "Hidden Cam", "Hogtied", "Humiliation", 
        "Indian", "Indonesian", "Interracial", "Iranian", "Irish", "Israeli", 
        "Jamaican", "Japanese", "Jewish", "Korean", "Lactating", "Latex", 
        "Latina", "Latvian", "Lebanese", "Lesbian", "Lingerie", "Lithuanian", 
        "LiveJasmin", "MILF", "Macedonian", "Malaysian", "Massage", "Masturbation", 
        "Mature", "Mistress", "Moldavian", "Moroccan", "Muscular Man", 
        "MyFreeCams", "Nigerian", "Non Nude", "Norwegian", "Nudist", 
        "Old and Young", "Outdoor", "POV", "Pakistani", "Panamanian", "Pegging", 
        "Peruvian", "Philippine", "Piercing", "Pissing", "Pregnant", "Premium", 
        "Public", "Puerto Rican", "Red Head", "Rimming", "Romanian", "Runetki", 
        "Ruscams", "Russian", "Secretary", "Selfshot", "Shaved", "Shibari Bondage", 
        "Shower", "Singaporean", "Skinny", "Slovakian", "Slovenian", "Small Tits", 
        "Smoking", "Solo Female", "South African", "Spandex", "Spanking", "Squirt", 
        "Sri Lankan", "Step Fantasy", "Stickam", "Stockings", "Straight", 
        "Strapon", "Striptease", "Submissive", "Swallow Cum", "Swingers", 
        "Swiss", "Tattoo", "Teacher", "Teens (18+)", "Thai", "Threesome", 
        "Tight Clothes", "Toys", "Transsexual Men", "Tunisian", "Turkish", 
        "Twerk", "Upskirt", "Venezuelan", "Vintage", "Voyeur", "Webcam", 
        "Whipping", "Wife", "Xlovecam"
    ]
    
    return jsonify({
        "success": True,
        "categories": categories,
        "count": len(categories)
    })

# Register the blueprint
def register_routes(app):
    """Register HClips routes with the app"""
    app.register_blueprint(hclips_bp)
    logger.info("HClips routes registered")
