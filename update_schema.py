"""
VibeStream - PostgreSQL Schema Update Script
This script updates existing tables and creates missing ones
"""
import os
import sys
import logging
from sqlalchemy import text
from sqlalchemy.schema import CreateTable
import sqlalchemy.exc

from app import app, db
from models import User, Category, Video, Setting, ProcessingQueue
from models import MonetizationLink, GeoTargeting, VideoMonetization
from models import ViewEvent, EngagementEvent, ContentAnalytics, UserAnalytics

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("schema_update")

def create_missing_tables():
    """Create tables that don't exist yet"""
    with app.app_context():
        inspector = db.inspect(db.engine)
        existing_tables = inspector.get_table_names()
        
        # Define models to check (in order of dependencies)
        all_models = {
            "crux_view_events": ViewEvent,
            "crux_engagement_events": EngagementEvent,
            "crux_content_analytics": ContentAnalytics,
            "crux_user_analytics": UserAnalytics,
            "monetization_clicks": db.metadata.tables.get("monetization_clicks"),
            "monetization_conversions": db.metadata.tables.get("monetization_conversions"),
            "monetization_earnings": db.metadata.tables.get("monetization_earnings"),
            "monetization_reports": db.metadata.tables.get("monetization_reports"),
        }
        
        # Create missing tables
        conn = db.engine.connect()
        transaction = conn.begin()
        try:
            for table_name, model in all_models.items():
                if table_name not in existing_tables and model is not None:
                    logger.info(f"Creating table {table_name}...")
                    if hasattr(model, "__table__"):
                        conn.execute(CreateTable(model.__table__))
                    else:
                        conn.execute(CreateTable(model))
            
            transaction.commit()
            logger.info("✅ Missing tables created successfully")
        except Exception as e:
            transaction.rollback()
            logger.error(f"❌ Error creating missing tables: {e}")
        finally:
            conn.close()

def update_existing_tables():
    """Update existing tables with missing columns"""
    with app.app_context():
        conn = db.engine.connect()
        transaction = conn.begin()
        try:
            # Update video table - add JSONB and additional indexes
            logger.info("Updating Video table...")
            
            # Check if we need to migrate from TEXT to JSONB for tags
            try:
                conn.execute(text("""
                    ALTER TABLE videos 
                    ALTER COLUMN tags TYPE JSONB USING tags::jsonb
                """))
                logger.info("✅ Updated videos.tags to JSONB")
            except sqlalchemy.exc.ProgrammingError:
                logger.info("videos.tags is already JSONB or couldn't be converted")
                
            # Add missing indexes to the videos table
            indexes_to_add = [
                "CREATE INDEX IF NOT EXISTS ix_videos_source_platform ON videos (source_platform)",
                "CREATE INDEX IF NOT EXISTS ix_videos_streamtape_id ON videos (streamtape_id)",
                "CREATE INDEX IF NOT EXISTS ix_videos_views ON videos (views)",
                "CREATE INDEX IF NOT EXISTS ix_videos_created_at ON videos (created_at)",
                "CREATE INDEX IF NOT EXISTS ix_videos_is_active ON videos (is_active)",
                "CREATE INDEX IF NOT EXISTS ix_videos_is_featured ON videos (is_featured)",
                "CREATE INDEX IF NOT EXISTS ix_videos_is_trending ON videos (is_trending)"
            ]
            
            for idx_sql in indexes_to_add:
                try:
                    conn.execute(text(idx_sql))
                    logger.info(f"✅ Added index: {idx_sql}")
                except sqlalchemy.exc.ProgrammingError as e:
                    logger.info(f"Index already exists or couldn't be created: {e}")
            
            # Update monetization_links table with missing columns
            logger.info("Updating MonetizationLink table...")
            columns_to_add = [
                ("commission_type", "VARCHAR(20) DEFAULT 'percentage'"),
                ("commission_rate", "NUMERIC(10, 2) DEFAULT 0"),
                ("commission_fixed", "NUMERIC(10, 2) DEFAULT 0"),
                ("currency", "VARCHAR(3) DEFAULT 'USD'"),
                ("tracking_domain", "VARCHAR(255)"),
                ("tracking_parameter", "VARCHAR(50) DEFAULT 'aff_id'"),
                ("network_name", "VARCHAR(100)"),
                ("api_key", "VARCHAR(255)"),
                ("click_count", "INTEGER DEFAULT 0"),
                ("conversion_count", "INTEGER DEFAULT 0"),
                ("total_earnings", "NUMERIC(10, 2) DEFAULT 0")
            ]
            
            for col_name, col_def in columns_to_add:
                try:
                    conn.execute(text(f"""
                        ALTER TABLE monetization_links 
                        ADD COLUMN IF NOT EXISTS {col_name} {col_def}
                    """))
                    logger.info(f"✅ Added column monetization_links.{col_name}")
                except sqlalchemy.exc.ProgrammingError as e:
                    logger.info(f"Column already exists or couldn't be added: {e}")
            
            transaction.commit()
            logger.info("✅ Existing tables updated successfully")
        except Exception as e:
            transaction.rollback()
            logger.error(f"❌ Error updating existing tables: {e}")
        finally:
            conn.close()

def add_foreign_key_constraints():
    """Add foreign key constraints that might be missing"""
    with app.app_context():
        conn = db.engine.connect()
        transaction = conn.begin()
        try:
            constraints = [
                (
                    "fk_video_monetization_video", 
                    "video_monetization", 
                    "video_id", 
                    "videos", 
                    "id"
                ),
                (
                    "fk_video_monetization_primary_link", 
                    "video_monetization", 
                    "primary_link_id", 
                    "monetization_links", 
                    "id"
                ),
                (
                    "fk_video_monetization_secondary_link", 
                    "video_monetization", 
                    "secondary_link_id", 
                    "monetization_links", 
                    "id"
                ),
                (
                    "fk_geo_targeting_link", 
                    "geo_targeting", 
                    "link_id", 
                    "monetization_links", 
                    "id"
                )
            ]
            
            for constraint_name, table, column, ref_table, ref_column in constraints:
                try:
                    conn.execute(text(f"""
                        DO $$
                        BEGIN
                            IF NOT EXISTS (
                                SELECT 1 FROM pg_constraint 
                                WHERE conname = '{constraint_name}'
                            ) THEN
                                ALTER TABLE {table} 
                                ADD CONSTRAINT {constraint_name} 
                                FOREIGN KEY ({column}) 
                                REFERENCES {ref_table}({ref_column});
                            END IF;
                        END$$;
                    """))
                    logger.info(f"✅ Added or checked constraint: {constraint_name}")
                except sqlalchemy.exc.ProgrammingError as e:
                    logger.info(f"Constraint already exists or couldn't be added: {e}")
            
            transaction.commit()
            logger.info("✅ Foreign key constraints added successfully")
        except Exception as e:
            transaction.rollback()
            logger.error(f"❌ Error adding foreign key constraints: {e}")
        finally:
            conn.close()

def main():
    """Run all schema updates"""
    create_missing_tables()
    update_existing_tables()
    add_foreign_key_constraints()
    logger.info("✅ Schema update completed")

if __name__ == "__main__":
    main()