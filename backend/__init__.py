
"""
VibeStream Backend Module
Main backend package initialization
"""
from .app import create_app, db, login_manager

__version__ = "1.0.0"
__all__ = ['create_app', 'db', 'login_manager']
