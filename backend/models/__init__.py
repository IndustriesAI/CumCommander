"""
Models package initialization
"""
from backend.app import db
from datetime import datetime

# Import models to ensure they are registered with SQLAlchemy
from backend.models.user import User
from backend.models.video import Video, VideoMonetization
from backend.models.category import Category
from backend.models.processing_queue import ProcessingQueue
from backend.models.setting import Setting
from backend.models.monetization import MonetizationLink, Conversion, GeoTargeting

def init_db():
    """Initialize the database with required tables"""
    db.create_all()