"""
VibeStream - Manual Database Migration Script for PostgreSQL
This script provides a more controlled approach to creating tables
sequentially instead of relying on autogenerate for large schemas
"""
import os
import sys
import logging
from sqlalchemy import create_engine
from sqlalchemy.schema import CreateTable

from app import app, db
from models import User, Category, Video, Setting, ProcessingQueue
from models import MonetizationLink, GeoTargeting, VideoMonetization
from models import ViewEvent, EngagementEvent, ContentAnalytics, UserAnalytics

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("manual_migration")

def create_core_tables():
    """Create core tables manually"""
    with app.app_context():
        conn = db.engine.connect()
        
        # Create tables in dependency order
        logger.info("Creating users table...")
        conn.execute(CreateTable(User.__table__))
        
        logger.info("Creating categories table...")
        conn.execute(CreateTable(Category.__table__))
        
        logger.info("Creating videos table...")
        conn.execute(CreateTable(Video.__table__))
        
        logger.info("Creating settings table...")
        conn.execute(CreateTable(Setting.__table__))
        
        logger.info("Creating processing_queue table...")
        conn.execute(CreateTable(ProcessingQueue.__table__))
        
        conn.commit()
        conn.close()
        
        logger.info("Core tables created successfully.")

def create_monetization_tables():
    """Create monetization tables manually"""
    with app.app_context():
        conn = db.engine.connect()
        
        logger.info("Creating monetization_links table...")
        conn.execute(CreateTable(MonetizationLink.__table__))
        
        logger.info("Creating geo_targeting table...")
        conn.execute(CreateTable(GeoTargeting.__table__))
        
        logger.info("Creating video_monetization table...")
        conn.execute(CreateTable(VideoMonetization.__table__))
        
        conn.commit()
        conn.close()
        
        logger.info("Monetization tables created successfully.")

def create_analytics_tables():
    """Create analytics tables manually"""
    with app.app_context():
        conn = db.engine.connect()
        
        logger.info("Creating crux_view_events table...")
        conn.execute(CreateTable(ViewEvent.__table__))
        
        logger.info("Creating crux_engagement_events table...")
        conn.execute(CreateTable(EngagementEvent.__table__))
        
        logger.info("Creating crux_content_analytics table...")
        conn.execute(CreateTable(ContentAnalytics.__table__))
        
        logger.info("Creating crux_user_analytics table...")
        conn.execute(CreateTable(UserAnalytics.__table__))
        
        conn.commit()
        conn.close()
        
        logger.info("Analytics tables created successfully.")

def migrate_all():
    """Run all manual migrations"""
    try:
        create_core_tables()
        create_monetization_tables()
        create_analytics_tables()
        logger.info("All tables created successfully.")
    except Exception as e:
        logger.error(f"Error during migration: {e}")
        raise

if __name__ == "__main__":
    # Check for command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "core":
            create_core_tables()
        elif command == "monetization":
            create_monetization_tables()
        elif command == "analytics":
            create_analytics_tables()
        elif command == "all":
            migrate_all()
        else:
            print(f"Unknown command: {command}")
            print(f"Usage: python {sys.argv[0]} <core|monetization|analytics|all>")
            sys.exit(1)
    else:
        print(f"Usage: python {sys.argv[0]} <core|monetization|analytics|all>")