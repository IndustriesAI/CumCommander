"""
Celery tasks for background processing
"""
from app.tasks.celery import make_celery
from app.tasks.video_tasks import (
    process_video_upload,
    optimize_video_content,
    fetch_external_videos,
    generate_video_thumbnail
)
from app.tasks.ai_tasks import (
    generate_seo_content,
    analyze_video_metadata,
    optimize_video_tags
)
from app.tasks.monetization_tasks import (
    process_payment,
    send_payment_confirmation,
    update_subscription_status
)

__all__ = [
    'make_celery',
    'process_video_upload',
    'optimize_video_content', 
    'fetch_external_videos',
    'generate_video_thumbnail',
    'generate_seo_content',
    'analyze_video_metadata',
    'optimize_video_tags',
    'process_payment',
    'send_payment_confirmation',
    'update_subscription_status'
]