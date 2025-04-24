"""
VibeStream - Social Media Integration
This module handles posting to various social media platforms
"""

from .social_manager import SocialManager
from .twitter_integration import TwitterIntegration
from .facebook_integration import FacebookIntegration
from .auto_posting import AutoPostingManager
from .scheduler_service import SchedulerService

# Factory function to get a configured social manager
def get_social_manager(config=None):
    return SocialManager(config)

# Factory function to get an auto-posting manager
def get_auto_posting_manager(config=None):
    return AutoPostingManager(config)

# Factory function to create and start a scheduler service
def create_scheduler_service(config=None):
    return SchedulerService.create_service(config)