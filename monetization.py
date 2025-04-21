import logging
import uuid
from flask import Blueprint, request, redirect, jsonify, render_template, g
from flask_login import login_required, current_user
from models import db, MonetizationLink, VideoMonetization, Video, Conversion, GeoTargeting
from utils import get_client_ip, get_country_from_ip

logger = logging.getLogger(__name__)

monetization_bp = Blueprint('monetization', __name__)

@monetization_bp.route('/redirect/<tracking_id>')
def redirect_link(tracking_id):
    """Process monetized link redirect with conversion tracking"""
    video_id = request.args.get('vid')
    link_id = request.args.get('lid')
    campaign = request.args.get('c', 'default')
    
    # Get link
    link = MonetizationLink.query.filter_by(id=link_id, is_active=True).first_or_404()
    
    # Log conversion
    conversion = Conversion(
        tracking_id=tracking_id,
        video_id=video_id,
        link_id=link_id,
        ip_address=get_client_ip(),
        user_agent=request.user_agent.string,
        referrer=request.referrer,
        country_code=get_country_from_ip(get_client_ip()),
        campaign=campaign,
        event_type='click'
    )
    db.session.add(conversion)
    db.session.commit()
    
    # Generate redirect URL
    redirect_url = link.get_redirect_url(source_video_id=video_id, campaign=campaign)
    
    return redirect(redirect_url)

@monetization_bp.route('/callback/<tracking_id>')
def conversion_callback(tracking_id):
    """Process conversion callback from affiliates"""
    # Find conversion by tracking ID
    conversion = Conversion.query.filter_by(tracking_id=tracking_id).first_or_404()
    
    # Update conversion type
    conversion.event_type = 'conversion'
    db.session.commit()
    
    return jsonify({'success': True})

# Admin Monetization Routes
@monetization_bp.route('/admin')
@login_required
def admin_monetization():
    """Admin monetization dashboard"""
    if not current_user.is_admin:
        return redirect('/')
    
    # Get monetization links
    links = MonetizationLink.query.all()
    
    # Get geo targeting rules
    geo_rules = GeoTargeting.query.order_by(GeoTargeting.country_code).all()
    
    # Get conversion stats
    click_count = Conversion.query.filter_by(event_type='click').count()
    conversion_count = Conversion.query.filter_by(event_type='conversion').count()
    
    return render_template(
        'admin/monetization.html',
        links=links,
        geo_rules=geo_rules,
        click_count=click_count,
        conversion_count=conversion_count
    )

# API Routes for Admin Monetization
@monetization_bp.route('/api/links')
@login_required
def get_monetization_links():
    """Get all monetization links"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    links = MonetizationLink.query.all()
    
    result = [{
        'id': link.id,
        'name': link.name,
        'base_url': link.base_url,
        'affiliate_id': link.affiliate_id,
        'tracking_params': link.get_tracking_params(),
        'is_active': link.is_active,
        'created_at': link.created_at.isoformat()
    } for link in links]
    
    return jsonify(result)

@monetization_bp.route('/api/links', methods=['POST'])
@login_required
def create_monetization_link():
    """Create a new monetization link"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    
    new_link = MonetizationLink(
        name=data.get('name'),
        base_url=data.get('base_url'),
        affiliate_id=data.get('affiliate_id'),
        is_active=data.get('is_active', True)
    )
    
    if 'tracking_params' in data:
        new_link.set_tracking_params(data['tracking_params'])
    
    db.session.add(new_link)
    db.session.commit()
    
    return jsonify({
        'id': new_link.id,
        'name': new_link.name,
        'success': True
    }), 201

@monetization_bp.route('/api/links/<int:link_id>')
@login_required
def get_monetization_link(link_id):
    """Get a specific monetization link"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    link = MonetizationLink.query.get_or_404(link_id)
    
    result = {
        'id': link.id,
        'name': link.name,
        'base_url': link.base_url,
        'affiliate_id': link.affiliate_id,
        'tracking_params': link.get_tracking_params(),
        'is_active': link.is_active,
        'created_at': link.created_at.isoformat(),
        'updated_at': link.updated_at.isoformat()
    }
    
    return jsonify(result)

@monetization_bp.route('/api/links/<int:link_id>', methods=['PUT'])
@login_required
def update_monetization_link(link_id):
    """Update an existing monetization link"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    link = MonetizationLink.query.get_or_404(link_id)
    data = request.json
    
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
        'success': True
    })

@monetization_bp.route('/api/links/<int:link_id>', methods=['DELETE'])
@login_required
def delete_monetization_link(link_id):
    """Delete a monetization link"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    link = MonetizationLink.query.get_or_404(link_id)
    
    # Check if link is in use
    in_use = VideoMonetization.query.filter(
        (VideoMonetization.primary_link_id == link_id) | 
        (VideoMonetization.secondary_link_id == link_id)
    ).first()
    
    if in_use:
        return jsonify({
            'error': 'Link is in use by videos and cannot be deleted',
            'success': False
        }), 400
    
    # Remove geo targeting rules first
    GeoTargeting.query.filter_by(link_id=link_id).delete()
    
    # Delete link
    db.session.delete(link)
    db.session.commit()
    
    return jsonify({
        'success': True
    })

@monetization_bp.route('/api/videos/<int:video_id>/monetization')
@login_required
def get_video_monetization(video_id):
    """Get monetization settings for a video"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    video = Video.query.get_or_404(video_id)
    monetization = VideoMonetization.query.filter_by(video_id=video_id).first()
    
    if not monetization:
        return jsonify({
            'video_id': video_id,
            'monetization_type': 'default',
            'ad_frequency': 30,
            'primary_link_id': None,
            'secondary_link_id': None,
            'is_active': True
        })
    
    result = {
        'video_id': video_id,
        'monetization_type': monetization.monetization_type,
        'ad_frequency': monetization.ad_frequency,
        'primary_link_id': monetization.primary_link_id,
        'secondary_link_id': monetization.secondary_link_id,
        'is_active': monetization.is_active
    }
    
    return jsonify(result)

@monetization_bp.route('/api/videos/<int:video_id>/monetization', methods=['POST'])
@login_required
def set_video_monetization(video_id):
    """Set monetization settings for a video"""
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    video = Video.query.get_or_404(video_id)
    data = request.json
    
    monetization = VideoMonetization.query.filter_by(video_id=video_id).first()
    
    if not monetization:
        monetization = VideoMonetization(video_id=video_id)
        db.session.add(monetization)
    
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
        'video_id': video_id,
        'success': True
    })