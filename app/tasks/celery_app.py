import os
from celery import Celery
from app.config import settings

celery_app = Celery(
    "video_platform",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "app.tasks.video_tasks",
        "app.tasks.social_tasks",
        "app.tasks.email_tasks",
        "app.tasks.monetization_tasks"
    ]
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour
    worker_max_tasks_per_child=1000,
    worker_prefetch_multiplier=1,
    worker_concurrency=os.cpu_count() or 4,
    broker_connection_retry_on_startup=True
)

# Configure periodic tasks (beat schedule)
celery_app.conf.beat_schedule = {
    "trending-videos-digest": {
        "task": "app.tasks.email_tasks.send_trending_videos_digest",
        "schedule": 86400.0,  # Once per day (in seconds)
        "options": {"expires": 3600}  # Expires after 1 hour
    }
}

# Make sure Redis connection works
@celery_app.task(name="app.tasks.celery_app.test_celery")
def test_celery():
    return "Celery is working!"