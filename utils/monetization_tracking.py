"""
VibeStream - Monetization Tracking Utilities
This module provides helper functions for monetization tracking.
"""
import os
import json
import hashlib
import urllib.parse
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def generate_tracking_id(video_id, platform_id, user_id=None, timestamp=None):
    """
    Generate a unique tracking ID for a monetization link.
    
    Args:
        video_id: ID of the video
        platform_id: ID of the monetization platform
        user_id: Optional user ID for personalized tracking
        timestamp: Optional timestamp, defaults to current time
        
    Returns:
        str: A unique tracking hash
    """
    if timestamp is None:
        timestamp = datetime.utcnow().isoformat()
    
    data = f"{video_id}:{platform_id}:{user_id or 'anonymous'}:{timestamp}"
    return hashlib.sha256(data.encode()).hexdigest()[:16]

def build_affiliate_url(base_url, tracking_id, affiliate_id, utm_params=None):
    """
    Build a complete affiliate URL with tracking parameters.
    
    Args:
        base_url: The base affiliate URL
        tracking_id: The generated tracking ID
        affiliate_id: The affiliate/publisher ID
        utm_params: Optional dict of UTM parameters
        
    Returns:
        str: The complete affiliate URL with tracking
    """
    # Parse the original URL
    parsed_url = urllib.parse.urlparse(base_url)
    query_params = dict(urllib.parse.parse_qsl(parsed_url.query))
    
    # Add affiliate ID to the appropriate parameter
    query_params['pubid'] = affiliate_id
    query_params['tracking_id'] = tracking_id
    
    # Add UTM parameters if provided
    if utm_params:
        for key, value in utm_params.items():
            if key.startswith('utm_'):
                query_params[key] = value
    
    # Rebuild the URL
    new_query = urllib.parse.urlencode(query_params)
    url_parts = list(parsed_url)
    url_parts[4] = new_query
    
    return urllib.parse.urlunparse(url_parts)

def parse_geo_targeting(geo_rules):
    """
    Parse and validate geo-targeting rules.
    
    Args:
        geo_rules: A list of geo-targeting rules in JSON format
        
    Returns:
        list: Validated and normalized geo-targeting rules
    """
    normalized_rules = []
    
    if isinstance(geo_rules, str):
        try:
            geo_rules = json.loads(geo_rules)
        except json.JSONDecodeError:
            logger.error("Invalid geo-targeting rules JSON")
            return []
    
    if not isinstance(geo_rules, list):
        logger.error("Geo-targeting rules must be a list")
        return []
    
    for rule in geo_rules:
        if not isinstance(rule, dict):
            logger.warning("Skipping invalid geo rule: not a dictionary")
            continue
            
        normalized_rule = {
            "country_code": rule.get("country_code", "").upper(),
            "region": rule.get("region", ""),
            "city": rule.get("city", ""),
            "postal_code": rule.get("postal_code", ""),
            "priority": int(rule.get("priority", 0))
        }
        
        # Validate country code (must be 2 characters)
        if normalized_rule["country_code"] and len(normalized_rule["country_code"]) != 2:
            logger.warning(f"Invalid country code: {normalized_rule['country_code']}")
            normalized_rule["country_code"] = ""
            
        normalized_rules.append(normalized_rule)
    
    # Sort by priority (highest first)
    return sorted(normalized_rules, key=lambda x: x["priority"], reverse=True)

def match_geo_target(geo_rules, user_geo):
    """
    Find the best matching geo-targeting rule for a user.
    
    Args:
        geo_rules: List of normalized geo-targeting rules
        user_geo: Dict containing user geo information
        
    Returns:
        dict: The best matching rule, or None if no match
    """
    if not geo_rules or not user_geo:
        return None
        
    user_country = user_geo.get("country_code", "").upper()
    user_region = user_geo.get("region", "")
    user_city = user_geo.get("city", "")
    user_postal = user_geo.get("postal_code", "")
    
    # First try to find an exact match
    for rule in geo_rules:
        country_match = not rule["country_code"] or rule["country_code"] == user_country
        region_match = not rule["region"] or rule["region"].lower() == user_region.lower()
        city_match = not rule["city"] or rule["city"].lower() == user_city.lower()
        postal_match = not rule["postal_code"] or rule["postal_code"] == user_postal
        
        if country_match and region_match and city_match and postal_match:
            return rule
    
    # Then try with just country and region
    for rule in geo_rules:
        country_match = not rule["country_code"] or rule["country_code"] == user_country
        region_match = not rule["region"] or rule["region"].lower() == user_region.lower()
        
        if country_match and region_match and not rule["city"] and not rule["postal_code"]:
            return rule
    
    # Finally, try with just country
    for rule in geo_rules:
        if rule["country_code"] == user_country and not rule["region"] and not rule["city"] and not rule["postal_code"]:
            return rule
    
    # Look for a catch-all rule (no geo criteria specified)
    for rule in geo_rules:
        if not rule["country_code"] and not rule["region"] and not rule["city"] and not rule["postal_code"]:
            return rule
    
    return None

def calculate_revenue_metrics(impressions, clicks, conversions, revenue):
    """
    Calculate key revenue metrics from raw data.
    
    Args:
        impressions: Number of impressions
        clicks: Number of clicks
        conversions: Number of conversions
        revenue: Total revenue amount
        
    Returns:
        dict: A dictionary containing calculated metrics
    """
    metrics = {
        "ctr": 0,  # Click-through rate
        "cvr": 0,  # Conversion rate
        "epc": 0,  # Earnings per click
        "ecpm": 0  # Earnings per thousand impressions
    }
    
    # Calculate CTR (Click-Through Rate)
    if impressions and impressions > 0:
        metrics["ctr"] = (clicks / impressions) * 100
        
    # Calculate CVR (Conversion Rate)
    if clicks and clicks > 0:
        metrics["cvr"] = (conversions / clicks) * 100
        
    # Calculate EPC (Earnings Per Click)
    if clicks and clicks > 0:
        metrics["epc"] = revenue / clicks
        
    # Calculate eCPM (Earnings Per Mille/Thousand Impressions)
    if impressions and impressions > 0:
        metrics["ecpm"] = (revenue / impressions) * 1000
        
    return metrics

def extract_device_info(user_agent_string):
    """
    Extract device, browser, and OS information from user agent string.
    This is a simplified version - a real implementation would use a library like user-agents.
    
    Args:
        user_agent_string: The user agent string from the request
        
    Returns:
        dict: Device information
    """
    info = {
        "device_type": "unknown",
        "browser": "unknown",
        "os": "unknown"
    }
    
    # Very simplified detection
    user_agent = user_agent_string.lower()
    
    # Device type detection
    if "mobile" in user_agent or "android" in user_agent or "iphone" in user_agent:
        info["device_type"] = "mobile"
    elif "ipad" in user_agent or "tablet" in user_agent:
        info["device_type"] = "tablet"
    else:
        info["device_type"] = "desktop"
    
    # Browser detection (simplified)
    if "chrome" in user_agent and "edge" not in user_agent:
        info["browser"] = "chrome"
    elif "firefox" in user_agent:
        info["browser"] = "firefox"
    elif "safari" in user_agent and "chrome" not in user_agent:
        info["browser"] = "safari"
    elif "edge" in user_agent:
        info["browser"] = "edge"
    elif "msie" in user_agent or "trident" in user_agent:
        info["browser"] = "ie"
    
    # OS detection (simplified)
    if "windows" in user_agent:
        info["os"] = "windows"
    elif "mac os" in user_agent:
        info["os"] = "macos"
    elif "linux" in user_agent and "android" not in user_agent:
        info["os"] = "linux"
    elif "android" in user_agent:
        info["os"] = "android"
    elif "iphone" in user_agent or "ipad" in user_agent:
        info["os"] = "ios"
    
    return info

def aggregate_revenue_by_period(data, period='daily'):
    """
    Aggregate revenue data by specified time period.
    
    Args:
        data: List of revenue data points with 'timestamp' and 'amount' fields
        period: Aggregation period ('hourly', 'daily', 'weekly', 'monthly')
        
    Returns:
        dict: Aggregated revenue data
    """
    aggregated = {}
    
    for item in data:
        if not isinstance(item, dict) or 'timestamp' not in item or 'amount' not in item:
            continue
            
        try:
            timestamp = item['timestamp']
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                
            amount = float(item['amount'])
            
            # Determine the period key
            if period == 'hourly':
                key = timestamp.strftime('%Y-%m-%d %H:00')
            elif period == 'daily':
                key = timestamp.strftime('%Y-%m-%d')
            elif period == 'weekly':
                # Get the start of the week (Monday)
                start_of_week = timestamp - timedelta(days=timestamp.weekday())
                key = start_of_week.strftime('%Y-%m-%d')
            elif period == 'monthly':
                key = timestamp.strftime('%Y-%m')
            else:
                key = timestamp.strftime('%Y-%m-%d')  # Default to daily
                
            # Add to the aggregated data
            if key not in aggregated:
                aggregated[key] = {
                    'period': key,
                    'total': 0,
                    'count': 0
                }
                
            aggregated[key]['total'] += amount
            aggregated[key]['count'] += 1
                
        except (ValueError, TypeError) as e:
            logger.error(f"Error processing revenue data: {e}")
            continue
    
    # Convert to list and sort by period
    result = list(aggregated.values())
    result.sort(key=lambda x: x['period'])
    
    return result