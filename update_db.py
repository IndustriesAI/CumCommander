"""
VibeStream - Database Update Script
This script updates the SQLite database schema to match the latest model definitions
"""
import os
import sqlite3
from flask import Flask
from models import db

# Create a minimal Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///instance/vibestream.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def update_video_table():
    """Update the video table with the new columns for Mirrored.to support"""
    # Connect to SQLite database
    conn = sqlite3.connect('instance/vibestream.db')
    cursor = conn.cursor()
    
    # Check if columns exist and add them if they don't
    columns_to_add = [
        ('description', 'TEXT'),
        ('slug', 'VARCHAR(250)'),
        ('streamtape_id', 'VARCHAR(100)'),
        ('streamtape_url', 'VARCHAR(500)'),
        ('doodstream_id', 'VARCHAR(100)'),
        ('doodstream_url', 'VARCHAR(500)'),
        ('mirrored_id', 'VARCHAR(100)'),
        ('mirrored_url', 'VARCHAR(500)'),
        ('mirrored_embed', 'TEXT'),
        ('seo_title', 'VARCHAR(200)'),
        ('seo_description', 'TEXT'),
        ('is_premium', 'BOOLEAN'),
        ('updated_at', 'DATETIME')
    ]
    
    for column_name, column_type in columns_to_add:
        # Check if column exists
        cursor.execute(f"PRAGMA table_info(video)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if column_name not in columns:
            print(f"Adding column {column_name} to video table")
            cursor.execute(f"ALTER TABLE video ADD COLUMN {column_name} {column_type}")
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    print("Video table updated successfully")

if __name__ == '__main__':
    with app.app_context():
        update_video_table()
        print("Database update completed")