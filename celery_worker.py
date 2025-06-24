#!/usr/bin/env python
"""
Celery worker entry point for Cum Commander
"""
import os
from app import create_app
from app.tasks.celery import make_celery

# Create Flask app
app = create_app(os.environ.get('FLASK_ENV', 'production'))

# Create Celery instance
celery = make_celery(app)

if __name__ == '__main__':
    # Start worker
    celery.start()