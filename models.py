import json
from datetime import datetime
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

def init_db():
    """Initialize the database with required tables"""
    db.create_all()

class User(UserMixin, db.Model):
    """User model for authentication and permissions"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Video(db.Model):
    """Video model for storing video metadata"""
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.String(64), nullable=False)
    source_platform = db.Column(db.String(32), nullable=False)
    title = db.Column(db.String(256), nullable=False)
    duration = db.Column(db.Integer)
    source_url = db.Column(db.String(512))
    thumbnail_url = db.Column(db.String(512))
    streamtape_url = db.Column(db.String(512))
    streamtape_id = db.Column(db.String(64))
    embed_code = db.Column(db.Text)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    tags = db.Column(db.Text)  # JSON string of tags
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    is_trending = db.Column(db.Boolean, default=False)
    
    category = db.relationship('Category', backref='videos')
    
    def get_tags(self):
        """Get tags as a list"""
        if self.tags:
            return json.loads(self.tags)
        return []
    
    def set_tags(self, tags_list):
        """Set tags from a list"""
        self.tags = json.dumps(tags_list)

class Category(db.Model):
    """Category model for organizing videos"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    slug = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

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

class Setting(db.Model):
    """System settings"""
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(64), unique=True, nullable=False)
    value = db.Column(db.Text)
    description = db.Column(db.Text)
    
    @classmethod
    def get(cls, key, default=None):
        """Get setting value by key"""
        setting = cls.query.filter_by(key=key).first()
        if setting:
            return setting.value
        return default
    
    @classmethod
    def set(cls, key, value, description=None):
        """Set setting value"""
        setting = cls.query.filter_by(key=key).first()
        if setting:
            setting.value = value
            if description:
                setting.description = description
        else:
            setting = cls(key=key, value=value, description=description)
            db.session.add(setting)
        db.session.commit()
