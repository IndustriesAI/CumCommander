"""
VibeStream - Monetization Core Functionality
This module handles the core functionality for monetization features.
"""
import os
import json
import logging
import requests
from urllib.parse import urlencode
from datetime import datetime, timedelta

# Configure logging
logger = logging.getLogger(__name__)

# Default affiliate networks and platforms
DEFAULT_PLATFORMS = [
    {
        "name": "AdSense",
        "platform_id": "adsense",
        "description": "Google AdSense for video monetization",
        "website": "https://www.google.com/adsense/",
        "api_key_name": "ADSENSE_API_KEY"
    },
    {
        "name": "Amazon Associates",
        "platform_id": "amazon",
        "description": "Amazon's affiliate program",
        "website": "https://affiliate-program.amazon.com/",
        "api_key_name": "AMAZON_ASSOCIATES_KEY"
    },
    {
        "name": "AdMob",
        "platform_id": "admob",
        "description": "Google AdMob for mobile ad monetization",
        "website": "https://admob.google.com/",
        "api_key_name": "ADMOB_API_KEY"
    },
    {
        "name": "Streamtape",
        "platform_id": "streamtape",
        "description": "Streamtape video hosting with monetization",
        "website": "https://streamtape.com/",
        "api_key_name": "STREAMTAPE_KEY"
    }
]

# Default monetization settings
DEFAULT_SETTINGS = [
    {
        "key": "default_platform",
        "value": "amazon",
        "description": "Default monetization platform",
        "is_public": True
    },
    {
        "key": "enable_geo_targeting",
        "value": "true",
        "description": "Enable geographic targeting for monetization",
        "is_public": True
    },
    {
        "key": "min_video_duration",
        "value": "60",
        "description": "Minimum video duration in seconds for monetization",
        "is_public": True
    },
    {
        "key": "affiliate_disclosure",
        "value": "This page contains affiliate links. We may earn a commission if you make a purchase.",
        "description": "Affiliate disclosure text",
        "is_public": True
    }
]

def init_default_platforms(db_session, platform_model):
    """
    Initialize default monetization platforms in the database.
    
    Args:
        db_session: Database session
        platform_model: MonetizationPlatform model class
    """
    try:
        # Check if platforms already exist
        existing_count = db_session.query(platform_model).count()
        if existing_count > 0:
            logger.info(f"Skipping default platforms init - {existing_count} platforms already exist")
            return
            
        # Create default platforms
        for platform_data in DEFAULT_PLATFORMS:
            platform = platform_model(
                name=platform_data["name"],
                platform_id=platform_data["platform_id"],
                description=platform_data["description"],
                website=platform_data["website"],
                api_key_name=platform_data["api_key_name"],
                is_active=True
            )
            db_session.add(platform)
            
        db_session.commit()
        logger.info(f"Initialized {len(DEFAULT_PLATFORMS)} default monetization platforms")
        
    except Exception as e:
        db_session.rollback()
        logger.error(f"Error initializing default platforms: {e}")

def init_default_settings(db_session, setting_model):
    """
    Initialize default monetization settings in the database.
    
    Args:
        db_session: Database session
        setting_model: MonetizationSetting model class
    """
    try:
        # Check if settings already exist
        existing_count = db_session.query(setting_model).count()
        if existing_count > 0:
            logger.info(f"Skipping default settings init - {existing_count} settings already exist")
            return
            
        # Create default settings
        for setting_data in DEFAULT_SETTINGS:
            setting = setting_model(
                key=setting_data["key"],
                value=setting_data["value"],
                description=setting_data["description"],
                is_public=setting_data["is_public"]
            )
            db_session.add(setting)
            
        db_session.commit()
        logger.info(f"Initialized {len(DEFAULT_SETTINGS)} default monetization settings")
        
    except Exception as e:
        db_session.rollback()
        logger.error(f"Error initializing default settings: {e}")

def get_setting(db_session, setting_model, key, default=None):
    """
    Get a monetization setting value.
    
    Args:
        db_session: Database session
        setting_model: MonetizationSetting model class
        key: Setting key
        default: Default value if setting not found
        
    Returns:
        The setting value or default
    """
    try:
        setting = db_session.query(setting_model).filter_by(key=key).first()
        if setting:
            return setting.value
        return default
    except Exception as e:
        logger.error(f"Error getting setting {key}: {e}")
        return default

def create_amazon_affiliate_link(asin, tag, campaign=None):
    """
    Create an Amazon affiliate link.
    
    Args:
        asin: Amazon Standard Identification Number
        tag: Affiliate tag
        campaign: Optional campaign name
        
    Returns:
        The affiliate link URL
    """
    base_url = "https://www.amazon.com/dp/"
    
    params = {
        "tag": tag,
    }
    
    if campaign:
        params["camp"] = campaign
        
    query_string = urlencode(params)
    return f"{base_url}{asin}?{query_string}"

def create_streamtape_monetized_link(video_id, api_key=None, api_login=None):
    """
    Create a Streamtape monetized link.
    
    Args:
        video_id: Streamtape video ID
        api_key: Streamtape API key (optional, falls back to env var)
        api_login: Streamtape API login (optional, falls back to env var)
        
    Returns:
        dict: Response with monetized link info or error
    """
    # Get API credentials
    api_key = api_key or os.environ.get("STREAMTAPE_KEY")
    api_login = api_login or os.environ.get("STREAMTAPE_LOGIN")
    
    if not api_key or not api_login:
        return {"error": "API credentials not available"}
    
    try:
        # Call Streamtape API
        url = "https://api.streamtape.com/file/dlticket"
        params = {
            "file": video_id,
            "login": api_login,
            "key": api_key
        }
        
        response = requests.get(url, params=params)
        if not response.ok:
            return {"error": f"API request failed: {response.status_code}"}
            
        data = response.json()
        if data.get("status") != 200:
            return {"error": f"API error: {data.get('msg', 'Unknown error')}"}
            
        # Get the ticket and wait time
        ticket = data.get("result", {}).get("ticket")
        wait = data.get("result", {}).get("wait_time", 0)
        
        if not ticket:
            return {"error": "No download ticket received"}
            
        # Wait if necessary (in production, this should be done asynchronously)
        if wait > 0:
            logger.info(f"Waiting {wait} seconds for ticket to be valid")
            # In real implementation, this would be handled by a task queue
            
        # Get the actual download link
        url = "https://api.streamtape.com/file/dl"
        params = {
            "file": video_id,
            "ticket": ticket,
            "login": api_login,
            "key": api_key
        }
        
        response = requests.get(url, params=params)
        if not response.ok:
            return {"error": f"Download link request failed: {response.status_code}"}
            
        data = response.json()
        if data.get("status") != 200:
            return {"error": f"Download link error: {data.get('msg', 'Unknown error')}"}
            
        # Return the monetized link
        return {
            "success": True,
            "link": data.get("result", {}).get("url"),
            "video_id": video_id
        }
        
    except Exception as e:
        logger.error(f"Error creating Streamtape monetized link: {e}")
        return {"error": str(e)}

def generate_revenue_report(db_session, platform_id=None, start_date=None, end_date=None):
    """
    Generate a revenue report for a platform and date range.
    
    Args:
        db_session: Database session
        platform_id: Optional platform ID to filter by
        start_date: Optional start date
        end_date: Optional end date
        
    Returns:
        dict: Revenue report data
    """
    try:
        # Import models here to avoid circular imports
        from models.monetization_tracking import LinkClick, Conversion, MonetizationLink
        
        # Set default date range if not provided
        if not end_date:
            end_date = datetime.utcnow()
        if not start_date:
            start_date = end_date - timedelta(days=30)
            
        # Build query for clicks
        clicks_query = db_session.query(LinkClick)
        clicks_query = clicks_query.join(MonetizationLink)
        clicks_query = clicks_query.filter(LinkClick.timestamp.between(start_date, end_date))
        
        if platform_id:
            clicks_query = clicks_query.filter(MonetizationLink.platform_id == platform_id)
            
        # Build query for conversions
        conversions_query = db_session.query(Conversion)
        conversions_query = conversions_query.join(MonetizationLink)
        conversions_query = conversions_query.filter(Conversion.timestamp.between(start_date, end_date))
        
        if platform_id:
            conversions_query = conversions_query.filter(MonetizationLink.platform_id == platform_id)
            
        # Get totals
        total_clicks = clicks_query.count()
        total_conversions = conversions_query.count()
        
        # Get revenue
        revenue_result = conversions_query.with_entities(
            Conversion.currency, 
            db_session.func.sum(Conversion.amount).label('total_amount'),
            db_session.func.sum(Conversion.commission).label('total_commission')
        ).group_by(Conversion.currency).all()
        
        # Format revenue by currency
        revenue_by_currency = {}
        for currency, amount, commission in revenue_result:
            revenue_by_currency[currency] = {
                'amount': float(amount) if amount else 0,
                'commission': float(commission) if commission else 0
            }
            
        # Calculate metrics
        cvr = (total_conversions / total_clicks * 100) if total_clicks > 0 else 0
        
        # Get commission in default currency (USD)
        total_commission = sum(
            data['commission'] 
            for currency, data in revenue_by_currency.items() 
            if currency == 'USD'
        )
        
        # Calculate EPC (Earnings Per Click)
        epc = total_commission / total_clicks if total_clicks > 0 else 0
        
        return {
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
            'platform_id': platform_id,
            'total_clicks': total_clicks,
            'total_conversions': total_conversions,
            'conversion_rate': cvr,
            'earnings_per_click': epc,
            'revenue': revenue_by_currency
        }
        
    except Exception as e:
        logger.error(f"Error generating revenue report: {e}")
        return {"error": str(e)}

def process_conversions_webhook(data, db_session):
    """
    Process webhooks from affiliate platforms for conversions.
    
    Args:
        data: Webhook payload data
        db_session: Database session
        
    Returns:
        dict: Result of processing
    """
    try:
        # Import models here to avoid circular imports
        from models.monetization_tracking import MonetizationLink, Conversion
        
        platform = data.get('platform')
        if not platform:
            return {"error": "Missing platform information"}
            
        # Process based on platform type
        if platform == 'amazon':
            return _process_amazon_conversion(data, db_session)
        elif platform == 'streamtape':
            return _process_streamtape_conversion(data, db_session)
        else:
            return {"error": f"Unsupported platform: {platform}"}
            
    except Exception as e:
        logger.error(f"Error processing conversion webhook: {e}")
        return {"error": str(e)}

def _process_amazon_conversion(data, db_session):
    """
    Process Amazon Associates conversion webhook.
    
    Args:
        data: Webhook payload data
        db_session: Database session
        
    Returns:
        dict: Result of processing
    """
    from models.monetization_tracking import MonetizationLink, Conversion
    
    # Extract data
    tracking_id = data.get('tracking_id')
    transaction_id = data.get('transaction_id')
    tag = data.get('tag')
    amount = data.get('amount')
    commission = data.get('commission')
    currency = data.get('currency', 'USD')
    
    if not all([tracking_id, transaction_id, amount]):
        return {"error": "Missing required conversion data"}
        
    # Find the link by tracking ID
    link = db_session.query(MonetizationLink).filter(
        MonetizationLink.url.like(f'%tracking_id={tracking_id}%')
    ).first()
    
    if not link:
        return {"error": f"No link found with tracking ID: {tracking_id}"}
        
    # Check if conversion already exists
    existing = db_session.query(Conversion).filter_by(
        transaction_id=transaction_id
    ).first()
    
    if existing:
        return {"message": "Conversion already recorded", "id": existing.id}
        
    # Create new conversion
    conversion = Conversion(
        link_id=link.id,
        transaction_id=transaction_id,
        amount=float(amount),
        commission=float(commission) if commission else None,
        currency=currency,
        status='pending',
        event_metadata={
            'platform': 'amazon',
            'tag': tag,
            'raw_data': data
        },
        timestamp=datetime.utcnow()
    )
    
    db_session.add(conversion)
    db_session.commit()
    
    return {
        "success": True,
        "id": conversion.id,
        "message": "Conversion recorded successfully"
    }

def _process_streamtape_conversion(data, db_session):
    """
    Process Streamtape conversion webhook.
    
    Args:
        data: Webhook payload data
        db_session: Database session
        
    Returns:
        dict: Result of processing
    """
    from models.monetization_tracking import MonetizationLink, Conversion
    
    # Extract data
    video_id = data.get('file_id')
    transaction_id = data.get('transaction_id')
    amount = data.get('amount')
    currency = data.get('currency', 'USD')
    
    if not all([video_id, transaction_id, amount]):
        return {"error": "Missing required conversion data"}
        
    # Find the link by video ID
    link = db_session.query(MonetizationLink).filter(
        MonetizationLink.url.like(f'%{video_id}%')
    ).first()
    
    if not link:
        return {"error": f"No link found with video ID: {video_id}"}
        
    # Check if conversion already exists
    existing = db_session.query(Conversion).filter_by(
        transaction_id=transaction_id
    ).first()
    
    if existing:
        return {"message": "Conversion already recorded", "id": existing.id}
        
    # Create new conversion
    conversion = Conversion(
        link_id=link.id,
        transaction_id=transaction_id,
        amount=float(amount),
        # Streamtape gives 15% commission by default
        commission=float(amount) * 0.15,
        currency=currency,
        status='approved',  # Streamtape conversions are pre-approved
        event_metadata={
            'platform': 'streamtape',
            'video_id': video_id,
            'raw_data': data
        },
        timestamp=datetime.utcnow()
    )
    
    db_session.add(conversion)
    db_session.commit()
    
    return {
        "success": True,
        "id": conversion.id,
        "message": "Conversion recorded successfully"
    }