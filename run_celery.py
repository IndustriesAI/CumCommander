"""
VibeStream - Celery Worker Runner
This script starts the Celery worker for processing background tasks
"""
import os
import logging
from tasks import celery_app

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logger.info("Starting Celery worker...")
    
    # Set Celery broker URL from environment variable or use default
    broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
    logger.info(f"Using broker URL: {broker_url}")
    
    # Start worker with the specified queues
    celery_app.worker_main(
        argv=[
            'worker',
            '--loglevel=info',
            '--concurrency=2',
            '-Q', 'videos,ai,monetization',  # Specify queues to listen on
            '-n', 'vibestream_worker@%h'     # Worker name
        ]
    )