
"""
Queue for video processing tasks
"""
from datetime import datetime

from backend.app import db


class ProcessingQueue(db.Model):
    """Queue for video processing tasks"""
    __tablename__ = 'processing_queue'
    
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.String(64), nullable=False)
    source_platform = db.Column(db.String(32), nullable=False)
    source_url = db.Column(db.String(512))
    status = db.Column(db.String(32), default='pending')  # pending, processing, completed, failed
    error = db.Column(db.Text)
    attempts = db.Column(db.Integer, default=0)
    max_attempts = db.Column(db.Integer, default=3)
    priority = db.Column(db.Integer, default=0)  # Higher number = higher priority
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<ProcessingQueue {self.id}: {self.source_id} ({self.status})>'
    
    def start_processing(self):
        """Mark task as started"""
        self.status = 'processing'
        self.started_at = datetime.utcnow()
        self.attempts += 1
        db.session.commit()
    
    def complete_processing(self):
        """Mark task as completed"""
        self.status = 'completed'
        self.completed_at = datetime.utcnow()
        db.session.commit()
    
    def fail_processing(self, error_message):
        """Mark task as failed"""
        self.status = 'failed'
        self.error = error_message
        self.completed_at = datetime.utcnow()
        db.session.commit()
    
    def retry_processing(self):
        """Reset task for retry if attempts remaining"""
        if self.attempts < self.max_attempts:
            self.status = 'pending'
            self.error = None
            self.started_at = None
            self.completed_at = None
            db.session.commit()
            return True
        return False
    
    @classmethod
    def get_next_pending(cls):
        """Get the next pending task with highest priority"""
        return cls.query.filter_by(status='pending').order_by(
            cls.priority.desc(), 
            cls.created_at.asc()
        ).first()
    
    @classmethod
    def get_queue_stats(cls):
        """Get queue statistics"""
        stats = {
            'total': cls.query.count(),
            'pending': cls.query.filter_by(status='pending').count(),
            'processing': cls.query.filter_by(status='processing').count(),
            'completed': cls.query.filter_by(status='completed').count(),
            'failed': cls.query.filter_by(status='failed').count()
        }
        return stats
