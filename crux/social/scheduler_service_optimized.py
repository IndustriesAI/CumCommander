"""
VibeStream - Optimized Social Media Scheduler Service
This module provides an optimized scheduler for social media auto-posting tasks
"""

import time
import logging
import threading
import signal
import sys
import queue
import os
from typing import Dict, Any, Optional, List, Set, Callable
from datetime import datetime, timedelta

from .auto_posting_optimized import OptimizedAutoPostingManager

logger = logging.getLogger(__name__)

class OptimizedSchedulerService:
    """
    Optimized service to run scheduled social media tasks
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the optimized scheduler service
        
        Args:
            config (dict, optional): Configuration dictionary
        """
        self.config = config or {}
        self.auto_posting = OptimizedAutoPostingManager(config)
        self.is_running = False
        self.scheduler_thread = None
        self.worker_thread = None
        self.task_queue = queue.Queue()
        
        # Performance optimizations
        self.check_interval = self.config.get('scheduler_check_interval', 30)
        self.max_queue_size = self.config.get('max_queue_size', 100)
        self.last_cleanup_time = 0
        self.cleanup_interval = 24 * 60 * 60  # 24 hours in seconds
        
        # Service state tracking
        self.stats = {
            'tasks_processed': 0,
            'errors': 0,
            'last_run_time': 0,
            'avg_processing_time': 0
        }
        
        # Register signal handlers for clean shutdown
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)
        
        # Set up state directory
        self.state_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        if not os.path.exists(self.state_dir):
            os.makedirs(self.state_dir)
            
        logger.info("Optimized scheduler service initialized")
    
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
            return False
        
        self.is_running = True
        
        # Start scheduler thread
        self.scheduler_thread = threading.Thread(
            target=self._run_scheduler, 
            daemon=True,
            name="scheduler-thread"
        )
        self.scheduler_thread.start()
        
        # Start worker thread
        self.worker_thread = threading.Thread(
            target=self._process_tasks, 
            daemon=True,
            name="worker-thread"
        )
        self.worker_thread.start()
        
        logger.info("Optimized scheduler service started")
        return True
    
    def stop(self):
        """
        Stop the scheduler service
        """
        if not self.is_running:
            logger.warning("Scheduler service not running")
            return False
        
        logger.info("Stopping scheduler service...")
        self.is_running = False
        
        # Clear the task queue and add a sentinel to unblock worker
        with self.task_queue.mutex:
            self.task_queue.queue.clear()
        self.task_queue.put(None)  # Sentinel value
        
        # Wait for threads to terminate
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5.0)
            if self.scheduler_thread.is_alive():
                logger.warning("Scheduler thread did not terminate gracefully")
        
        if self.worker_thread:
            self.worker_thread.join(timeout=5.0)
            if self.worker_thread.is_alive():
                logger.warning("Worker thread did not terminate gracefully")
        
        logger.info("Scheduler service stopped")
        return True
    
    def _run_scheduler(self):
        """
        Run the scheduler loop to check for pending tasks
        """
        logger.info("Scheduler loop started")
        
        while self.is_running:
            try:
                start_time = time.time()
                
                # Check for pending scheduled posts
                self._enqueue_task(self._check_scheduled_posts)
                
                # Periodic cleanup of old posts
                current_time = time.time()
                if current_time - self.last_cleanup_time > self.cleanup_interval:
                    self._enqueue_task(self._cleanup_old_data)
                    self.last_cleanup_time = current_time
                
                # Update stats
                self.stats['last_run_time'] = int((time.time() - start_time) * 1000)  # Store in milliseconds as integer
                
                # Sleep with interruption support
                sleep_until = time.time() + self.check_interval
                while self.is_running and time.time() < sleep_until:
                    time.sleep(0.1)
                    
            except Exception as e:
                logger.error(f"Error in scheduler loop: {e}")
                self.stats['errors'] += 1
                time.sleep(self.check_interval)  # Sleep and retry
        
        logger.info("Scheduler loop exited")
    
    def _process_tasks(self):
        """
        Process tasks from the queue
        """
        logger.info("Task processor started")
        
        while self.is_running:
            try:
                # Get task from queue with timeout
                task = self.task_queue.get(timeout=1.0)
                
                # Check for sentinel value
                if task is None:
                    if not self.is_running:
                        break
                    continue
                
                # Process task
                start_time = time.time()
                
                try:
                    task()
                    self.stats['tasks_processed'] += 1
                except Exception as e:
                    logger.error(f"Error processing task: {e}")
                    self.stats['errors'] += 1
                
                # Update average processing time (convert to milliseconds as integer)
                process_time = time.time() - start_time
                process_time_ms = int(process_time * 1000)
                
                if self.stats['tasks_processed'] == 1:
                    self.stats['avg_processing_time'] = process_time_ms
                else:
                    self.stats['avg_processing_time'] = int(
                        (self.stats['avg_processing_time'] * (self.stats['tasks_processed'] - 1) + process_time_ms) / 
                        self.stats['tasks_processed']
                    )
                
                # Mark task as done
                self.task_queue.task_done()
                
            except queue.Empty:
                # No tasks in queue, just continue
                pass
            except Exception as e:
                logger.error(f"Unexpected error in task processor: {e}")
                self.stats['errors'] += 1
        
        logger.info("Task processor exited")
    
    def _enqueue_task(self, task: Callable, *args, **kwargs):
        """
        Enqueue a task with arguments
        
        Args:
            task: Function to call
            *args, **kwargs: Arguments to pass to the function
        """
        if self.task_queue.qsize() >= self.max_queue_size:
            logger.warning(f"Task queue full ({self.task_queue.qsize()} items), skipping task")
            return False
        
        # Create a closure to wrap the task with its arguments
        def task_wrapper():
            return task(*args, **kwargs)
        
        self.task_queue.put(task_wrapper)
        return True
    
    def _check_scheduled_posts(self):
        """
        Check for and execute pending scheduled posts
        """
        logger.debug("Checking for pending scheduled posts")
        
        try:
            result = self.auto_posting.execute_pending_posts()
            
            if result.get("executed_count", 0) > 0:
                logger.info(f"Executed {result.get('executed_count')} scheduled posts")
            
            if result.get("failed_count", 0) > 0:
                logger.warning(f"Failed to execute {result.get('failed_count')} scheduled posts")
                
        except Exception as e:
            logger.error(f"Error checking scheduled posts: {e}")
    
    def _cleanup_old_data(self):
        """
        Clean up old data
        """
        logger.info("Performing scheduled cleanup of old data")
        
        try:
            # Clean up old posts (older than 30 days)
            result = self.auto_posting.cleanup_old_posts(days_old=30)
            logger.info(f"Cleanup removed {result.get('removed_count', 0)} old posts")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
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
    
    def auto_post_new_video(self, video: Dict[str, Any], platforms: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Automatically post about a new video
        
        Args:
            video (dict): Video information
            platforms (list, optional): Platforms to post to
            
        Returns:
            dict: Status information
        """
        return self.auto_posting.auto_post_new_video(video, platforms)
    
    def create_auto_promotion_schedule(self, video: Dict[str, Any], platforms: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Create a full promotion schedule for a video
        
        Args:
            video (dict): Video information
            platforms (list, optional): Platforms to post to
            
        Returns:
            dict: Status information
        """
        return self.auto_posting.create_auto_promotion_schedule(video, platforms)
    
    def get_scheduled_posts(self, status: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all scheduled posts, optionally filtered by status
        
        Args:
            status (str, optional): Filter by status ('pending', 'completed', 'failed', 'cancelled')
            limit (int): Maximum number of posts to return
            
        Returns:
            list: List of scheduled posts
        """
        return self.auto_posting.get_scheduled_posts(status, limit)
    
    def cancel_scheduled_post(self, post_id: str) -> Dict[str, Any]:
        """
        Cancel a scheduled post
        
        Args:
            post_id (str): ID of the post to cancel
            
        Returns:
            dict: Status information
        """
        return self.auto_posting.cancel_scheduled_post(post_id)
    
    def bulk_cancel_scheduled_posts(self, post_ids: List[str]) -> Dict[str, Any]:
        """
        Cancel multiple scheduled posts
        
        Args:
            post_ids (list): IDs of posts to cancel
            
        Returns:
            dict: Status information
        """
        return self.auto_posting.bulk_cancel_scheduled_posts(post_ids)
    
    def get_service_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the scheduler service
        
        Returns:
            dict: Service statistics
        """
        stats = self.stats.copy()
        stats['is_running'] = self.is_running
        stats['queue_size'] = self.task_queue.qsize()
        stats['scheduler_check_interval'] = self.check_interval
        
        return stats
    
    @classmethod
    def create_service(cls, config: Optional[Dict[str, Any]] = None) -> 'OptimizedSchedulerService':
        """
        Factory method to create and start a scheduler service
        
        Args:
            config (dict, optional): Configuration dictionary
            
        Returns:
            OptimizedSchedulerService: Started scheduler service
        """
        service = cls(config)
        service.start()
        return service