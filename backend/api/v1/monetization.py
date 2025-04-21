"""
Monetization routes and controllers
"""
from flask import Blueprint, render_template, redirect, url_for, request, jsonify, send_file
from flask_login import login_required, current_user
import json
import uuid
from datetime import datetime

from backend.app import db
from backend.core.utils import get_client_ip, get_country_from_ip
from backend.models.video import Video, VideoMonetization
from backend.models.monetization import MonetizationLink, Conversion, GeoTargeting
from backend.core.security import verify_admin_access

# Create monetization blueprint
monetization_bp = Blueprint('monetization', __name__)


@monetization_bp.route('/redirect/<tracking_id>')
def redirect_link(tracking_id):
    """Process monetized link redirect with conversion tracking"""
    # Get the conversion from the tracking ID
    conversion = Conversion.query.filter_by(tracking_id=tracking_id).first_or_404()
    
    # Update conversion with client info
    conversion.ip_address = get_client_ip()
    conversion.user_agent = request.user_agent.string
    conversion.referrer = request.referrer
    conversion.country_code = get_country_from_ip(conversion.ip_address)
    db.session.commit()
    
    # If we have a link, redirect to it
    if conversion.link:
        # Build the final URL with affiliate parameters
        final_url = conversion.link.base_url
        
        # Add affiliate ID if present
        if conversion.link.affiliate_id:
            if '?' in final_url:
                final_url += f'&aff={conversion.link.affiliate_id}'
            else:
                final_url += f'?aff={conversion.link.affiliate_id}'
        
        # Add tracking parameters
        tracking_params = conversion.link.get_tracking_params()
        if tracking_params:
            for key, value in tracking_params.items():
                if '?' in final_url:
                    final_url += f'&{key}={value}'
                else:
                    final_url += f'?{key}={value}'
                    
        # Add source video ID if available
        if conversion.video_id:
            if '?' in final_url:
                final_url += f'&src_id={conversion.video_id}'
            else:
                final_url += f'?src_id={conversion.video_id}'
        
        return redirect(final_url)
    
    # Fallback if link is missing
    return redirect(url_for('views.index'))


@monetization_bp.route('/conversion/<tracking_id>')
def conversion_callback(tracking_id):
    """Process conversion callback from affiliates"""
    conversion = Conversion.query.filter_by(tracking_id=tracking_id).first()
    
    if conversion:
        # Update to conversion event type
        conversion.event_type = 'conversion'
        db.session.commit()
        
        # Return a transparent 1x1 pixel GIF
        return send_file('static/img/pixel.gif', mimetype='image/gif')
    
    # Still return the pixel even if tracking ID not found
    return send_file('static/img/pixel.gif', mimetype='image/gif')


@monetization_bp.route('/admin/monetization')
@login_required
def admin_monetization():
    """Admin monetization dashboard"""
    if not verify_admin_access():
        return redirect(url_for('views.index'))
        
    return render_template(
        'admin/monetization.html',
        active_page='monetization'
    )


# API endpoints for monetization management

@monetization_bp.route('/api/monetization/links', methods=['GET'])
@login_required
def get_monetization_links():
    """Get all monetization links"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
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
            'created_at': link.created_at.isoformat() if link.created_at else None
        })
    
    return jsonify(result)


@monetization_bp.route('/api/monetization/links', methods=['POST'])
@login_required
def create_monetization_link():
    """Create a new monetization link"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    name = data.get('name')
    base_url = data.get('base_url')
    
    if not name or not base_url:
        return jsonify({'error': 'Name and base URL are required'}), 400
        
    link = MonetizationLink(
        name=name,
        base_url=base_url,
        affiliate_id=data.get('affiliate_id'),
        is_active=data.get('is_active', True)
    )
    
    # Add tracking parameters
    tracking_params = data.get('tracking_params')
    if tracking_params:
        link.set_tracking_params(tracking_params)
    
    db.session.add(link)
    db.session.commit()
    
    return jsonify({
        'id': link.id,
        'name': link.name,
        'base_url': link.base_url,
        'affiliate_id': link.affiliate_id,
        'tracking_params': link.get_tracking_params(),
        'is_active': link.is_active,
        'created_at': link.created_at.isoformat() if link.created_at else None
    }), 201


@monetization_bp.route('/api/monetization/links/<int:link_id>', methods=['GET'])
@login_required
def get_monetization_link(link_id):
    """Get a specific monetization link"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    link = MonetizationLink.query.get_or_404(link_id)
    
    return jsonify({
        'id': link.id,
        'name': link.name,
        'base_url': link.base_url,
        'affiliate_id': link.affiliate_id,
        'tracking_params': link.get_tracking_params(),
        'is_active': link.is_active,
        'created_at': link.created_at.isoformat() if link.created_at else None
    })


@monetization_bp.route('/api/monetization/links/<int:link_id>', methods=['PUT'])
@login_required
def update_monetization_link(link_id):
    """Update an existing monetization link"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    link = MonetizationLink.query.get_or_404(link_id)
    data = request.json
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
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
    
    link.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'id': link.id,
        'name': link.name,
        'base_url': link.base_url,
        'affiliate_id': link.affiliate_id,
        'tracking_params': link.get_tracking_params(),
        'is_active': link.is_active,
        'created_at': link.created_at.isoformat() if link.created_at else None,
        'updated_at': link.updated_at.isoformat() if link.updated_at else None
    })


@monetization_bp.route('/api/monetization/links/<int:link_id>', methods=['DELETE'])
@login_required
def delete_monetization_link(link_id):
    """Delete a monetization link"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    link = MonetizationLink.query.get_or_404(link_id)
    
    # Check if this link is used by any videos
    video_monetization = VideoMonetization.query.filter(
        (VideoMonetization.primary_link_id == link_id) | 
        (VideoMonetization.secondary_link_id == link_id)
    ).first()
    
    if video_monetization:
        return jsonify({'error': 'Cannot delete link that is in use by videos'}), 400
    
    # Check if this link is used by geo targeting rules
    geo_rule = GeoTargeting.query.filter_by(link_id=link_id).first()
    if geo_rule:
        return jsonify({'error': 'Cannot delete link that is in use by geo targeting rules'}), 400
    
    db.session.delete(link)
    db.session.commit()
    
    return jsonify({'message': 'Link deleted successfully'})


# Geo-targeting API endpoints

@monetization_bp.route('/api/monetization/geo', methods=['GET'])
@login_required
def get_geo_targeting_rules():
    """Get geographic targeting rules"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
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
            'created_at': rule.created_at.isoformat() if rule.created_at else None
        })
    
    return jsonify(result)


@monetization_bp.route('/api/monetization/geo', methods=['POST'])
@login_required
def create_geo_targeting_rule():
    """Create a new geographic targeting rule"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    country_code = data.get('country_code')
    link_id = data.get('link_id')
    
    if not country_code or not link_id:
        return jsonify({'error': 'Country code and link ID are required'}), 400
        
    # Validate link exists
    link = MonetizationLink.query.get(link_id)
    if not link:
        return jsonify({'error': 'Invalid link ID'}), 400
        
    # Check for existing rule for this country
    existing = GeoTargeting.query.filter_by(country_code=country_code).first()
    if existing:
        return jsonify({'error': f'Rule already exists for {country_code}'}), 400
        
    rule = GeoTargeting(
        country_code=country_code.upper(),
        link_id=link_id,
        priority=data.get('priority', 0),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(rule)
    db.session.commit()
    
    return jsonify({
        'id': rule.id,
        'country_code': rule.country_code,
        'link_id': rule.link_id,
        'link_name': rule.link.name if rule.link else None,
        'priority': rule.priority,
        'is_active': rule.is_active,
        'created_at': rule.created_at.isoformat() if rule.created_at else None
    }), 201


@monetization_bp.route('/api/monetization/geo/<int:rule_id>', methods=['GET'])
@login_required
def get_geo_targeting_rule(rule_id):
    """Get a specific geographic targeting rule"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    rule = GeoTargeting.query.get_or_404(rule_id)
    
    return jsonify({
        'id': rule.id,
        'country_code': rule.country_code,
        'link_id': rule.link_id,
        'link_name': rule.link.name if rule.link else None,
        'priority': rule.priority,
        'is_active': rule.is_active,
        'created_at': rule.created_at.isoformat() if rule.created_at else None
    })


@monetization_bp.route('/api/monetization/geo/<int:rule_id>', methods=['PUT'])
@login_required
def update_geo_targeting_rule(rule_id):
    """Update a geographic targeting rule"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    rule = GeoTargeting.query.get_or_404(rule_id)
    data = request.json
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    if 'link_id' in data:
        # Validate link exists
        link = MonetizationLink.query.get(data['link_id'])
        if not link:
            return jsonify({'error': 'Invalid link ID'}), 400
        rule.link_id = data['link_id']
    
    if 'country_code' in data:
        # Check for existing rule with this country code
        if data['country_code'] != rule.country_code:
            existing = GeoTargeting.query.filter_by(
                country_code=data['country_code']
            ).first()
            if existing and existing.id != rule.id:
                return jsonify({'error': f'Rule already exists for {data["country_code"]}'}), 400
        rule.country_code = data['country_code'].upper()
    
    if 'priority' in data:
        rule.priority = data['priority']
    
    if 'is_active' in data:
        rule.is_active = data['is_active']
    
    db.session.commit()
    
    return jsonify({
        'id': rule.id,
        'country_code': rule.country_code,
        'link_id': rule.link_id,
        'link_name': rule.link.name if rule.link else None,
        'priority': rule.priority,
        'is_active': rule.is_active,
        'created_at': rule.created_at.isoformat() if rule.created_at else None
    })


@monetization_bp.route('/api/monetization/geo/<int:rule_id>', methods=['DELETE'])
@login_required
def delete_geo_targeting_rule(rule_id):
    """Delete a geographic targeting rule"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    rule = GeoTargeting.query.get_or_404(rule_id)
    
    db.session.delete(rule)
    db.session.commit()
    
    return jsonify({'message': 'Rule deleted successfully'})


# Link statistics endpoint

@monetization_bp.route('/api/monetization/links/<int:link_id>/stats', methods=['GET'])
@login_required
def link_stats(link_id):
    """Get statistics for a specific monetization link"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    link = MonetizationLink.query.get_or_404(link_id)
    
    # Get conversion stats
    clicks = Conversion.query.filter_by(
        link_id=link_id,
        event_type='click'
    ).count()
    
    conversions = Conversion.query.filter_by(
        link_id=link_id,
        event_type='conversion'
    ).count()
    
    # Calculate conversion rate
    conversion_rate = 0
    if clicks > 0:
        conversion_rate = (conversions / clicks) * 100
    
    # Get country stats
    country_stats = {}
    country_conversions = db.session.query(
        Conversion.country_code,
        db.func.count(Conversion.id)
    ).filter_by(
        link_id=link_id
    ).group_by(
        Conversion.country_code
    ).all()
    
    for country_code, count in country_conversions:
        country_stats[country_code] = count
    
    # Get daily stats for the last 30 days
    daily_stats = {}
    date_conversions = db.session.query(
        db.func.date(Conversion.created_at),
        db.func.count(Conversion.id)
    ).filter_by(
        link_id=link_id
    ).group_by(
        db.func.date(Conversion.created_at)
    ).order_by(
        db.func.date(Conversion.created_at).desc()
    ).limit(30).all()
    
    for date, count in date_conversions:
        daily_stats[date.isoformat()] = count
    
    return jsonify({
        'link_id': link_id,
        'link_name': link.name,
        'total_clicks': clicks,
        'total_conversions': conversions,
        'conversion_rate': conversion_rate,
        'country_stats': country_stats,
        'daily_stats': daily_stats
    })


# Video monetization endpoints

@monetization_bp.route('/api/monetization/videos/<int:video_id>', methods=['GET'])
@login_required
def get_video_monetization(video_id):
    """Get monetization settings for a video"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    video = Video.query.get_or_404(video_id)
    monetization = video.monetizations.first()
    
    if not monetization:
        return jsonify({
            'video_id': video_id,
            'monetization_type': 'default',
            'ad_frequency': 30,
            'primary_link_id': None,
            'secondary_link_id': None,
            'is_active': True
        })
    
    return jsonify({
        'video_id': video_id,
        'monetization_type': monetization.monetization_type,
        'ad_frequency': monetization.ad_frequency,
        'primary_link_id': monetization.primary_link_id,
        'secondary_link_id': monetization.secondary_link_id,
        'is_active': monetization.is_active,
        'created_at': monetization.created_at.isoformat() if monetization.created_at else None,
        'updated_at': monetization.updated_at.isoformat() if monetization.updated_at else None
    })


@monetization_bp.route('/api/monetization/videos/<int:video_id>', methods=['POST'])
@login_required
def set_video_monetization(video_id):
    """Set monetization settings for a video"""
    if not verify_admin_access():
        return jsonify({'error': 'Unauthorized'}), 403
        
    video = Video.query.get_or_404(video_id)
    monetization = video.monetizations.first()
    
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    if not monetization:
        monetization = VideoMonetization(video_id=video_id)
        db.session.add(monetization)
    
    if 'monetization_type' in data:
        monetization.monetization_type = data['monetization_type']
    
    if 'ad_frequency' in data:
        monetization.ad_frequency = data['ad_frequency']
    
    if 'primary_link_id' in data:
        # Validate link exists if provided
        if data['primary_link_id']:
            link = MonetizationLink.query.get(data['primary_link_id'])
            if not link:
                return jsonify({'error': 'Invalid primary link ID'}), 400
        monetization.primary_link_id = data['primary_link_id']
    
    if 'secondary_link_id' in data:
        # Validate link exists if provided
        if data['secondary_link_id']:
            link = MonetizationLink.query.get(data['secondary_link_id'])
            if not link:
                return jsonify({'error': 'Invalid secondary link ID'}), 400
        monetization.secondary_link_id = data['secondary_link_id']
    
    if 'is_active' in data:
        monetization.is_active = data['is_active']
    
    monetization.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'video_id': video_id,
        'monetization_type': monetization.monetization_type,
        'ad_frequency': monetization.ad_frequency,
        'primary_link_id': monetization.primary_link_id,
        'secondary_link_id': monetization.secondary_link_id,
        'is_active': monetization.is_active,
        'created_at': monetization.created_at.isoformat() if monetization.created_at else None,
        'updated_at': monetization.updated_at.isoformat() if monetization.updated_at else None
    })