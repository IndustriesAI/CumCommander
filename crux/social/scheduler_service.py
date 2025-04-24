"""
VibeStream - Social Media Scheduler Service
This module runs the scheduler for auto-posting and other timed social media tasks
"""

import time
import logging
import threading
import signal
import sys
from typing import Dict, Any, Optional, List

from .auto_posting import AutoPostingManager

logger = logging.getLogger(__name__)

class SchedulerService:
    """
    Service to run scheduled social media tasks
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the scheduler service
        
        Args:
            config (dict, optional): Configuration dictionary
        """
        self.config = config or {}
        self.auto_posting = AutoPostingManager(config)
        self.is_running = False
        self.thread = None
        
        # Interval in seconds to check for pending tasks
        self.check_interval = self.config.get('scheduler_check_interval', 30)
        
        # Register signal handlers for clean shutdown
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)
        
        logger.info("Scheduler service initialized")
    
    def _handle_shutdown(self, signum, frame):
        """
        Handle shutdown signals
        """
        logger.info(f"Received signal {signum}, shutting down scheduler service")
        self.stop()
        sys.exit(0)
    
    def start(self):
        """
        Start the scheduler service
        """
        if self.is_running:
            logger.warning("Scheduler service already running")
            return
        
        self.is_running = True
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()
        
        logger.info("Scheduler service started")
        return True
    
    def stop(self):
        """
        Stop the scheduler service
        """
        if not self.is_running:
            logger.warning("Scheduler service not running")
            return
        
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=5.0)
            if self.thread.is_alive():
                logger.warning("Scheduler thread did not terminate gracefully")
        
        logger.info("Scheduler service stopped")
        return True
    
    def _run_scheduler(self):
        """
        Run the scheduler loop
        """
        logger.info("Scheduler loop started")
        
        while self.is_running:
            try:
                # Run any pending scheduled tasks
                self.auto_posting.run_pending_tasks()
                
                # Sleep for the check interval
                for _ in range(int(self.check_interval / 0.1)):
                    if not self.is_running:
                        break
                    time.sleep(0.1)
                    
            except Exception as e:
                logger.error(f"Error in scheduler loop: {e}")
                time.sleep(self.check_interval)  # Sleep and retry
        
        logger.info("Scheduler loop exited")
    
    def schedule_post(self, content: Dict[str, Any], scheduled_time: str, platforms: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Schedule a post
        
        Args:
            content (dict): Content to post
            scheduled_time (str): ISO format timestamp for when to post
            platforms (list, optional): Platforms to post to
            
        Returns:
            dict: Status information
        """
        return self.auto_posting.schedule_post(content, scheduled_time, platforms)
    
    def auto_post_new_video(self, video: Dict[str, Any]) -> Dict[str, Any]:
        """
        Automatically post about a new video
        
        Args:
            video (dict): Video information
            
        Returns:
            dict: Status information
        """
        return self.auto_posting.auto_post_new_video(video)
    
    def create_auto_promotion_schedule(self, video: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a full promotion schedule for a video
        
        Args:
            video (dict): Video information
            
        Returns:
            dict: Status information
        """
        return self.auto_posting.create_auto_promotion_schedule(video)
    
    def get_scheduled_posts(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get all scheduled posts, optionally filtered by status
        
        Args:
            status (str, optional): Filter by status ('pending', 'completed', 'failed', 'cancelled')
            
        Returns:
            list: List of scheduled posts
        """
        return self.auto_posting.get_scheduled_posts(status)
    
    def cancel_scheduled_post(self, post_id: str) -> Dict[str, Any]:
        """
        Cancel a scheduled post
        
        Args:
            post_id (str): ID of the post to cancel
            
        Returns:
            dict: Status information
        """
        return self.auto_posting.cancel_scheduled_post(post_id)
    
    def add_template(self, template_type: str, template: str) -> Dict[str, Any]:
        """
        Add a new post template
        
        Args:
            template_type (str): Type of template (e.g., 'new_video', 'trending_video')
            template (str): Template text with placeholders
            
        Returns:
            dict: Status information
        """
        return self.auto_posting.add_template(template_type, template)
    
    @classmethod
    def create_service(cls, config: Optional[Dict[str, Any]] = None) -> 'SchedulerService':
        """
        Factory method to create and start a scheduler service
        
        Args:
            config (dict, optional): Configuration dictionary
            
        Returns:
            SchedulerService: Started scheduler service
        """
        service = cls(config)
        service.start()
        return service