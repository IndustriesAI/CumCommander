"""
VibeStream - Monetization Routes and Functions
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_login import login_required, current_user
from models import db, Video, MonetizationLink, VideoMonetization, Conversion, GeoTargeting
from utils import get_client_ip, get_country_from_ip
from functools import wraps
from datetime import datetime

# Custom admin decorator to avoid circular imports
def require_admin():
    """Check if current user is admin"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.is_admin:
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Create blueprint
monetization_bp = Blueprint('monetization', __name__, url_prefix='/monetization')

@monetization_bp.route('/redirect/<tracking_id>')
def redirect_link(tracking_id):
    """Process monetized link redirect with conversion tracking"""
    # Get parameters from query string
    video_id = request.args.get('vid', type=int)
    link_id = request.args.get('lid', type=int)
    campaign = request.args.get('camp')
    
    # If link_id is not provided, try to determine from country
    if not link_id:
        ip_address = get_client_ip()
        country_code = get_country_from_ip(ip_address)
        geo_link = GeoTargeting.get_link_for_country(country_code)
        
        if geo_link:
            link_id = geo_link.id
    
    # Find the link (either by ID or first active link)
    link = None
    if link_id:
        link = MonetizationLink.query.filter_by(id=link_id, is_active=True).first()
    
    if not link:
        # Fallback to first active link
        link = MonetizationLink.query.filter_by(is_active=True).first()
    
    if not link:
        # No active links found
        abort(404)
    
    # Record conversion
    conversion = Conversion(
        tracking_id=tracking_id,
        video_id=video_id,
        link_id=link.id,
        ip_address=get_client_ip(),
        user_agent=request.user_agent.string if request.user_agent else None,
        referrer=request.referrer,
        country_code=get_country_from_ip(get_client_ip()),
        campaign=campaign,
        event_type='click'
    )
    db.session.add(conversion)
    db.session.commit()
    
    # Generate the redirect URL
    redirect_url = link.get_redirect_url(
        source_video_id=video_id,
        campaign=campaign
    )
    
    return redirect(redirect_url)

@monetization_bp.route('/callback/<tracking_id>')
def conversion_callback(tracking_id):
    """Process conversion callback from affiliates"""
    # Find the conversion record
    conversion = Conversion.query.filter_by(tracking_id=tracking_id).first()
    
    if conversion:
        # Update to conversion event
        conversion.event_type = 'conversion'
        db.session.commit()
        
        return jsonify({'success': True})
    
    return jsonify({'success': False, 'error': 'Tracking ID not found'}), 404

# Admin routes
@monetization_bp.route('/admin')
@login_required
@require_admin()
def admin_monetization():
    """Admin monetization dashboard"""
    # Get active monetization links
    links = MonetizationLink.query.filter_by(is_active=True).all()
    
    # Get conversion stats
    total_clicks = Conversion.query.filter_by(event_type='click').count()
    total_conversions = Conversion.query.filter_by(event_type='conversion').count()
    
    conversion_rate = 0
    if total_clicks > 0:
        conversion_rate = (total_conversions / total_clicks) * 100
    
    # Get geo targeting rules
    geo_rules = (
        db.session.query(GeoTargeting, MonetizationLink)
        .join(MonetizationLink, GeoTargeting.link_id == MonetizationLink.id)
        .filter(GeoTargeting.is_active == True)
        .order_by(GeoTargeting.priority.desc())
        .all()
    )
    
    return render_template(
        'admin/monetization.html',
        links=links,
        total_clicks=total_clicks,
        total_conversions=total_conversions,
        conversion_rate=conversion_rate,
        geo_rules=geo_rules,
        title="Monetization Dashboard - Admin - VibeStream"
    )

@monetization_bp.route('/admin/links')
@login_required
@require_admin()
def get_monetization_links():
    """Get all monetization links"""
    links = MonetizationLink.query.all()
    return render_template(
        'admin/monetization_links.html',
        links=links,
        title="Monetization Links - Admin - VibeStream"
    )

@monetization_bp.route('/admin/links/create', methods=['GET', 'POST'])
@login_required
@require_admin()
def create_monetization_link():
    """Create a new monetization link"""
    form = MonetizationLinkForm()
    
    if form.validate_on_submit():
        link = MonetizationLink(
            name=form.name.data,
            base_url=form.base_url.data,
            affiliate_id=form.affiliate_id.data,
            is_active=form.is_active.data
        )
        
        link.set_tracking_params(form.get_tracking_params())
        
        db.session.add(link)
        db.session.commit()
        
        flash('Monetization link created successfully.', 'success')
        return redirect(url_for('monetization.get_monetization_links'))
    
    return render_template(
        'admin/monetization_link_form.html',
        form=form,
        title="Create Monetization Link - Admin - VibeStream"
    )

@monetization_bp.route('/admin/links/<int:link_id>')
@login_required
@require_admin()
def get_monetization_link(link_id):
    """Get a specific monetization link"""
    link = MonetizationLink.query.get_or_404(link_id)
    return render_template(
        'admin/monetization_link_detail.html',
        link=link,
        title=f"Monetization Link: {link.name} - Admin - VibeStream"
    )

@monetization_bp.route('/admin/links/<int:link_id>/edit', methods=['GET', 'POST'])
@login_required
@require_admin()
def update_monetization_link(link_id):
    """Update an existing monetization link"""
    link = MonetizationLink.query.get_or_404(link_id)
    form = MonetizationLinkForm(obj=link)
    
    if form.validate_on_submit():
        link.name = form.name.data
        link.base_url = form.base_url.data
        link.affiliate_id = form.affiliate_id.data
        link.is_active = form.is_active.data
        
        link.set_tracking_params(form.get_tracking_params())
        
        db.session.commit()
        
        flash('Monetization link updated successfully.', 'success')
        return redirect(url_for('monetization.get_monetization_links'))
    
    return render_template(
        'admin/monetization_link_form.html',
        form=form,
        link=link,
        title=f"Edit Monetization Link: {link.name} - Admin - VibeStream"
    )

@monetization_bp.route('/admin/links/<int:link_id>/delete', methods=['POST'])
@login_required
@require_admin()
def delete_monetization_link(link_id):
    """Delete a monetization link"""
    link = MonetizationLink.query.get_or_404(link_id)
    
    # Check if link is in use
    video_monetizations = VideoMonetization.query.filter(
        (VideoMonetization.primary_link_id == link_id) | 
        (VideoMonetization.secondary_link_id == link_id)
    ).count()
    
    geo_rules = GeoTargeting.query.filter_by(link_id=link_id).count()
    
    if video_monetizations > 0 or geo_rules > 0:
        flash('Cannot delete link because it is in use.', 'danger')
        return redirect(url_for('monetization.get_monetization_links'))
    
    db.session.delete(link)
    db.session.commit()
    
    flash('Monetization link deleted successfully.', 'success')
    return redirect(url_for('monetization.get_monetization_links'))

@monetization_bp.route('/admin/video/<int:video_id>')
@login_required
@require_admin()
def get_video_monetization(video_id):
    """Get monetization settings for a video"""
    video = Video.query.get_or_404(video_id)
    monetization = VideoMonetization.query.filter_by(video_id=video_id).first()
    
    # Get all links for dropdowns
    links = MonetizationLink.query.filter_by(is_active=True).all()
    
    return render_template(
        'admin/video_monetization.html',
        video=video,
        monetization=monetization,
        links=links,
        title=f"Monetization for Video: {video.title} - Admin - VibeStream"
    )

@monetization_bp.route('/admin/video/<int:video_id>/set', methods=['POST'])
@login_required
@require_admin()
def set_video_monetization(video_id):
    """Set monetization settings for a video"""
    video = Video.query.get_or_404(video_id)
    
    # Get settings from form
    monetization_type = request.form.get('monetization_type', 'default')
    ad_frequency = request.form.get('ad_frequency', 30, type=int)
    primary_link_id = request.form.get('primary_link_id', type=int)
    secondary_link_id = request.form.get('secondary_link_id', type=int)
    is_active = request.form.get('is_active') == 'on'
    
    # Find existing monetization or create new
    monetization = VideoMonetization.query.filter_by(video_id=video_id).first()
    
    if not monetization:
        monetization = VideoMonetization(video_id=video_id)
        db.session.add(monetization)
    
    # Update settings
    monetization.monetization_type = monetization_type
    monetization.ad_frequency = ad_frequency
    monetization.primary_link_id = primary_link_id
    monetization.secondary_link_id = secondary_link_id
    monetization.is_active = is_active
    
    db.session.commit()
    
    flash('Video monetization settings updated successfully.', 'success')
    return redirect(url_for('monetization.get_video_monetization', video_id=video_id))

# Form class (imported from admin module)
class MonetizationLinkForm:
    """Monetization link form stub"""
    def get_tracking_params(self):
        """Stub for getting tracking parameters from form"""
        return {}