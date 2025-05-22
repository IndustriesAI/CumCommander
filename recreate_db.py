"""
VibeStream - Database Recreation Script
This script recreates the database with the new model fields
"""
import os
import sqlite3
from main import app
from models import db

if __name__ == "__main__":
    with app.app_context():
        print("Recreating database...")
        
        # Get the database path from the app config
        db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
        
        # Remove the existing database file if it exists
        if db_path != ':memory:' and os.path.exists(db_path):
            print(f"Removing existing database at {db_path}")
            os.remove(db_path)
        
        # Create all tables from scratch
        print("Creating new database tables...")
        db.create_all()
        
        print("Database has been recreated successfully!")