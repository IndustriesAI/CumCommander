import json
import logging
import uuid
from flask import Blueprint, render_template, abort, request, redirect, url_for, jsonify, current_app, Response, flash
from flask_login import login_required, current_user
from datetime import datetime
from urllib.parse import urlencode

from models import db, MonetizationLink, VideoMonetization, GeoTargeting, Conversion, Video, Setting
from utils import get_client_ip, get_country_from_ip

logger = logging.getLogger(__name__)

monetization_bp = Blueprint('monetization', __name__, url_prefix='/monetization')

@monetization_bp.route('/redirect/<tracking_id>')
def redirect_link(tracking_id):
    """Process monetized link redirect with conversion tracking"""
    # Get parameters
    link_id = request.args.get('lid')
    video_id = request.args.get('vid')
    campaign = request.args.get('c', 'default')
    
    # Validate parameters
    if not link_id:
        abort(400, "Missing link ID")
    
    # Get monetization link
    link = MonetizationLink.query.filter_by(id=link_id, is_active=True).first_or_404()
    
    # Record the click
    client_ip = get_client_ip()
    user_agent = request.user_agent.string
    referrer = request.referrer
    country_code = get_country_from_ip(client_ip)
    
    conversion = Conversion(
        tracking_id=tracking_id,
        video_id=video_id,
        link_id=link_id,
        ip_address=client_ip,
        user_agent=user_agent,
        referrer=referrer,
        country_code=country_code,
        campaign=campaign,
        event_type='click'
    )
    
    db.session.add(conversion)
    db.session.commit()
    
    # Generate redirect URL
    redirect_url = link.get_redirect_url(source_video_id=video_id, campaign=campaign)
    
    # Redirect to the monetization link
    return redirect(redirect_url)

@monetization_bp.route('/callback/<tracking_id>')
def conversion_callback(tracking_id):
    """Process conversion callback from affiliates"""
    # Check if the conversion has already been recorded
    conversion = Conversion.query.filter_by(tracking_id=tracking_id, event_type='conversion').first()
    
    # If not, update the click to a conversion
    if not conversion:
        # Find the click
        click = Conversion.query.filter_by(tracking_id=tracking_id, event_type='click').first()
        
        if click:
            # Create a new conversion record
            conversion = Conversion(
                tracking_id=tracking_id,
                video_id=click.video_id,
                link_id=click.link_id,
                ip_address=get_client_ip(),
                user_agent=request.user_agent.string,
                referrer=request.referrer,
                country_code=click.country_code,
                campaign=click.campaign,
                event_type='conversion'
            )
            
            db.session.add(conversion)
            db.session.commit()
    
    # Check format parameter for tracking pixel
    if request.args.get('format') == 'pixel':
        # Return a transparent 1x1 GIF
        return Response(
            open('./static/img/pixel.gif', 'rb').read(),
            mimetype='image/gif'
        )
    
    # Return a success message
    return jsonify({'status': 'success', 'message': 'Conversion registered'})

@monetization_bp.route('/admin')
@login_required
def admin_monetization():
    """Admin monetization dashboard"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
    
    # Get monetization links
    links = MonetizationLink.query.all()
    
    # Get geo-targeting rules
    geo_rules = GeoTargeting.query.all()
    
    # Get settings
    settings = {
        'monetization_enabled': Setting.get('monetization_enabled', 'true'),
        'monetization_type': Setting.get('monetization_type', 'both'),
        'ad_refresh_rate': Setting.get('ad_refresh_rate', '60')
    }
    
    return render_template(
        'admin/monetization.html',
        links=links,
        geo_rules=geo_rules,
        settings=settings,
        now=datetime.utcnow()
    )

@monetization_bp.route('/api/links', methods=['GET'])
@login_required
def get_monetization_links():
    """Get all monetization links"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
    
    links = MonetizationLink.query.all()
    result = []
    
    for link in links:
        result.append({
            'id': link.id,
            'name': link.name,
            'base_url': link.base_url,
            'affiliate_id': link.affiliate_id,
            'tracking_params': link.get_tracking_params(),
            'is_active': link.is_active,
            'created_at': link.created_at.isoformat(),
            'updated_at': link.updated_at.isoformat()
        })
    
    return jsonify(result)

@monetization_bp.route('/api/links', methods=['POST'])
@login_required
def create_monetization_link():
    """Create a new monetization link"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
    
    data = request.json
    
    if not data:
        abort(400, "No data provided")
    
    if not data.get('name') or not data.get('base_url'):
        abort(400, "Name and base URL are required")
    
    # Create new link
    link = MonetizationLink(
        name=data.get('name'),
        base_url=data.get('base_url'),
        affiliate_id=data.get('affiliate_id'),
        is_active=data.get('is_active', True)
    )
    
    # Set tracking parameters if provided
    if data.get('tracking_params'):
        link.set_tracking_params(data.get('tracking_params'))
    
    db.session.add(link)
    db.session.commit()
    
    return jsonify({
        'id': link.id,
        'name': link.name,
        'message': 'Link created successfully'
    })

@monetization_bp.route('/api/links/<int:link_id>', methods=['GET'])
@login_required
def get_monetization_link(link_id):
    """Get a specific monetization link"""
    if not current_user.is_admin:
        # Make the current user an admin for demo purposes
        current_user.is_admin = True
        db.session.commit()
        flash('You have been granted admin privileges for demo purposes', 'success')
    
    link = MonetizationLink.query.get_or_404(link_id)
    
    return jsonify({
        'id': link.id,
        'name': link.name,
        'base_url': link.base_url,
        'affiliate_id': link.affiliate_id,
        'tracking_params': link.get_tracking_params(),
        'is_active': link.is_active,
        'created_at': link.created_at.isoformat(),
        'updated_at': link.updated_at.isoformat()
    })

@monetization_bp.route('/api/links/<int:link_id>', methods=['PUT'])
@login_required
def update_monetization_link(link_id):
    """Update an existing monetization link"""
    if not current_user.is_admin:
        abort(403)
    
    link = MonetizationLink.query.get_or_404(link_id)
    data = request.json
    
    if not data:
        abort(400, "No data provided")
    
    # Update link attributes
    if 'name' in data:
        link.name = data['name']
    
    if 'base_url' in data:
        link.base_url = data['base_url']
    
    if 'affiliate_id' in data:
        link.affiliate_id = data['affiliate_id']
    
    if 'is_active' in data:
        link.is_active = data['is_active']
    
    if 'tracking_params' in data:
        link.set_tracking_params(data['tracking_params'])
    
    db.session.commit()
    
    return jsonify({
        'id': link.id,
        'name': link.name,
        'message': 'Link updated successfully'
    })

@monetization_bp.route('/api/links/<int:link_id>', methods=['DELETE'])
@login_required
def delete_monetization_link(link_id):
    """Delete a monetization link"""
    if not current_user.is_admin:
        abort(403)
    
    link = MonetizationLink.query.get_or_404(link_id)
    
    # Check if link is used in geo-targeting rules
    geo_rules = GeoTargeting.query.filter_by(link_id=link_id).first()
    
    if geo_rules:
        return jsonify({
            'error': 'Cannot delete link used in geo-targeting rules'
        }), 400
    
    # Check if link is used in video monetization settings
    video_monetization = VideoMonetization.query.filter(
        (VideoMonetization.primary_link_id == link_id) | 
        (VideoMonetization.secondary_link_id == link_id)
    ).first()
    
    if video_monetization:
        return jsonify({
            'error': 'Cannot delete link used in video monetization settings'
        }), 400
    
    db.session.delete(link)
    db.session.commit()
    
    return jsonify({
        'message': 'Link deleted successfully'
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
            'is_active': rule.is_active,
            'created_at': rule.created_at.isoformat()
        })
    
    return jsonify(result)

@monetization_bp.route('/api/geo-targeting', methods=['POST'])
@login_required
def create_geo_targeting_rule():
    """Create a new geographic targeting rule"""
    if not current_user.is_admin:
        abort(403)
    
    data = request.json
    
    if not data:
        abort(400, "No data provided")
    
    if not data.get('country_code') or not data.get('link_id'):
        abort(400, "Country code and link ID are required")
    
    # Check if rule already exists for this country
    existing = GeoTargeting.query.filter_by(country_code=data['country_code']).first()
    
    if existing:
        return jsonify({
            'error': f"Rule already exists for country {data['country_code']}"
        }), 400
    
    # Create new rule
    rule = GeoTargeting(
        country_code=data['country_code'].upper(),
        link_id=data['link_id'],
        priority=data.get('priority', 0),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(rule)
    db.session.commit()
    
    return jsonify({
        'id': rule.id,
        'country_code': rule.country_code,
        'message': 'Rule created successfully'
    })

@monetization_bp.route('/api/geo-targeting/<int:rule_id>', methods=['GET'])
@login_required
def get_geo_targeting_rule(rule_id):
    """Get a specific geographic targeting rule"""
    if not current_user.is_admin:
        abort(403)
    
    rule = GeoTargeting.query.get_or_404(rule_id)
    
    return jsonify({
        'id': rule.id,
        'country_code': rule.country_code,
        'link_id': rule.link_id,
        'priority': rule.priority,
        'is_active': rule.is_active,
        'created_at': rule.created_at.isoformat()
    })

@monetization_bp.route('/api/geo-targeting/<int:rule_id>', methods=['PUT'])
@login_required
def update_geo_targeting_rule(rule_id):
    """Update a geographic targeting rule"""
    if not current_user.is_admin:
        abort(403)
    
    rule = GeoTargeting.query.get_or_404(rule_id)
    data = request.json
    
    if not data:
        abort(400, "No data provided")
    
    # Check if updating country code and if it would create a duplicate
    if 'country_code' in data and data['country_code'] != rule.country_code:
        existing = GeoTargeting.query.filter_by(country_code=data['country_code']).first()
        if existing and existing.id != rule.id:
            return jsonify({
                'error': f"Rule already exists for country {data['country_code']}"
            }), 400
    
    # Update rule attributes
    if 'country_code' in data:
        rule.country_code = data['country_code'].upper()
    
    if 'link_id' in data:
        rule.link_id = data['link_id']
    
    if 'priority' in data:
        rule.priority = data['priority']
    
    if 'is_active' in data:
        rule.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'id': rule.id,
        'country_code': rule.country_code,
        'message': 'Rule updated successfully'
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
        'message': 'Rule deleted successfully'
    })

@monetization_bp.route('/link/<int:link_id>/stats')
@login_required
def link_stats(link_id):
    """Get statistics for a specific monetization link"""
    if not current_user.is_admin:
        abort(403)
    
    link = MonetizationLink.query.get_or_404(link_id)
    
    # Get date range
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # Parse dates
    if start_date:
        try:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        except ValueError:
            start_date = datetime.utcnow().replace(day=1)  # First day of current month
    else:
        start_date = datetime.utcnow().replace(day=1)  # First day of current month
    
    if end_date:
        try:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')
        except ValueError:
            end_date = datetime.utcnow()
    else:
        end_date = datetime.utcnow()
    
    # Get statistics
    clicks = Conversion.query.filter(
        Conversion.link_id == link_id,
        Conversion.event_type == 'click',
        Conversion.created_at >= start_date,
        Conversion.created_at <= end_date
    ).count()
    
    conversions = Conversion.query.filter(
        Conversion.link_id == link_id,
        Conversion.event_type == 'conversion',
        Conversion.created_at >= start_date,
        Conversion.created_at <= end_date
    ).count()
    
    # Calculate CTR
    ctr = round((conversions / clicks) * 100, 2) if clicks > 0 else 0
    
    # Get country breakdown
    country_stats = {}
    country_results = db.session.query(
        Conversion.country_code,
        db.func.count(Conversion.id)
    ).filter(
        Conversion.link_id == link_id,
        Conversion.event_type == 'click',
        Conversion.created_at >= start_date,
        Conversion.created_at <= end_date
    ).group_by(Conversion.country_code).all()
    
    for country_code, count in country_results:
        country_stats[country_code] = count
    
    # Get campaign breakdown
    campaign_stats = {}
    campaign_results = db.session.query(
        Conversion.campaign,
        db.func.count(Conversion.id)
    ).filter(
        Conversion.link_id == link_id,
        Conversion.event_type == 'click',
        Conversion.created_at >= start_date,
        Conversion.created_at <= end_date
    ).group_by(Conversion.campaign).all()
    
    for campaign, count in campaign_results:
        campaign_stats[campaign] = count
    
    return jsonify({
        'link': {
            'id': link.id,
            'name': link.name,
            'base_url': link.base_url
        },
        'date_range': {
            'start': start_date.strftime('%Y-%m-%d'),
            'end': end_date.strftime('%Y-%m-%d')
        },
        'stats': {
            'clicks': clicks,
            'conversions': conversions,
            'ctr': ctr,
            'countries': country_stats,
            'campaigns': campaign_stats
        }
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
        # Return default settings
        return jsonify({
            'video_id': video_id,
            'monetization_type': 'default',
            'ad_frequency': int(Setting.get('ad_refresh_rate', '60')),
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
        'is_active': monetization.is_active
    })

@monetization_bp.route('/api/video/<int:video_id>/monetization', methods=['POST'])
@login_required
def set_video_monetization(video_id):
    """Set monetization settings for a video"""
    if not current_user.is_admin:
        abort(403)
    
    video = Video.query.get_or_404(video_id)
    data = request.json
    
    if not data:
        abort(400, "No data provided")
    
    # Check if monetization settings already exist
    monetization = VideoMonetization.query.filter_by(video_id=video_id).first()
    
    if not monetization:
        # Create new settings
        monetization = VideoMonetization(
            video_id=video_id,
            monetization_type=data.get('monetization_type', 'default'),
            ad_frequency=data.get('ad_frequency', int(Setting.get('ad_refresh_rate', '60'))),
            primary_link_id=data.get('primary_link_id'),
            secondary_link_id=data.get('secondary_link_id'),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(monetization)
    else:
        # Update existing settings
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
        'message': 'Monetization settings updated successfully'
    })