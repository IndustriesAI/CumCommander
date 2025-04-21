"""
Queue for video processing tasks
"""
from datetime import datetime

from backend.app import db


class ProcessingQueue(db.Model):
    """Queue for video processing tasks"""
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.String(64), nullable=False)
    source_platform = db.Column(db.String(32), nullable=False)
    source_url = db.Column(db.String(512))
    status = db.Column(db.String(32), default='pending')  # pending, processing, completed, failed
    error = db.Column(db.Text)
    attempts = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ProcessingQueue {self.id}: {self.source_id} ({self.status})>'