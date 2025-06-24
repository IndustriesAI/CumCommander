"""
Background processing and queue models
"""
from datetime import datetime
from app import db


class ProcessingQueue(db.Model):
    """Queue for background processing tasks"""
    __tablename__ = 'processing_queue'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(255), unique=True)  # Celery task ID
    task_type = db.Column(db.String(50), nullable=False)  # video_upload, content_fetch, ai_optimize
    status = db.Column(db.String(20), default='pending')  # pending, processing, completed, failed
    priority = db.Column(db.Integer, default=0)
    
    # Task data
    source = db.Column(db.String(50))  # eporner, streamtape, etc.
    video_id = db.Column(db.Integer, db.ForeignKey('videos.id'), nullable=True)
    task_metadata = db.Column(db.JSON)  # Task-specific data
    
    # Progress tracking
    progress = db.Column(db.Integer, default=0)  # 0-100%
    current_step = db.Column(db.String(100))
    error_message = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    
    # Relationships
    video = db.relationship('Video', backref='processing_tasks')
    
    def start_processing(self):
        """Mark task as started"""
        self.status = 'processing'
        self.started_at = datetime.utcnow()
        db.session.add(self)
    
    def complete_processing(self):
        """Mark task as completed"""
        self.status = 'completed'
        self.progress = 100
        self.completed_at = datetime.utcnow()
        db.session.add(self)
    
    def fail_processing(self, error_message):
        """Mark task as failed"""
        self.status = 'failed'
        self.error_message = error_message
        self.completed_at = datetime.utcnow()
        db.session.add(self)
    
    def update_progress(self, progress, current_step=None):
        """Update task progress"""
        self.progress = progress
        if current_step:
            self.current_step = current_step
        db.session.add(self)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'task_id': self.task_id,
            'task_type': self.task_type,
            'status': self.status,
            'progress': self.progress,
            'current_step': self.current_step,
            'error_message': self.error_message,
            'task_metadata': self.task_metadata,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    def __repr__(self):
        return f'<ProcessingQueue {self.task_type}:{self.status}>'