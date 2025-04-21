"""
System settings model
"""
from backend.app import db


class Setting(db.Model):
    """System settings"""
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(64), unique=True, nullable=False)
    value = db.Column(db.Text)
    description = db.Column(db.Text)
    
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
    def set(cls, key, value, description=None):
        """Set setting value"""
        setting = cls.query.filter_by(key=key).first()
        if not setting:
            setting = cls(key=key, description=description)
        
        setting.value = value
        db.session.add(setting)
        db.session.commit()
        return setting