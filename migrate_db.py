"""
VibeStream - Database Migration Script
This script updates the database schema to match the latest model definitions
"""
import os
import sqlite3
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database file path
DB_PATH = "vibestream.db"

def check_table_exists(cursor, table_name):
    """Check if a table exists in the database"""
    cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'")
    return cursor.fetchone() is not None

def check_column_exists(cursor, table_name, column_name):
    """Check if a column exists in a table"""
    try:
        cursor.execute(f"SELECT {column_name} FROM {table_name} LIMIT 1")
        return True
    except sqlite3.OperationalError:
        return False

def migrate_database():
    """Update database schema to match the latest model definitions"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Create categories table if it doesn't exist
        if not check_table_exists(cursor, 'categories'):
            logger.info("Creating categories table...")
            cursor.execute('''
            CREATE TABLE categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(100) NOT NULL,
                slug VARCHAR(100) NOT NULL UNIQUE,
                description TEXT,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')
            
            # Add some default categories
            categories = [
                ('Amateur', 'amateur', 'Amateur videos category'),
                ('Professional', 'professional', 'Professional videos category'),
                ('Featured', 'featured', 'Featured videos category'),
                ('Entertainment', 'entertainment', 'Entertainment videos'),
                ('Education', 'education', 'Educational videos')
            ]
            
            cursor.executemany(
                'INSERT INTO categories (name, slug, description) VALUES (?, ?, ?)',
                categories
            )
            
            logger.info(f"Added {len(categories)} default categories")
        
        # Update videos table with new columns
        if check_table_exists(cursor, 'simple_videos'):
            for column_def in [
                ('is_active', 'BOOLEAN DEFAULT 1'),
                ('is_premium', 'BOOLEAN DEFAULT 0'),
                ('category_id', 'INTEGER'),
                ('seo_title', 'VARCHAR(255)'),
                ('seo_description', 'TEXT'),
                ('created_at', 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP'),
                ('updated_at', 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
            ]:
                column_name, column_type = column_def
                
                if not check_column_exists(cursor, 'simple_videos', column_name):
                    logger.info(f"Adding column {column_name} to simple_videos table...")
                    cursor.execute(f"ALTER TABLE simple_videos ADD COLUMN {column_name} {column_type}")
        
        conn.commit()
        logger.info("Database migration completed successfully")
    
    except Exception as e:
        conn.rollback()
        logger.error(f"Error during database migration: {e}")
    
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()