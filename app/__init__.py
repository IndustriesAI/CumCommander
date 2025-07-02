
"""
VibeStream Main Application Module
Legacy app module for backward compatibility
"""
from .config import Config
from .models import *
from .tasks import *

__all__ = ['Config']
