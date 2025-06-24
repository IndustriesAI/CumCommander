"""
Cum Commander - Main Application Entry Point (Legacy Compatibility)
This module provides backward compatibility for the old main.py structure
New applications should use wsgi.py or the app factory pattern
"""
import os
from app import create_app

# Create application instance using factory pattern
app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)