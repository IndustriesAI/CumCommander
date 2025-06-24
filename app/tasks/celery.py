"""
Celery configuration and factory
"""
from celery import Celery
from app.config import Config


def make_celery(app=None):
    """Create and configure Celery instance"""
    celery = Celery(
        'cumcommander',
        broker=Config.CELERY_BROKER_URL,
        backend=Config.CELERY_RESULT_BACKEND,
        include=[
            'app.tasks.video_tasks',
            'app.tasks.ai_tasks', 
            'app.tasks.monetization_tasks'
        ]
    )
    
    # Configure Celery
    celery.conf.update(
        task_serializer=Config.CELERY_TASK_SERIALIZER,
        result_serializer=Config.CELERY_RESULT_SERIALIZER,
        accept_content=Config.CELERY_ACCEPT_CONTENT,
        timezone=Config.CELERY_TIMEZONE,
        enable_utc=Config.CELERY_ENABLE_UTC,
        
        # Task routing
        task_routes={
            'app.tasks.video_tasks.*': {'queue': 'video_processing'},
            'app.tasks.ai_tasks.*': {'queue': 'ai_processing'},
            'app.tasks.monetization_tasks.*': {'queue': 'payments'},
        },
        
        # Task execution settings
        task_always_eager=False,
        task_eager_propagates=True,
        task_reject_on_worker_lost=True,
        task_acks_late=True,
        worker_prefetch_multiplier=1,
        
        # Result settings
        result_expires=3600,
        result_persistent=True,
        
        # Worker settings
        worker_max_tasks_per_child=1000,
        worker_disable_rate_limits=False,
        
        # Beat settings (for scheduled tasks)
        beat_schedule={
            'cleanup-expired-sessions': {
                'task': 'app.tasks.video_tasks.cleanup_expired_sessions',
                'schedule': 3600.0,  # Every hour
            },
            'update-video-analytics': {
                'task': 'app.tasks.video_tasks.update_video_analytics', 
                'schedule': 1800.0,  # Every 30 minutes
            },
            'process-subscription-renewals': {
                'task': 'app.tasks.monetization_tasks.process_subscription_renewals',
                'schedule': 86400.0,  # Daily
            },
        }
    )
    
    # Update task base class for Flask app context
    if app:
        class ContextTask(celery.Task):
            """Make celery tasks work with Flask app context"""
            def __call__(self, *args, **kwargs):
                with app.app_context():
                    return self.run(*args, **kwargs)
        
        celery.Task = ContextTask
    
    return celery