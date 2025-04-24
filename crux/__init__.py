"""
VibeStream - Crux Framework
Central framework for video content processing and monetization
"""

# Import convenient access to social media components
from crux.social import (
    SocialManager,
    TwitterIntegration, 
    FacebookIntegration,
    AutoPostingManager,
    SchedulerService,
    get_social_manager,
    get_auto_posting_manager,
    create_scheduler_service
)

# Version information
__version__ = "0.8.0"
__author__ = "VibeStream Team"

# Convenience function to get a configured social manager
def get_social_manager_for_video(config=None):
    """Get a social manager configured for video content"""
    return get_social_manager(config)