"""
Video processing tasks
"""
import os
import logging
import requests
from datetime import datetime, timedelta
from celery import current_task
from app.tasks.celery import make_celery
from app.models import db, Video, ProcessingQueue, Category
from api_client import EPornerClient

logger = logging.getLogger(__name__)
celery = make_celery()


@celery.task(bind=True, name='app.tasks.video_tasks.process_video_upload')
def process_video_upload(self, video_id, upload_data):
    """Process uploaded video file"""
    try:
        # Update task status
        queue_item = ProcessingQueue.query.filter_by(
            task_id=self.request.id
        ).first()
        if queue_item:
            queue_item.start_processing()
            db.session.commit()
        
        video = Video.query.get(video_id)
        if not video:
            raise ValueError(f"Video {video_id} not found")
        
        # Step 1: Upload to hosting providers
        self.update_state(state='PROGRESS', meta={'progress': 20, 'step': 'Uploading to StreamTape'})
        streamtape_url = upload_to_streamtape(upload_data['file_path'])
        video.streamtape_url = streamtape_url
        
        # Step 2: Upload to DoodStream
        self.update_state(state='PROGRESS', meta={'progress': 40, 'step': 'Uploading to DoodStream'})
        doodstream_url = upload_to_doodstream(upload_data['file_path'])
        video.doodstream_url = doodstream_url
        
        # Step 3: Upload to Mirrored.to
        self.update_state(state='PROGRESS', meta={'progress': 60, 'step': 'Uploading to Mirrored.to'})
        mirrored_url = upload_to_mirrored(upload_data['file_path'])
        video.mirrored_url = mirrored_url
        
        # Step 4: Generate thumbnail
        self.update_state(state='PROGRESS', meta={'progress': 80, 'step': 'Generating thumbnail'})
        thumbnail_url = generate_video_thumbnail.delay(video_id).get()
        video.thumbnail_url = thumbnail_url
        
        # Step 5: AI optimization
        self.update_state(state='PROGRESS', meta={'progress': 90, 'step': 'AI optimization'})
        from app.tasks.ai_tasks import generate_seo_content
        generate_seo_content.delay(video_id)
        
        # Final update
        video.is_processing = False
        video.is_active = True
        video.published_at = datetime.utcnow()
        db.session.commit()
        
        if queue_item:
            queue_item.complete_processing()
            db.session.commit()
        
        logger.info(f"Successfully processed video upload: {video_id}")
        return {'video_id': video_id, 'status': 'completed'}
        
    except Exception as e:
        logger.error(f"Error processing video upload {video_id}: {str(e)}")
        
        if queue_item:
            queue_item.fail_processing(str(e))
            db.session.commit()
        
        video = Video.query.get(video_id)
        if video:
            video.is_processing = False
            db.session.commit()
        
        raise


@celery.task(bind=True, name='app.tasks.video_tasks.fetch_external_videos')
def fetch_external_videos(self, source, search_params):
    """Fetch videos from external sources"""
    try:
        logger.info(f"Fetching videos from {source} with params: {search_params}")
        
        if source == 'eporner':
            client = EPornerClient()
            videos = client.search_videos(
                query=search_params.get('query', ''),
                category=search_params.get('category', ''),
                per_page=search_params.get('limit', 20)
            )
            
            processed_count = 0
            for video_data in videos:
                try:
                    # Check if video already exists
                    existing = Video.query.filter_by(
                        source='eporner',
                        source_id=video_data['id']
                    ).first()
                    
                    if existing:
                        continue
                    
                    # Create new video record
                    video = Video(
                        title=video_data['title'],
                        original_title=video_data['title'],
                        description=video_data.get('description', ''),
                        url=video_data['url'],
                        thumbnail_url=video_data.get('thumb', ''),
                        duration=video_data.get('duration', 0),
                        views=video_data.get('views', 0),
                        source='eporner',
                        source_id=video_data['id'],
                        is_processing=True
                    )
                    
                    # Set category if provided
                    if search_params.get('category_id'):
                        video.category_id = search_params['category_id']
                    
                    db.session.add(video)
                    db.session.flush()
                    
                    # Queue for AI optimization
                    from app.tasks.ai_tasks import generate_seo_content
                    generate_seo_content.delay(video.id)
                    
                    processed_count += 1
                    
                except Exception as e:
                    logger.error(f"Error processing video {video_data.get('id')}: {str(e)}")
                    continue
            
            db.session.commit()
            logger.info(f"Successfully fetched {processed_count} videos from {source}")
            return {'source': source, 'processed': processed_count}
            
    except Exception as e:
        logger.error(f"Error fetching videos from {source}: {str(e)}")
        raise


@celery.task(bind=True, name='app.tasks.video_tasks.generate_video_thumbnail')
def generate_video_thumbnail(self, video_id):
    """Generate thumbnail for video"""
    try:
        video = Video.query.get(video_id)
        if not video:
            raise ValueError(f"Video {video_id} not found")
        
        # Use existing thumbnail if available
        if video.thumbnail_url:
            return video.thumbnail_url
        
        # Generate thumbnail from video URL
        # This would integrate with video processing libraries
        # For now, return a placeholder
        thumbnail_url = f"https://via.placeholder.com/640x360?text=Video+{video_id}"
        
        video.thumbnail_url = thumbnail_url
        db.session.commit()
        
        return thumbnail_url
        
    except Exception as e:
        logger.error(f"Error generating thumbnail for video {video_id}: {str(e)}")
        raise


@celery.task(name='app.tasks.video_tasks.cleanup_expired_sessions')
def cleanup_expired_sessions():
    """Clean up expired processing queue items"""
    try:
        expired_cutoff = datetime.utcnow() - timedelta(hours=24)
        
        expired_items = ProcessingQueue.query.filter(
            ProcessingQueue.status.in_(['pending', 'processing']),
            ProcessingQueue.created_at < expired_cutoff
        ).all()
        
        for item in expired_items:
            item.status = 'failed'
            item.error_message = 'Task expired after 24 hours'
            item.completed_at = datetime.utcnow()
        
        db.session.commit()
        logger.info(f"Cleaned up {len(expired_items)} expired queue items")
        
    except Exception as e:
        logger.error(f"Error cleaning up expired sessions: {str(e)}")


@celery.task(name='app.tasks.video_tasks.update_video_analytics')
def update_video_analytics():
    """Update video analytics and trending status"""
    try:
        # Calculate trending videos based on recent views
        recent_cutoff = datetime.utcnow() - timedelta(days=7)
        
        # Reset trending status
        Video.query.update({'is_trending': False})
        
        # Find top videos by views in last 7 days
        trending_videos = Video.query.filter(
            Video.is_active == True,
            Video.created_at >= recent_cutoff
        ).order_by(Video.views.desc()).limit(20).all()
        
        for video in trending_videos:
            video.is_trending = True
        
        db.session.commit()
        logger.info(f"Updated trending status for {len(trending_videos)} videos")
        
    except Exception as e:
        logger.error(f"Error updating video analytics: {str(e)}")


def upload_to_streamtape(file_path):
    """Upload video to StreamTape"""
    # Implementation would use StreamTape API
    # For now, return mock URL
    return f"https://streamtape.com/v/mock_{os.path.basename(file_path)}"


def upload_to_doodstream(file_path):
    """Upload video to DoodStream"""
    # Implementation would use DoodStream API
    # For now, return mock URL
    return f"https://doodstream.com/v/mock_{os.path.basename(file_path)}"


def upload_to_mirrored(file_path):
    """Upload video to Mirrored.to"""
    # Implementation would use Mirrored.to API
    # For now, return mock URL
    return f"https://mirrored.to/v/mock_{os.path.basename(file_path)}"