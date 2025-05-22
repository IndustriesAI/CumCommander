"""
VibeStream - Database Update Script
This script updates the database with the new model fields
"""
from main import app
from models import db

if __name__ == "__main__":
    with app.app_context():
        print("Updating database schema...")
        db.create_all()
        print("Database schema updated successfully!")