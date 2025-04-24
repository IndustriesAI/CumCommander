"""
VibeStream - Monetization Routes
"""
import os
import json
import logging
from datetime import datetime
from flask import Blueprint, jsonify, request, render_template, redirect, url_for, flash, abort
from sqlalchemy.orm import joinedload

# Import utilities and models
try:
    from models.monetization_tracking import (
        MonetizationPlatform, MonetizationLink, MonetizationCampaign,
        GeoTarget, LinkClick, Conversion, RevenueReport, MonetizationSetting
    )
    from utils.monetization_tracking import (
        generate_tracking_id, build_affiliate_url, parse_geo_targeting,
        match_geo_target, calculate_revenue_metrics, extract_device_info
    )
    from app import db
except ImportError:
    # Mock imports for development
    logging.warning("Unable to import monetization models. Using mock objects.")
    class MockDB:
        def session(self):
            class MockSession:
                def add(self, obj): pass
                def commit(self): pass
                def query(self, *args): return self
                def filter(self, *args): return self
                def filter_by(self, **kwargs): return self
                def options(self, *args): return self
                def order_by(self, *args): return self
                def all(self): return []
                def first(self): return None
                def one_or_none(self): return None
            return MockSession()
    db = MockDB()
    
    # Mock model classes
    class BaseModel:
        id = None
        
    class MonetizationPlatform(BaseModel): pass
    class MonetizationLink(BaseModel): pass
    class MonetizationCampaign(BaseModel): pass
    class GeoTarget(BaseModel): pass
    class LinkClick(BaseModel): pass
    class Conversion(BaseModel): pass
    class RevenueReport(BaseModel): pass
    class MonetizationSetting(BaseModel): pass
    
    # Mock utility functions
    def generate_tracking_id(*args, **kwargs): return "mock_tracking_id"
    def build_affiliate_url(*args, **kwargs): return "https://example.com/mock-affiliate-url"
    def parse_geo_targeting(*args, **kwargs): return []
    def match_geo_target(*args, **kwargs): return None
    def calculate_revenue_metrics(*args, **kwargs): return {"ctr": 0, "cvr": 0, "epc": 0, "ecpm": 0}
    def extract_device_info(*args, **kwargs): return {"device_type": "desktop", "browser": "chrome", "os": "windows"}

# Set up logger
logger = logging.getLogger(__name__)

# Create Blueprint
monetization = Blueprint('monetization', __name__, url_prefix='/monetization')

# Routes

@monetization.route('/')
def index():
    """Dashboard for monetization overview"""
    # Get monetization platforms
    platforms = db.session.query(MonetizationPlatform).filter_by(is_active=True).all()
    
    # Get recent links
    recent_links = db.session.query(MonetizationLink).order_by(
        MonetizationLink.created_at.desc()
    ).limit(10).all()
    
    # Get revenue summary
    revenue_summary = db.session.query(RevenueReport).order_by(
        RevenueReport.report_date.desc()
    ).limit(30).all()
    
    return render_template(
        'monetization/index.html',
        title="Monetization Dashboard",
        platforms=platforms,
        recent_links=recent_links,
        revenue_summary=revenue_summary
    )

@monetization.route('/platforms')
def list_platforms():
    """List monetization platforms"""
    platforms = db.session.query(MonetizationPlatform).all()
    return render_template(
        'monetization/platforms.html',
        title="Monetization Platforms",
        platforms=platforms
    )

@monetization.route('/links')
def list_links():
    """List monetization links"""
    links = db.session.query(MonetizationLink).options(
        joinedload(MonetizationLink.platform),
        joinedload(MonetizationLink.video)
    ).order_by(MonetizationLink.created_at.desc()).all()
    
    return render_template(
        'monetization/links.html',
        title="Monetization Links",
        links=links
    )

@monetization.route('/campaigns')
def list_campaigns():
    """List monetization campaigns"""
    campaigns = db.session.query(MonetizationCampaign).options(
        joinedload(MonetizationCampaign.platform)
    ).order_by(MonetizationCampaign.created_at.desc()).all()
    
    return render_template(
        'monetization/campaigns.html',
        title="Monetization Campaigns",
        campaigns=campaigns
    )

@monetization.route('/reports')
def list_reports():
    """List revenue reports"""
    reports = db.session.query(RevenueReport).options(
        joinedload(RevenueReport.platform),
        joinedload(RevenueReport.campaign)
    ).order_by(RevenueReport.report_date.desc()).all()
    
    return render_template(
        'monetization/reports.html',
        title="Revenue Reports",
        reports=reports
    )

@monetization.route('/settings')
def settings():
    """Monetization settings"""
    settings = db.session.query(MonetizationSetting).all()
    return render_template(
        'monetization/settings.html',
        title="Monetization Settings",
        settings=settings
    )

# API Routes

@monetization.route('/api/tracking/<public_id>')
def track_link(public_id):
    """Track a link click"""
    try:
        # Find the link
        link = db.session.query(MonetizationLink).filter_by(
            public_id=public_id, 
            is_active=True
        ).first()
        
        if not link:
            return jsonify({"error": "Link not found"}), 404
        
        # Create click record
        click = LinkClick(
            link_id=link.id,
            session_id=request.args.get('sid'),
            user_id=request.args.get('uid'),
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string,
            referer=request.referrer
        )
        
        # Add device info
        device_info = extract_device_info(request.user_agent.string)
        click.device_type = device_info['device_type']
        click.browser = device_info['browser']
        click.os = device_info['os']
        
        # Add geo info if available
        if 'X-Geo-Country' in request.headers:
            click.country_code = request.headers.get('X-Geo-Country')
            click.region = request.headers.get('X-Geo-Region', '')
            click.city = request.headers.get('X-Geo-City', '')
        
        db.session.add(click)
        db.session.commit()
        
        # Redirect to the actual URL
        return redirect(link.url)
        
    except Exception as e:
        logger.error(f"Error tracking link: {e}")
        return jsonify({"error": "Unable to process tracking"}), 500

@monetization.route('/api/links', methods=['POST'])
def create_link():
    """Create a new monetization link"""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        # Validate required fields
        required_fields = ['video_id', 'platform_id', 'url']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
                
        # Generate tracking ID
        tracking_id = generate_tracking_id(
            data['video_id'], 
            data['platform_id'],
            data.get('user_id')
        )
        
        # Build the complete URL with tracking
        url = build_affiliate_url(
            data['url'],
            tracking_id,
            data.get('affiliate_id', 'default'),
            {
                'utm_source': data.get('utm_source', 'vibestream'),
                'utm_medium': data.get('utm_medium', 'affiliate'),
                'utm_campaign': data.get('utm_campaign', 'video'),
                'utm_content': data.get('utm_content', str(data['video_id']))
            }
        )
        
        # Create the link
        link = MonetizationLink(
            video_id=data['video_id'],
            platform_id=data['platform_id'],
            affiliate_id=data.get('affiliate_id'),
            campaign_id=data.get('campaign_id'),
            url=url,
            short_url=data.get('short_url'),
            utm_source=data.get('utm_source', 'vibestream'),
            utm_medium=data.get('utm_medium', 'affiliate'),
            utm_campaign=data.get('utm_campaign', 'video'),
            utm_content=data.get('utm_content', str(data['video_id'])),
            is_active=True
        )
        
        db.session.add(link)
        db.session.commit()
        
        return jsonify({
            "id": link.id,
            "public_id": str(link.public_id),
            "url": link.url,
            "short_url": link.short_url,
            "tracking_url": url_for('monetization.track_link', public_id=link.public_id, _external=True)
        }), 201
        
    except Exception as e:
        logger.error(f"Error creating monetization link: {e}")
        return jsonify({"error": "Unable to create link"}), 500

@monetization.route('/api/campaigns', methods=['POST'])
def create_campaign():
    """Create a new monetization campaign"""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        # Validate required fields
        required_fields = ['name', 'platform_id']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
                
        # Create the campaign
        campaign = MonetizationCampaign(
            name=data['name'],
            platform_id=data['platform_id'],
            description=data.get('description', ''),
            start_date=data.get('start_date'),
            end_date=data.get('end_date'),
            budget=data.get('budget'),
            target_cpc=data.get('target_cpc'),
            target_cpa=data.get('target_cpa'),
            is_active=data.get('is_active', True),
            settings=data.get('settings', {})
        )
        
        db.session.add(campaign)
        db.session.commit()
        
        # Add geo targets if provided
        if 'geo_targets' in data and isinstance(data['geo_targets'], list):
            for geo_data in data['geo_targets']:
                geo_target = GeoTarget(
                    campaign_id=campaign.id,
                    country_code=geo_data.get('country_code', ''),
                    region=geo_data.get('region', ''),
                    city=geo_data.get('city', ''),
                    postal_code=geo_data.get('postal_code', ''),
                    priority=geo_data.get('priority', 0)
                )
                db.session.add(geo_target)
            db.session.commit()
        
        return jsonify({
            "id": campaign.id,
            "name": campaign.name
        }), 201
        
    except Exception as e:
        logger.error(f"Error creating monetization campaign: {e}")
        return jsonify({"error": "Unable to create campaign"}), 500

@monetization.route('/api/conversions', methods=['POST'])
def record_conversion():
    """Record a conversion"""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        # Validate required fields
        required_fields = ['link_id', 'transaction_id', 'amount']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
                
        # Check if conversion already exists
        existing = db.session.query(Conversion).filter_by(
            transaction_id=data['transaction_id']
        ).first()
        
        if existing:
            return jsonify({
                "error": "Conversion already recorded", 
                "id": existing.id
            }), 409
                
        # Create the conversion
        conversion = Conversion(
            link_id=data['link_id'],
            transaction_id=data['transaction_id'],
            user_id=data.get('user_id'),
            session_id=data.get('session_id'),
            amount=data['amount'],
            commission=data.get('commission'),
            currency=data.get('currency', 'USD'),
            status=data.get('status', 'pending'),
            event_metadata=data.get('metadata', {}),
            timestamp=data.get('timestamp', datetime.utcnow())
        )
        
        db.session.add(conversion)
        db.session.commit()
        
        return jsonify({
            "id": conversion.id,
            "transaction_id": conversion.transaction_id,
            "status": conversion.status
        }), 201
        
    except Exception as e:
        logger.error(f"Error recording conversion: {e}")
        return jsonify({"error": "Unable to record conversion"}), 500

@monetization.route('/api/revenue', methods=['GET'])
def get_revenue_metrics():
    """Get revenue metrics"""
    try:
        # Get date range
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        platform_id = request.args.get('platform_id')
        campaign_id = request.args.get('campaign_id')
        
        # Build query
        query = db.session.query(RevenueReport)
        
        # Apply filters
        if start_date:
            query = query.filter(RevenueReport.report_date >= start_date)
        if end_date:
            query = query.filter(RevenueReport.report_date <= end_date)
        if platform_id:
            query = query.filter(RevenueReport.platform_id == platform_id)
        if campaign_id:
            query = query.filter(RevenueReport.campaign_id == campaign_id)
            
        # Get reports
        reports = query.order_by(RevenueReport.report_date).all()
        
        # Format response
        result = {
            "reports": [],
            "totals": {
                "impressions": 0,
                "clicks": 0,
                "conversions": 0,
                "revenue": 0,
                "costs": 0,
                "profit": 0
            }
        }
        
        for report in reports:
            result["reports"].append({
                "id": report.id,
                "report_date": report.report_date.isoformat(),
                "platform_id": report.platform_id,
                "campaign_id": report.campaign_id,
                "impressions": report.impressions,
                "clicks": report.clicks,
                "conversions": report.conversions,
                "revenue": report.revenue,
                "costs": report.costs,
                "profit": report.profit,
                "ctr": report.ctr,
                "cvr": report.cvr,
                "epc": report.epc
            })
            
            # Update totals
            result["totals"]["impressions"] += report.impressions
            result["totals"]["clicks"] += report.clicks
            result["totals"]["conversions"] += report.conversions
            result["totals"]["revenue"] += report.revenue
            result["totals"]["costs"] += report.costs
            result["totals"]["profit"] += report.profit
        
        # Calculate overall metrics
        metrics = calculate_revenue_metrics(
            result["totals"]["impressions"],
            result["totals"]["clicks"],
            result["totals"]["conversions"],
            result["totals"]["revenue"]
        )
        
        result["totals"].update(metrics)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error getting revenue metrics: {e}")
        return jsonify({"error": "Unable to get revenue metrics"}), 500

@monetization.route('/api/preview', methods=['POST'])
def preview_monetization():
    """Generate a monetization preview for a video"""
    try:
        # Import the monetization preview utility
        from utils.monetization_preview import generate_monetization_preview, generate_chart_data
        
        # Get request data
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
            
        # Validate required fields
        required_fields = ['video_id', 'views', 'duration']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
                
        # Extract parameters
        video_id = data['video_id']
        views = int(data['views'])
        duration = int(data['duration'])
        category_id = data.get('category_id')
        platforms = data.get('platforms', ['streamtape', 'amazon', 'doodstream', 'adsense'])
        country_distribution = data.get('country_distribution')
        
        # Generate monetization preview
        preview = generate_monetization_preview(
            video_id=video_id,
            views=views,
            duration_seconds=duration,
            category_id=category_id,
            country_distribution=country_distribution,
            platforms=platforms
        )
        
        # Generate chart data
        chart_data = generate_chart_data(preview)
        
        # Add chart data to the response
        preview['chart_data'] = chart_data
        
        return jsonify(preview)
        
    except Exception as e:
        logger.error(f"Error generating monetization preview: {e}")
        return jsonify({"error": "Unable to generate monetization preview"}), 500
        
@monetization.route('/preview/<int:video_id>')
def monetization_preview_page(video_id):
    """Monetization preview page for a specific video"""
    try:
        # Get the video
        video = db.session.query(Video).filter_by(id=video_id).first()
        if not video:
            flash("Video not found", "error")
            return redirect(url_for('monetization.index'))
            
        # Get monetization platforms
        platforms = db.session.query(MonetizationPlatform).filter_by(is_active=True).all()
        
        return render_template(
            'monetization/preview.html',
            title="Monetization Preview",
            video=video,
            platforms=platforms
        )
        
    except Exception as e:
        logger.error(f"Error loading monetization preview page: {e}")
        flash("Error loading monetization preview", "error")
        return redirect(url_for('monetization.index'))