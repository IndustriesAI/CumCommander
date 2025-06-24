"""
WSGI entry point for Cum Commander
"""
import os
from app import create_app

# Create application instance
app = create_app(os.environ.get('FLASK_ENV', 'production'))

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)