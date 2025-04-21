import logging
import json
from datetime import datetime
from flask import Blueprint, request, jsonify, redirect, abort, current_app, render_template
from flask_login import login_required, current_user
from app import db
from models import (
    Video, MonetizationLink, VideoMonetization, 
    Conversion, GeoTargeting, Setting
)
from utils import get_client_ip, get_country_from_ip

logger = logging.getLogger(__name__)

monetization_bp = Blueprint('monetization', __name__, url_prefix='/monetization')

@monetization_bp.route('/redirect/<string:tracking_id>')
def redirect_link(tracking_id):
    """Process monetized link redirect with conversion tracking"""
    # Get parameters
    link_id = request.args.get('lid')
    video_id = request.args.get('vid')
    campaign = request.args.get('c')
    
    if not link_id:
        abort(404)
        
    # Find the monetization link
    link = MonetizationLink.query.filter_by(id=link_id, is_active=True).first()
    if not link:
        abort(404)
    
    # Get client information
    ip_address = get_client_ip()
    user_agent = request.headers.get('User-Agent', '')
    referrer = request.headers.get('Referer', '')
    country_code = get_country_from_ip(ip_address)
    
    # Record click conversion
    conversion = Conversion(
        tracking_id=tracking_id,
        link_id=link.id,
        video_id=video_id,
        ip_address=ip_address,
        user_agent=user_agent[:255],  # Limit to field size
        referrer=referrer[:511],  # Limit to field size
        country_code=country_code,
        campaign=campaign,
        event_type='click'
    )
    db.session.add(conversion)
    db.session.commit()
    
    # Generate redirect URL
    redirect_url = link.get_redirect_url(
        source_video_id=video_id,
        campaign=campaign
    )
    
    return redirect(redirect_url)

@monetization_bp.route('/link/<int:link_id>/stats')
@login_required
def link_stats(link_id):
    """Get statistics for a specific monetization link"""
    if not current_user.is_admin:
        abort(403)
        
    link = MonetizationLink.query.get_or_404(link_id)
    
    # Get date range from query parameters
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # Default to last 30 days
    if not start_date:
        start_date = datetime.utcnow().replace(
            hour=0, minute=0, second=0, microsecond=0
        ).strftime('%Y-%m-%d')
        
    if not end_date:
        end_date = datetime.utcnow().replace(
            hour=23, minute=59, second=59, microsecond=999999
        ).strftime('%Y-%m-%d')
    
    # Parse dates
    try:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d').replace(
            hour=23, minute=59, second=59, microsecond=999999
        )
    except ValueError:
        return jsonify({
            'error': 'Invalid date format. Use YYYY-MM-DD'
        }), 400
    
    # Query conversions
    clicks = Conversion.query.filter(
        Conversion.link_id == link_id,
        Conversion.event_type == 'click',
        Conversion.created_at.between(start, end)
    ).count()
    
    conversions = Conversion.query.filter(
        Conversion.link_id == link_id,
        Conversion.event_type == 'conversion',
        Conversion.created_at.between(start, end)
    ).count()
    
    # Get country breakdown
    country_stats = db.session.query(
        Conversion.country_code, 
        db.func.count(Conversion.id)
    ).filter(
        Conversion.link_id == link_id,
        Conversion.event_type == 'click',
        Conversion.created_at.between(start, end)
    ).group_by(
        Conversion.country_code
    ).all()
    
    countries = {code: count for code, count in country_stats}
    
    # Get campaign breakdown
    campaign_stats = db.session.query(
        Conversion.campaign, 
        db.func.count(Conversion.id)
    ).filter(
        Conversion.link_id == link_id,
        Conversion.event_type == 'click',
        Conversion.created_at.between(start, end),
        Conversion.campaign != None
    ).group_by(
        Conversion.campaign
    ).all()
    
    campaigns = {campaign: count for campaign, count in campaign_stats}
    
    # Calculate CTR (if conversions are tracked)
    ctr = 0
    if clicks > 0 and conversions > 0:
        ctr = (conversions / clicks) * 100
    
    return jsonify({
        'link': {
            'id': link.id,
            'name': link.name,
            'url': link.base_url
        },
        'stats': {
            'clicks': clicks,
            'conversions': conversions,
            'ctr': round(ctr, 2),
            'countries': countries,
            'campaigns': campaigns
        },
        'date_range': {
            'start': start_date,
            'end': end_date
        }
    })

@monetization_bp.route('/api/links', methods=['GET'])
@login_required
def get_monetization_links():
    """Get all monetization links"""
    if not current_user.is_admin:
        abort(403)
        
    links = MonetizationLink.query.all()
    result = []
    
    for link in links:
        result.append({
            'id': link.id,
            'name': link.name,
            'base_url': link.base_url,
            'affiliate_id': link.affiliate_id,
            'is_active': link.is_active,
            'created_at': link.created_at.isoformat()
        })
        
    return jsonify({
        'links': result
    })

@monetization_bp.route('/api/links', methods=['POST'])
@login_required
def create_monetization_link():
    """Create a new monetization link"""
    if not current_user.is_admin:
        abort(403)
        
    data = request.json
    
    if not data or not data.get('name') or not data.get('base_url'):
        return jsonify({
            'error': 'Missing required fields: name, base_url'
        }), 400
        
    # Create new link
    link = MonetizationLink(
        name=data.get('name'),
        base_url=data.get('base_url'),
        affiliate_id=data.get('affiliate_id', ''),
        is_active=data.get('is_active', True)
    )
    
    # Set tracking parameters if provided
    if 'tracking_params' in data and isinstance(data['tracking_params'], dict):
        link.set_tracking_params(data['tracking_params'])
    
    db.session.add(link)
    db.session.commit()
    
    return jsonify({
        'id': link.id,
        'name': link.name,
        'base_url': link.base_url,
        'affiliate_id': link.affiliate_id,
        'is_active': link.is_active,
        'created_at': link.created_at.isoformat()
    }), 201

@monetization_bp.route('/api/links/<int:link_id>', methods=['PUT'])
@login_required
def update_monetization_link(link_id):
    """Update an existing monetization link"""
    if not current_user.is_admin:
        abort(403)
        
    link = MonetizationLink.query.get_or_404(link_id)
    data = request.json
    
    if not data:
        return jsonify({
            'error': 'No data provided'
        }), 400
        
    # Update fields
    if 'name' in data:
        link.name = data['name']
    if 'base_url' in data:
        link.base_url = data['base_url']
    if 'affiliate_id' in data:
        link.affiliate_id = data['affiliate_id']
    if 'is_active' in data:
        link.is_active = data['is_active']
    if 'tracking_params' in data and isinstance(data['tracking_params'], dict):
        link.set_tracking_params(data['tracking_params'])
    
    db.session.commit()
    
    return jsonify({
        'id': link.id,
        'name': link.name,
        'base_url': link.base_url,
        'affiliate_id': link.affiliate_id,
        'is_active': link.is_active,
        'tracking_params': link.get_tracking_params(),
        'updated_at': link.updated_at.isoformat()
    })

@monetization_bp.route('/api/links/<int:link_id>', methods=['DELETE'])
@login_required
def delete_monetization_link(link_id):
    """Delete a monetization link"""
    if not current_user.is_admin:
        abort(403)
        
    link = MonetizationLink.query.get_or_404(link_id)
    
    # Check if link is in use
    video_monetizations = VideoMonetization.query.filter(
        (VideoMonetization.primary_link_id == link_id) |
        (VideoMonetization.secondary_link_id == link_id)
    ).count()
    
    if video_monetizations > 0:
        return jsonify({
            'error': 'Cannot delete link that is in use by videos',
            'count': video_monetizations
        }), 400
    
    db.session.delete(link)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Link "{link.name}" deleted successfully'
    })

@monetization_bp.route('/api/video/<int:video_id>/monetization', methods=['GET'])
@login_required
def get_video_monetization(video_id):
    """Get monetization settings for a video"""
    if not current_user.is_admin:
        abort(403)
        
    video = Video.query.get_or_404(video_id)
    monetization = VideoMonetization.query.filter_by(video_id=video_id).first()
    
    if not monetization:
        # Return default settings based on global configuration
        return jsonify({
            'video_id': video_id,
            'monetization_type': 'default',
            'ad_frequency': 30,
            'primary_link_id': None,
            'secondary_link_id': None,
            'is_active': True
        })
    
    return jsonify({
        'id': monetization.id,
        'video_id': monetization.video_id,
        'monetization_type': monetization.monetization_type,
        'ad_frequency': monetization.ad_frequency,
        'primary_link_id': monetization.primary_link_id,
        'secondary_link_id': monetization.secondary_link_id,
        'is_active': monetization.is_active,
        'updated_at': monetization.updated_at.isoformat()
    })

@monetization_bp.route('/api/video/<int:video_id>/monetization', methods=['POST', 'PUT'])
@login_required
def set_video_monetization(video_id):
    """Set monetization settings for a video"""
    if not current_user.is_admin:
        abort(403)
        
    video = Video.query.get_or_404(video_id)
    data = request.json
    
    if not data:
        return jsonify({
            'error': 'No data provided'
        }), 400
    
    # Find existing monetization or create new one
    monetization = VideoMonetization.query.filter_by(video_id=video_id).first()
    if not monetization:
        monetization = VideoMonetization(video_id=video_id)
        db.session.add(monetization)
    
    # Update fields
    if 'monetization_type' in data:
        monetization.monetization_type = data['monetization_type']
    if 'ad_frequency' in data:
        monetization.ad_frequency = data['ad_frequency']
    if 'primary_link_id' in data:
        monetization.primary_link_id = data['primary_link_id']
    if 'secondary_link_id' in data:
        monetization.secondary_link_id = data['secondary_link_id']
    if 'is_active' in data:
        monetization.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'id': monetization.id,
        'video_id': monetization.video_id,
        'monetization_type': monetization.monetization_type,
        'ad_frequency': monetization.ad_frequency,
        'primary_link_id': monetization.primary_link_id,
        'secondary_link_id': monetization.secondary_link_id,
        'is_active': monetization.is_active,
        'updated_at': monetization.updated_at.isoformat()
    })

@monetization_bp.route('/api/geo-targeting', methods=['GET'])
@login_required
def get_geo_targeting_rules():
    """Get geographic targeting rules"""
    if not current_user.is_admin:
        abort(403)
        
    rules = GeoTargeting.query.all()
    result = []
    
    for rule in rules:
        result.append({
            'id': rule.id,
            'country_code': rule.country_code,
            'link_id': rule.link_id,
            'link_name': rule.link.name if rule.link else None,
            'priority': rule.priority,
            'is_active': rule.is_active
        })
        
    return jsonify({
        'rules': result
    })

@monetization_bp.route('/api/geo-targeting', methods=['POST'])
@login_required
def create_geo_targeting_rule():
    """Create a new geographic targeting rule"""
    if not current_user.is_admin:
        abort(403)
        
    data = request.json
    
    if not data or not data.get('country_code') or not data.get('link_id'):
        return jsonify({
            'error': 'Missing required fields: country_code, link_id'
        }), 400
    
    # Validate country code (2-letter code)
    country_code = data.get('country_code').upper()
    if len(country_code) != 2:
        return jsonify({
            'error': 'Country code must be a 2-letter ISO code'
        }), 400
    
    # Check if link exists
    link = MonetizationLink.query.get(data.get('link_id'))
    if not link:
        return jsonify({
            'error': 'Monetization link not found'
        }), 404
    
    # Create new rule
    rule = GeoTargeting(
        country_code=country_code,
        link_id=link.id,
        priority=data.get('priority', 0),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(rule)
    db.session.commit()
    
    return jsonify({
        'id': rule.id,
        'country_code': rule.country_code,
        'link_id': rule.link_id,
        'link_name': link.name,
        'priority': rule.priority,
        'is_active': rule.is_active
    }), 201

@monetization_bp.route('/api/geo-targeting/<int:rule_id>', methods=['PUT'])
@login_required
def update_geo_targeting_rule(rule_id):
    """Update a geographic targeting rule"""
    if not current_user.is_admin:
        abort(403)
        
    rule = GeoTargeting.query.get_or_404(rule_id)
    data = request.json
    
    if not data:
        return jsonify({
            'error': 'No data provided'
        }), 400
    
    # Update fields
    if 'country_code' in data:
        country_code = data['country_code'].upper()
        if len(country_code) != 2:
            return jsonify({
                'error': 'Country code must be a 2-letter ISO code'
            }), 400
        rule.country_code = country_code
        
    if 'link_id' in data:
        link = MonetizationLink.query.get(data['link_id'])
        if not link:
            return jsonify({
                'error': 'Monetization link not found'
            }), 404
        rule.link_id = link.id
        
    if 'priority' in data:
        rule.priority = data['priority']
        
    if 'is_active' in data:
        rule.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'id': rule.id,
        'country_code': rule.country_code,
        'link_id': rule.link_id,
        'link_name': rule.link.name,
        'priority': rule.priority,
        'is_active': rule.is_active
    })

@monetization_bp.route('/api/geo-targeting/<int:rule_id>', methods=['DELETE'])
@login_required
def delete_geo_targeting_rule(rule_id):
    """Delete a geographic targeting rule"""
    if not current_user.is_admin:
        abort(403)
        
    rule = GeoTargeting.query.get_or_404(rule_id)
    
    db.session.delete(rule)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Geographic targeting rule for {rule.country_code} deleted successfully'
    })

@monetization_bp.route('/callback/<string:tracking_id>', methods=['GET', 'POST'])
def conversion_callback(tracking_id):
    """Process conversion callback from affiliates"""
    # Find the click event for this tracking ID
    click = Conversion.query.filter_by(
        tracking_id=tracking_id,
        event_type='click'
    ).first()
    
    if not click:
        return jsonify({
            'status': 'error',
            'message': 'Invalid tracking ID'
        }), 404
    
    # Create a conversion entry
    conversion = Conversion(
        tracking_id=tracking_id,
        link_id=click.link_id,
        video_id=click.video_id,
        ip_address=get_client_ip(),
        user_agent=request.headers.get('User-Agent', '')[:255],
        referrer=request.headers.get('Referer', '')[:511],
        country_code=click.country_code,
        campaign=click.campaign,
        event_type='conversion'
    )
    
    db.session.add(conversion)
    db.session.commit()
    
    # Return a transparent 1x1 pixel for tracking
    if request.args.get('format') == 'pixel':
        return current_app.send_static_file('pixel.gif')
    
    return jsonify({
        'status': 'success',
        'message': 'Conversion recorded'
    })

# Admin dashboard routes for monetization
@monetization_bp.route('/admin/monetization')
@login_required
def admin_monetization():
    """Admin monetization dashboard"""
    if not current_user.is_admin:
        abort(403)
    
    # Get monetization links
    links = MonetizationLink.query.all()
    
    # Get geo-targeting rules
    geo_rules = GeoTargeting.query.all()
    
    # Get monetization settings
    settings = {
        'monetization_enabled': Setting.get('monetization_enabled', 'true'),
        'monetization_type': Setting.get('monetization_type', 'both'),
        'ad_refresh_rate': Setting.get('ad_refresh_rate', '60')
    }
    
    return render_template(
        'admin/monetization.html',
        links=links,
        geo_rules=geo_rules,
        settings=settings
    )