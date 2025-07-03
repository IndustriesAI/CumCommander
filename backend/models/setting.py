
"""
System settings model
"""
from datetime import datetime
from backend.app import db


class Setting(db.Model):
    """System settings"""
    __tablename__ = 'setting'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(64), unique=True, nullable=False)
    value = db.Column(db.Text)
    description = db.Column(db.Text)
    category = db.Column(db.String(32), default='general')  # general, monetization, video, etc.
    is_public = db.Column(db.Boolean, default=False)  # Can be accessed via API
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Setting {self.key}>'
    
    @classmethod
    def get(cls, key, default=None):
        """Get setting value by key"""
        setting = cls.query.filter_by(key=key).first()
        if setting:
            return setting.value
        return default
    
    @classmethod
    def set(cls, key, value, description=None, category='general'):
        """Set setting value"""
        setting = cls.query.filter_by(key=key).first()
        if not setting:
            setting = cls(key=key, description=description, category=category)
        
        setting.value = value
        setting.updated_at = datetime.utcnow()
        db.session.add(setting)
        db.session.commit()
        return setting
    
    @classmethod
    def get_by_category(cls, category):
        """Get all settings in a category"""
        return cls.query.filter_by(category=category).order_by(cls.key).all()
    
    @classmethod
    def get_public_settings(cls):
        """Get all public settings"""
        return cls.query.filter_by(is_public=True).order_by(cls.key).all()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'key': self.key,
            'value': self.value,
            'description': self.description,
            'category': self.category
        }
