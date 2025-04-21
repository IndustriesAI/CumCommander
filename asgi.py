"""
ASGI application for Gunicorn+Uvicorn workers
"""
from main import app

# For Gunicorn to work with FastAPI via uvicorn workers
application = app