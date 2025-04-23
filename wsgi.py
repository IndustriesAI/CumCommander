"""
WSGI entry point for the VibeStream application.
This file is loaded by gunicorn in the Start application workflow.
"""
from main import app as application

# This file is needed for gunicorn to find the application
# The variable name "application" is required by gunicorn's convention

if __name__ == "__main__":
    application.run()