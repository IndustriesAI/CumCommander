"""
Crux - Worker
Main processing worker for the Crux data aggregation framework
"""
import time
import logging
import schedule
import asyncio
from datetime import datetime, timedelta

from crux.config import crux_config
from crux.database import init_db
from crux.collectors.content_collector import fetch_new_videos
from crux.processors.video_processor import process_video_queue
from crux.analyzers.content_analyzer import analyze_content
from crux.analyzers.user_analyzer import analyze_user_behavior

# Configure logger
logger = logging.getLogger('crux.worker')


async def run_content_collection():
    """Run the content collection process"""
    logger.info("Starting content collection task")
    try:
        await fetch_new_videos()
        logger.info("Content collection task completed")
    except Exception as e:
        logger.error(f"Error in content collection task: {e}")


async def run_video_processing():
    """Run the video processing queue"""
    logger.info("Starting video processing task")
    try:
        await process_video_queue()
        logger.info("Video processing task completed")
    except Exception as e:
        logger.error(f"Error in video processing task: {e}")


async def run_content_analytics():
    """Run content analytics"""
    logger.info("Starting content analytics task")
    try:
        await analyze_content()
        logger.info("Content analytics task completed")
    except Exception as e:
        logger.error(f"Error in content analytics task: {e}")


async def run_user_analytics():
    """Run user behavior analytics"""
    logger.info("Starting user analytics task")
    try:
        await analyze_user_behavior()
        logger.info("User analytics task completed")
    except Exception as e:
        logger.error(f"Error in user analytics task: {e}")


def schedule_tasks():
    """Set up scheduled tasks"""
    # Video collection (every X hours)
    schedule.every(crux_config.VIDEO_FETCH_INTERVAL_HOURS).hours.do(
        lambda: asyncio.run(run_content_collection())
    )
    
    # Video processing (every hour)
    schedule.every(crux_config.VIDEO_PROCESSING_INTERVAL_HOURS).hours.do(
        lambda: asyncio.run(run_video_processing())
    )
    
    # Analytics (daily)
    schedule.every(crux_config.ANALYTICS_INTERVAL_HOURS).hours.do(
        lambda: asyncio.run(run_content_analytics())
    )
    
    # User analytics (daily)
    schedule.every(crux_config.ANALYTICS_INTERVAL_HOURS).hours.do(
        lambda: asyncio.run(run_user_analytics())
    )


def run_initial_tasks():
    """Run initial tasks on startup"""
    logger.info("Running initial tasks")
    
    # Initialize database
    init_db()
    
    # Run tasks
    asyncio.run(run_video_processing())
    

def main():
    """Main worker function"""
    logger.info("Starting Crux worker")
    
    # Run initial tasks
    run_initial_tasks()
    
    # Schedule regular tasks
    schedule_tasks()
    
    # Run tasks immediately if needed
    next_runs = {}
    for job in schedule.jobs:
        job_name = job.job_func.__name__
        next_run = job.next_run
        next_runs[job_name] = next_run
        logger.info(f"Next run for {job_name}: {next_run}")
    
    # Main loop
    logger.info("Entering main loop")
    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    main()