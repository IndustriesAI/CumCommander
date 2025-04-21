"""
Database base models and utilities
"""
from backend.app import db


class CRUDBase:
    """Base class for CRUD operations"""
    def __init__(self, model):
        self.model = model
    
    def get(self, id):
        """Get a single record by ID"""
        return self.model.query.get(id)
    
    def get_multi(self, skip=0, limit=100):
        """Get multiple records with pagination"""
        return self.model.query.offset(skip).limit(limit).all()
    
    def create(self, **data):
        """Create a new record"""
        obj = self.model(**data)
        db.session.add(obj)
        db.session.commit()
        return obj
    
    def update(self, id, **data):
        """Update an existing record"""
        obj = self.get(id)
        if obj:
            for key, value in data.items():
                setattr(obj, key, value)
            db.session.commit()
            return obj
        return None
    
    def remove(self, id):
        """Remove a record"""
        obj = self.get(id)
        if obj:
            db.session.delete(obj)
            db.session.commit()
            return True
        return False