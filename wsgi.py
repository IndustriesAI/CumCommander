"""
VibeStream - WSGI Application Entry Point
"""
from app import app as application

# This allows Gunicorn to find the application
app = application

if __name__ == "__main__":
    application.run()