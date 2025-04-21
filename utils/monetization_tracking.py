"""
VibeStream - Monetization Tracking Utilities
"""
import uuid
import logging
from datetime import datetime, date
from typing import Optional, Dict, Any, List, Tuple
import json
import requests
from flask import request, session
from sqlalchemy import func
from decimal import Decimal

from app import db
from models import User, Video
from models.monetization_tracking import (
    MonetizationClick, MonetizationConversion, 
    MonetizationEarning, MonetizationReport
)
from models import MonetizationLink, VideoMonetization

# Configure logger
logger = logging.getLogger('monetization_tracking')


def generate_click_id() -> str:
    """Generate a unique click ID"""
    return str(uuid.uuid4())


def get_client_ip() -> str:
    """Get client IP address from request"""
    if request.headers.get('X-Forwarded-For'):
        # If behind a proxy, get the real IP
        ip = request.headers.get('X-Forwarded-For').split(',')[0].strip()
    else:
        ip = request.remote_addr or ''
    return ip


def get_country_from_ip(ip_address: str) -> Optional[str]:
    """Get country code from IP address using IP-API"""
    if not ip_address or ip_address == '127.0.0.1' or ip_address.startswith('192.168.'):
        return None
        
    try:
        response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=2)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                return data.get('countryCode')
    except Exception as e:
        logger.error(f"Error getting country from IP: {e}")
    
    return None


def get_session_id() -> str:
    """Get or create a session ID"""
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    return session['session_id']


def record_click(
    link_id: int, 
    video_id: Optional[int] = None,
    user_id: Optional[int] = None,
    extra_params: Optional[Dict[str, str]] = None
) -> Optional[MonetizationClick]:
    """
    Record a monetization link click
    
    Args:
        link_id: Monetization link ID
        video_id: Video ID (optional)
        user_id: User ID (optional)
        extra_params: Extra parameters to add to the tracking URL
        
    Returns:
        MonetizationClick instance or None if error
    """
    try:
        # Get the monetization link
        link = db.session.query(MonetizationLink).filter(
            MonetizationLink.id == link_id,
            MonetizationLink.is_active == True
        ).first()
        
        if not link:
            logger.error(f"Monetization link not found: {link_id}")
            return None
            
        # Get request info
        ip_address = get_client_ip()
        user_agent = request.user_agent.string
        referer = request.referrer
        session_id = get_session_id()
        
        # Get country code
        country_code = get_country_from_ip(ip_address)
        
        # Generate click ID
        click_id = generate_click_id()
        
        # Generate target URL
        target_url = link.generate_tracking_url(click_id, extra_params)
        
        # Create click record
        click = MonetizationClick(
            link_id=link_id,
            video_id=video_id,
            user_id=user_id,
            session_id=session_id,
            click_id=click_id,
            ip_address=ip_address,
            user_agent=user_agent,
            referer=referer,
            country_code=country_code,
            target_url=target_url,
            created_at=datetime.utcnow()
        )
        
        db.session.add(click)
        
        # Update link click count
        link.click_count += 1
        
        # Update video monetization click count if applicable
        if video_id:
            video_monetization = db.session.query(VideoMonetization).filter(
                VideoMonetization.video_id == video_id
            ).first()
            
            if video_monetization:
                video_monetization.click_count += 1
        
        db.session.commit()
        
        logger.info(f"Recorded click {click_id} for link {link_id}")
        return click
    
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error recording click: {e}")
        return None


def record_conversion(
    click_id: str,
    conversion_id: str,
    amount: Decimal,
    currency: str = "USD",
    status: str = "confirmed",
    network: Optional[str] = None,
    program: Optional[str] = None,
    transaction_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> Optional[MonetizationConversion]:
    """
    Record a monetization conversion
    
    Args:
        click_id: Click ID
        conversion_id: Conversion ID from affiliate network
        amount: Commission amount
        currency: Currency code (default: USD)
        status: Conversion status (default: confirmed)
        network: Affiliate network name
        program: Program or merchant name
        transaction_id: Transaction ID from affiliate network
        metadata: Additional metadata
        
    Returns:
        MonetizationConversion instance or None if error
    """
    try:
        # Get the click
        click = db.session.query(MonetizationClick).filter(
            MonetizationClick.click_id == click_id
        ).first()
        
        if not click:
            logger.error(f"Click not found: {click_id}")
            return None
            
        # Check if conversion already exists
        existing = db.session.query(MonetizationConversion).filter(
            MonetizationConversion.conversion_id == conversion_id
        ).first()
        
        if existing:
            logger.warning(f"Conversion already exists: {conversion_id}")
            return None
            
        # Create conversion record
        conversion = MonetizationConversion(
            click_id=click.id,
            conversion_id=conversion_id,
            amount=amount,
            currency=currency,
            status=status,
            network=network,
            program=program,
            transaction_id=transaction_id,
            metadata=metadata,
            created_at=datetime.utcnow()
        )
        
        db.session.add(conversion)
        
        # Update link conversion count and earnings
        link = click.link
        if link:
            link.conversion_count += 1
            if status == "confirmed" and currency == link.currency:
                link.total_earnings += amount
        
        # Update video monetization conversion count and earnings if applicable
        if click.video_id:
            video_monetization = db.session.query(VideoMonetization).filter(
                VideoMonetization.video_id == click.video_id
            ).first()
            
            if video_monetization:
                video_monetization.conversion_count += 1
                if status == "confirmed" and currency == link.currency:
                    video_monetization.total_earnings += amount
        
        db.session.commit()
        
        logger.info(f"Recorded conversion {conversion_id} for click {click_id}")
        return conversion
    
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error recording conversion: {e}")
        return None


def generate_earnings_report(
    period_start: date,
    period_end: date,
    link_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Generate earnings report for a period
    
    Args:
        period_start: Start date
        period_end: End date
        link_id: Filter by link ID (optional)
        
    Returns:
        Report data as dictionary
    """
    try:
        # Base query for clicks
        clicks_query = db.session.query(
            MonetizationClick.link_id,
            func.count(MonetizationClick.id).label('click_count')
        ).filter(
            func.date(MonetizationClick.created_at) >= period_start,
            func.date(MonetizationClick.created_at) <= period_end
        )
        
        # Base query for conversions
        conversions_query = db.session.query(
            MonetizationClick.link_id,
            func.count(MonetizationConversion.id).label('conversion_count'),
            func.sum(MonetizationConversion.amount).label('total_amount')
        ).join(
            MonetizationConversion,
            MonetizationConversion.click_id == MonetizationClick.id
        ).filter(
            func.date(MonetizationClick.created_at) >= period_start,
            func.date(MonetizationClick.created_at) <= period_end,
            MonetizationConversion.status == 'confirmed'
        )
        
        # Filter by link if specified
        if link_id:
            clicks_query = clicks_query.filter(MonetizationClick.link_id == link_id)
            conversions_query = conversions_query.filter(MonetizationClick.link_id == link_id)
        
        # Group by link
        clicks_query = clicks_query.group_by(MonetizationClick.link_id)
        conversions_query = conversions_query.group_by(MonetizationClick.link_id)
        
        # Execute queries
        clicks_results = {r.link_id: r.click_count for r in clicks_query.all()}
        conversions_results = {
            r.link_id: (r.conversion_count, r.total_amount) 
            for r in conversions_query.all()
        }
        
        # Combine results
        links_data = {}
        all_link_ids = set(clicks_results.keys()) | set(conversions_results.keys())
        
        for link_id in all_link_ids:
            clicks = clicks_results.get(link_id, 0)
            conversions, amount = conversions_results.get(link_id, (0, 0))
            conversion_rate = (conversions / clicks * 100) if clicks > 0 else 0
            
            links_data[link_id] = {
                'clicks': clicks,
                'conversions': conversions,
                'amount': float(amount) if amount else 0,
                'conversion_rate': conversion_rate
            }
        
        # Get links info
        links = db.session.query(MonetizationLink).filter(
            MonetizationLink.id.in_(all_link_ids)
        ).all()
        
        links_info = {
            link.id: {
                'id': link.id,
                'name': link.name,
                'network': link.network_name
            }
            for link in links
        }
        
        # Calculate totals
        total_clicks = sum(data['clicks'] for data in links_data.values())
        total_conversions = sum(data['conversions'] for data in links_data.values())
        total_amount = sum(data['amount'] for data in links_data.values())
        total_conversion_rate = (total_conversions / total_clicks * 100) if total_clicks > 0 else 0
        
        # Build report
        report = {
            'period_start': period_start.isoformat(),
            'period_end': period_end.isoformat(),
            'total_clicks': total_clicks,
            'total_conversions': total_conversions,
            'total_amount': total_amount,
            'total_conversion_rate': total_conversion_rate,
            'links': []
        }
        
        # Add links data
        for link_id, data in links_data.items():
            if link_id in links_info:
                link_report = {
                    **links_info[link_id],
                    **data
                }
                report['links'].append(link_report)
        
        # Sort links by amount descending
        report['links'].sort(key=lambda x: x['amount'], reverse=True)
        
        return report
    
    except Exception as e:
        logger.error(f"Error generating earnings report: {e}")
        return {
            'error': str(e),
            'period_start': period_start.isoformat(),
            'period_end': period_end.isoformat(),
            'total_clicks': 0,
            'total_conversions': 0,
            'total_amount': 0,
            'total_conversion_rate': 0,
            'links': []
        }