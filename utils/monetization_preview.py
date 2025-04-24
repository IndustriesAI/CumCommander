"""
VibeStream - Monetization Preview Utility
This module provides functionality for the one-click monetization preview tool.
"""
import json
import logging
import datetime
from typing import Dict, List, Any, Optional, Tuple

# Configure logging
logger = logging.getLogger(__name__)

# Revenue estimation constants
DEFAULT_CTR = 0.025  # 2.5% Click-through rate
DEFAULT_CVR = 0.03   # 3% Conversion rate
DEFAULT_CPC = 0.15   # $0.15 Cost per click
DEFAULT_EPC = 0.50   # $0.50 Earnings per click
DEFAULT_CPM = 3.50   # $3.50 Cost per mille (1000 impressions)
DEFAULT_VIDEO_COMPLETION_RATE = 0.45  # 45% of viewers watch to completion
DEFAULT_AD_FILL_RATE = 0.85  # 85% ad fill rate

# Platform-specific revenue calculations
PLATFORM_REVENUE_MODELS = {
    "amazon": {
        "display_name": "Amazon Associates",
        "ctr": 0.022,
        "cvr": 0.035,
        "epc": 0.65,
        "avg_order_value": 35.00,
        "commission_rate": 0.04,  # 4% commission
    },
    "streamtape": {
        "display_name": "Streamtape",
        "cpm": 2.75,
        "revenue_share": 0.65,  # 65% revenue share
        "ad_frequency": 2,  # Default ads per view
    },
    "doodstream": {
        "display_name": "DoodStream",
        "cpm": 3.25,
        "revenue_share": 0.70,  # 70% revenue share
        "ad_frequency": 2,  # Default ads per view
    },
    "adsense": {
        "display_name": "Google AdSense",
        "cpm": 4.50,
        "ctr": 0.018,
        "cpc": 0.25,
    }
}

# Country tier classifications (for revenue estimates)
COUNTRY_TIERS = {
    # Tier 1 - Highest value markets
    "tier1": {
        "countries": ["US", "CA", "GB", "AU", "DE", "FR", "JP", "NO", "SE", "DK", "CH", "NL", "FI"],
        "rate_multiplier": 1.0,
    },
    # Tier 2 - Mid-value markets
    "tier2": {
        "countries": ["IT", "ES", "NZ", "AE", "SG", "AT", "BE", "IE", "KR", "HK", "TW", "IL"],
        "rate_multiplier": 0.65,
    },
    # Tier 3 - Emerging markets
    "tier3": {
        "countries": ["BR", "MX", "AR", "CL", "TR", "RU", "PL", "IN", "MY", "TH", "PH", "ZA", "SA"],
        "rate_multiplier": 0.35,
    },
    # Tier 4 - Lower value markets
    "tier4": {
        "countries": ["ID", "VN", "EG", "MA", "NG", "KE", "PK", "BD", "UA", "RO", "BG"],
        "rate_multiplier": 0.15,
    },
}

def get_country_tier(country_code: str) -> Tuple[str, float]:
    """
    Get the tier and rate multiplier for a country code.
    
    Args:
        country_code: ISO country code
        
    Returns:
        Tuple of (tier_name, rate_multiplier)
    """
    country_code = country_code.upper() if country_code else "UNKNOWN"
    
    for tier, data in COUNTRY_TIERS.items():
        if country_code in data["countries"]:
            return tier, data["rate_multiplier"]
    
    # Default to tier 4 for countries not in our list
    return "tier4", COUNTRY_TIERS["tier4"]["rate_multiplier"]

def estimate_views_by_country(total_views: int, country_distribution: Optional[Dict[str, float]] = None) -> Dict[str, int]:
    """
    Estimate views distribution by country based on provided distribution or default pattern.
    
    Args:
        total_views: Total number of views
        country_distribution: Optional dictionary mapping country codes to percentage of views
        
    Returns:
        Dictionary mapping country codes to estimated view counts
    """
    if not country_distribution:
        # Default country distribution if none provided (based on typical video platform traffic)
        country_distribution = {
            "US": 0.25,  # 25% from US
            "GB": 0.08,
            "CA": 0.07,
            "AU": 0.05,
            "DE": 0.05,
            "IN": 0.10,
            "BR": 0.05,
            "JP": 0.03,
            "FR": 0.03,
            "MX": 0.03,
            "ES": 0.02,
            "IT": 0.02,
            "RU": 0.03,
            "KR": 0.02,
            "OTHER": 0.17,  # Remaining from other countries
        }
    
    result = {}
    for country, percentage in country_distribution.items():
        result[country] = int(total_views * percentage)
    
    return result

def calculate_ad_revenue(
    views: int, 
    duration: int, 
    platform: str = "streamtape",
    ad_frequency: int = 2,
    country_distribution: Optional[Dict[str, float]] = None
) -> Dict[str, Any]:
    """
    Calculate estimated ad revenue for a video.
    
    Args:
        views: Total number of views
        duration: Video duration in seconds
        platform: Monetization platform ID
        ad_frequency: Number of ads per view
        country_distribution: Optional dictionary mapping country codes to percentage of views
        
    Returns:
        Dictionary with revenue estimates and metrics
    """
    # Get platform-specific parameters
    platform_data = PLATFORM_REVENUE_MODELS.get(
        platform, PLATFORM_REVENUE_MODELS["streamtape"]
    )
    
    # Distribute views by country
    views_by_country = estimate_views_by_country(views, country_distribution)
    
    # Calculate weighted revenue based on country tiers
    total_impressions = 0
    total_revenue = 0.0
    
    for country, country_views in views_by_country.items():
        _, rate_multiplier = get_country_tier(country)
        
        # Calculate ad impressions based on frequency and completion rate
        impressions = country_views * ad_frequency * DEFAULT_VIDEO_COMPLETION_RATE * DEFAULT_AD_FILL_RATE
        
        # Calculate revenue using CPM model
        country_revenue = (impressions / 1000) * platform_data.get("cpm", DEFAULT_CPM) * rate_multiplier
        
        total_impressions += impressions
        total_revenue += country_revenue
    
    # Apply platform revenue share if applicable
    if "revenue_share" in platform_data:
        total_revenue *= platform_data["revenue_share"]
    
    return {
        "platform": platform,
        "platform_name": platform_data.get("display_name", platform.title()),
        "views": views,
        "ad_impressions": int(total_impressions),
        "ad_frequency": ad_frequency,
        "estimated_daily_revenue": round(total_revenue / 30, 2),  # Assuming monthly views
        "estimated_monthly_revenue": round(total_revenue, 2),
        "estimated_annual_revenue": round(total_revenue * 12, 2),
        "video_duration": duration,
    }

def calculate_affiliate_revenue(
    views: int,
    platform: str = "amazon",
    country_distribution: Optional[Dict[str, float]] = None
) -> Dict[str, Any]:
    """
    Calculate estimated affiliate revenue for a video.
    
    Args:
        views: Total number of views
        platform: Monetization platform ID
        country_distribution: Optional dictionary mapping country codes to percentage of views
        
    Returns:
        Dictionary with revenue estimates and metrics
    """
    # Get platform-specific parameters
    platform_data = PLATFORM_REVENUE_MODELS.get(
        platform, PLATFORM_REVENUE_MODELS["amazon"]
    )
    
    # Distribute views by country
    views_by_country = estimate_views_by_country(views, country_distribution)
    
    # Calculate weighted revenue based on country tiers
    total_clicks = 0
    total_conversions = 0
    total_revenue = 0.0
    
    for country, country_views in views_by_country.items():
        _, rate_multiplier = get_country_tier(country)
        
        # Calculate clicks and conversions
        ctr = platform_data.get("ctr", DEFAULT_CTR) * rate_multiplier
        cvr = platform_data.get("cvr", DEFAULT_CVR) * rate_multiplier
        
        clicks = country_views * ctr
        conversions = clicks * cvr
        
        # Calculate revenue
        avg_order_value = platform_data.get("avg_order_value", 0)
        commission_rate = platform_data.get("commission_rate", 0)
        
        country_revenue = conversions * avg_order_value * commission_rate
        
        total_clicks += clicks
        total_conversions += conversions
        total_revenue += country_revenue
    
    return {
        "platform": platform,
        "platform_name": platform_data.get("display_name", platform.title()),
        "views": views,
        "estimated_clicks": int(total_clicks),
        "estimated_conversions": int(total_conversions),
        "average_order_value": platform_data.get("avg_order_value", 0),
        "commission_rate": platform_data.get("commission_rate", 0),
        "estimated_daily_revenue": round(total_revenue / 30, 2),  # Assuming monthly views
        "estimated_monthly_revenue": round(total_revenue, 2),
        "estimated_annual_revenue": round(total_revenue * 12, 2),
    }

def generate_monetization_preview(
    video_id: int,
    views: int,
    duration_seconds: int,
    category_id: Optional[int] = None,
    country_distribution: Optional[Dict[str, float]] = None,
    platforms: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Generate a comprehensive monetization preview for a video.
    
    Args:
        video_id: Video ID
        views: Number of views (monthly)
        duration_seconds: Video duration in seconds
        category_id: Optional category ID
        country_distribution: Optional custom country distribution
        platforms: Optional list of platform IDs to include
        
    Returns:
        Dictionary with complete monetization preview data
    """
    if not platforms:
        platforms = ["streamtape", "amazon", "doodstream", "adsense"]
    
    results = {
        "video_id": video_id,
        "views": views,
        "duration": duration_seconds,
        "duration_formatted": format_duration(duration_seconds),
        "category_id": category_id,
        "date_generated": datetime.datetime.utcnow().isoformat(),
        "estimates": [],
        "total": {
            "estimated_daily_revenue": 0,
            "estimated_monthly_revenue": 0,
            "estimated_annual_revenue": 0,
        }
    }
    
    # Generate estimates for each platform
    for platform in platforms:
        platform_data = PLATFORM_REVENUE_MODELS.get(platform, {})
        
        if not platform_data:
            continue
            
        # Choose appropriate calculation method based on platform type
        if platform in ["amazon"]:
            estimate = calculate_affiliate_revenue(
                views=views,
                platform=platform,
                country_distribution=country_distribution
            )
        else:
            # Ad-based platforms
            estimate = calculate_ad_revenue(
                views=views,
                duration=duration_seconds,
                platform=platform,
                country_distribution=country_distribution
            )
        
        # Add to results
        results["estimates"].append(estimate)
        
        # Update totals
        results["total"]["estimated_daily_revenue"] += estimate["estimated_daily_revenue"]
        results["total"]["estimated_monthly_revenue"] += estimate["estimated_monthly_revenue"]
        results["total"]["estimated_annual_revenue"] += estimate["estimated_annual_revenue"]
    
    # Round total values
    for key in results["total"]:
        results["total"][key] = round(results["total"][key], 2)
    
    return results

def format_duration(seconds: int) -> str:
    """
    Format duration in seconds to a human-readable format.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string (HH:MM:SS or MM:SS)
    """
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    else:
        return f"{minutes:02d}:{seconds:02d}"

def generate_chart_data(monetization_preview: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate chart-ready data from monetization preview results.
    
    Args:
        monetization_preview: Monetization preview data
        
    Returns:
        Dictionary with data formatted for charts
    """
    estimates = monetization_preview.get("estimates", [])
    
    chart_data = {
        "platforms": [],
        "monthly_revenue": [],
        "colors": [
            "#4CAF50", "#2196F3", "#FFC107", "#9C27B0", 
            "#F44336", "#00BCD4", "#FF9800", "#795548"
        ]
    }
    
    for i, estimate in enumerate(estimates):
        platform_name = estimate.get("platform_name", estimate.get("platform", "Unknown"))
        chart_data["platforms"].append(platform_name)
        chart_data["monthly_revenue"].append(estimate.get("estimated_monthly_revenue", 0))
    
    return chart_data