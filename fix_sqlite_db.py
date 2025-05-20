"""
VibeStream - SQLite Database Fix Script
This script recreates the SQLite database with the correct schema for Mirrored.to integration
"""
import os
import sqlite3
import shutil
from datetime import datetime

def backup_database():
    """Create a backup of the existing database"""
    db_path = 'instance/vibestream.db'
    backup_path = f'instance/vibestream_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
    
    if os.path.exists(db_path):
        shutil.copy2(db_path, backup_path)
        print(f"Created backup at {backup_path}")
    
    return True

def recreate_tables():
    """Drop and recreate the necessary tables with the correct schema"""
    # Connect to database
    conn = sqlite3.connect('instance/vibestream.db')
    cursor = conn.cursor()
    
    # Drop existing tables
    tables_to_drop = [
        'video', 'category', 'tag', 'video_tags', 'processing_queue', 'setting', 'user'
    ]
    
    for table in tables_to_drop:
        try:
            cursor.execute(f"DROP TABLE IF EXISTS {table}")
            print(f"Dropped table {table}")
        except sqlite3.Error as e:
            print(f"Error dropping table {table}: {e}")
    
    # Create tables with correct schema
    tables_schema = [
        # User table
        """
        CREATE TABLE user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(64) NOT NULL UNIQUE,
            email VARCHAR(120) NOT NULL UNIQUE,
            password_hash VARCHAR(256),
            is_admin BOOLEAN DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """,
        
        # Category table
        """
        CREATE TABLE category (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            slug VARCHAR(120) NOT NULL UNIQUE,
            description TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """,
        
        # Tag table
        """
        CREATE TABLE tag (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(50) NOT NULL UNIQUE,
            slug VARCHAR(70) NOT NULL UNIQUE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """,
        
        # Video table
        """
        CREATE TABLE video (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(200) NOT NULL,
            description TEXT,
            slug VARCHAR(250) UNIQUE,
            duration INTEGER,
            views INTEGER DEFAULT 0,
            likes INTEGER DEFAULT 0,
            thumbnail_url VARCHAR(500),
            video_url VARCHAR(500),
            embed_code TEXT,
            is_active BOOLEAN DEFAULT 1,
            is_featured BOOLEAN DEFAULT 0,
            is_premium BOOLEAN DEFAULT 0,
            is_trending BOOLEAN DEFAULT 0,
            original_source VARCHAR(100),
            original_id VARCHAR(100),
            source_url VARCHAR(500),
            streamtape_id VARCHAR(100),
            streamtape_url VARCHAR(500),
            doodstream_id VARCHAR(100),
            doodstream_url VARCHAR(500),
            mirrored_id VARCHAR(100),
            mirrored_url VARCHAR(500),
            mirrored_embed TEXT,
            seo_title VARCHAR(200),
            seo_description TEXT,
            category_id INTEGER,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES category (id)
        )
        """,
        
        # Video-Tag association table
        """
        CREATE TABLE video_tags (
            video_id INTEGER NOT NULL,
            tag_id INTEGER NOT NULL,
            PRIMARY KEY (video_id, tag_id),
            FOREIGN KEY (video_id) REFERENCES video (id),
            FOREIGN KEY (tag_id) REFERENCES tag (id)
        )
        """,
        
        # Processing Queue table
        """
        CREATE TABLE processing_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source VARCHAR(50) NOT NULL,
            video_id VARCHAR(100),
            video_url VARCHAR(500),
            status VARCHAR(50) DEFAULT 'pending',
            error TEXT,
            result_video_id INTEGER,
            video_metadata TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (result_video_id) REFERENCES video (id)
        )
        """,
        
        # Setting table
        """
        CREATE TABLE setting (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key VARCHAR(100) NOT NULL UNIQUE,
            value TEXT,
            description TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    ]
    
    for schema in tables_schema:
        try:
            cursor.execute(schema)
            print(f"Created table: {schema.split('CREATE TABLE')[1].split('(')[0].strip()}")
        except sqlite3.Error as e:
            print(f"Error creating table: {e}")
    
    # Create admin user
    cursor.execute("""
        INSERT INTO user (username, email, password_hash, is_admin)
        VALUES ('admin', 'admin@example.com', 'pbkdf2:sha256:600000$HVG3F4qA7rvO2qjg$7ec3c999d8e0f7686ded6780abe9ecbf50cc61e45f7d2de2efc6c9cf083e7fd9', 1)
    """)
    
    # Create default categories
    default_categories = [
        ('Featured', 'featured', 'Featured videos'),
        ('Popular', 'popular', 'Popular videos'),
        ('Newest', 'newest', 'Recently added videos'),
        ('Amateur', 'amateur', 'Amateur videos'),
        ('Asian', 'asian', 'Asian videos'),
        ('Big Tits', 'big-tits', 'Big Tits videos'),
        ('Blonde', 'blonde', 'Blonde videos'),
        ('Brunette', 'brunette', 'Brunette videos'),
        ('MILF', 'milf', 'MILF videos'),
        ('Teen', 'teen', 'Teen videos')
    ]
    
    for name, slug, description in default_categories:
        cursor.execute("""
            INSERT INTO category (name, slug, description, is_active)
            VALUES (?, ?, ?, 1)
        """, (name, slug, description))
    
    print("Created default categories")
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    return True

if __name__ == '__main__':
    # Backup existing database
    backup_database()
    
    # Recreate tables
    recreate_tables()
    
    print("Database has been recreated with the correct schema for Mirrored.to integration")