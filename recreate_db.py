"""
VibeStream - Database Recreation Script
This script recreates the database with the correct schema
"""
import os
import sqlite3
from flask import Flask
from models import db, User, Category, Video, Tag, ProcessingQueue, Setting
from models import create_default_categories, create_admin_user

# Create a minimal Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///instance/vibestream.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def recreate_database():
    """Drop and recreate all tables in the database"""
    with app.app_context():
        # Drop all tables
        db.drop_all()
        
        # Create all tables
        db.create_all()
        
        # Create default data
        create_default_categories()
        create_admin_user(username='admin', password='admin123', email='admin@example.com')
        
        print("Database has been recreated with the correct schema")

if __name__ == '__main__':
    recreate_database()