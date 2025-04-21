"""
VibeStream - PostgreSQL Schema Update Script
This script updates existing tables and creates missing ones
"""
import os
import sys
import logging
from sqlalchemy import text, Table, Column, Integer, String, DateTime, Boolean
from sqlalchemy import ForeignKey, Float, Numeric, Text, MetaData
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.schema import CreateTable
import sqlalchemy.exc

from app import app, db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("schema_update")

def create_analytics_tables():
    """Create analytics tables if they don't exist yet"""
    with app.app_context():
        meta = MetaData()
        
        # Define crux_view_events table
        view_events = Table(
            'crux_view_events', meta,
            Column('id', Integer, primary_key=True, index=True),
            Column('video_id', Integer, ForeignKey("videos.id"), nullable=False),
            Column('user_id', Integer, ForeignKey("users.id"), nullable=True),
            Column('session_id', String(64), nullable=False),
            Column('ip_address', String(45), nullable=True),
            Column('user_agent', String(255), nullable=True),
            Column('referer', String(255), nullable=True),
            Column('country_code', String(2), nullable=True),
            Column('watch_duration', Integer, default=0),
            Column('watch_percentage', Float, default=0.0),
            Column('completed', Boolean, default=False),
            Column('created_at', DateTime, nullable=False)
        )
        
        # Define crux_engagement_events table
        engagement_events = Table(
            'crux_engagement_events', meta,
            Column('id', Integer, primary_key=True, index=True),
            Column('video_id', Integer, ForeignKey("videos.id"), nullable=False),
            Column('user_id', Integer, ForeignKey("users.id"), nullable=True),
            Column('session_id', String(64), nullable=False),
            Column('event_type', String(32), nullable=False, index=True),
            Column('event_data', JSONB, nullable=True),
            Column('ip_address', String(45), nullable=True),
            Column('user_agent', String(255), nullable=True),
            Column('country_code', String(2), nullable=True),
            Column('created_at', DateTime, nullable=False)
        )
        
        # Define crux_content_analytics table
        content_analytics = Table(
            'crux_content_analytics', meta,
            Column('id', Integer, primary_key=True, index=True),
            Column('video_id', Integer, ForeignKey("videos.id"), nullable=False, unique=True),
            Column('views', Integer, default=0),
            Column('unique_viewers', Integer, default=0),
            Column('likes', Integer, default=0),
            Column('shares', Integer, default=0),
            Column('comments', Integer, default=0),
            Column('average_watch_duration', Float, default=0.0),
            Column('average_watch_percentage', Float, default=0.0),
            Column('completion_rate', Float, default=0.0),
            Column('top_countries', JSONB, nullable=True),
            Column('engagement_score', Float, default=0.0),
            Column('quality_score', Float, default=0.0),
            Column('monetization_score', Float, default=0.0),
            Column('created_at', DateTime, nullable=False),
            Column('updated_at', DateTime, nullable=False)
        )
        
        # Define crux_user_analytics table
        user_analytics = Table(
            'crux_user_analytics', meta,
            Column('id', Integer, primary_key=True, index=True),
            Column('user_id', Integer, ForeignKey("users.id"), nullable=False, unique=True),
            Column('videos_watched', Integer, default=0),
            Column('total_watch_time', Integer, default=0),
            Column('likes_given', Integer, default=0),
            Column('comments_made', Integer, default=0),
            Column('shares_made', Integer, default=0),
            Column('favorite_categories', JSONB, nullable=True),
            Column('peak_activity_hours', JSONB, nullable=True),
            Column('activity_score', Float, default=0.0),
            Column('loyalty_score', Float, default=0.0),
            Column('created_at', DateTime, nullable=False),
            Column('updated_at', DateTime, nullable=False)
        )
        
        # Create monetization tracking tables
        monetization_clicks = Table(
            'monetization_clicks', meta,
            Column('id', Integer, primary_key=True),
            Column('link_id', Integer, ForeignKey("monetization_links.id"), nullable=False),
            Column('video_id', Integer, ForeignKey("videos.id"), nullable=True),
            Column('user_id', Integer, ForeignKey("users.id"), nullable=True),
            Column('session_id', String(64), nullable=False),
            Column('click_id', String(64), nullable=False, unique=True),
            Column('ip_address', String(45), nullable=True),
            Column('user_agent', String(255), nullable=True),
            Column('referer', String(512), nullable=True),
            Column('country_code', String(2), nullable=True),
            Column('region', String(100), nullable=True),
            Column('city', String(100), nullable=True),
            Column('target_url', String(1024), nullable=False),
            Column('created_at', DateTime, nullable=False)
        )
        
        monetization_conversions = Table(
            'monetization_conversions', meta,
            Column('id', Integer, primary_key=True),
            Column('click_id', Integer, ForeignKey("monetization_clicks.id"), nullable=False, unique=True),
            Column('conversion_id', String(64), nullable=False, unique=True),
            Column('status', String(20), nullable=False, default="confirmed"),
            Column('amount', Numeric(10, 2), nullable=False),
            Column('currency', String(3), nullable=False, default="USD"),
            Column('network', String(50), nullable=True),
            Column('program', String(100), nullable=True),
            Column('transaction_id', String(64), nullable=True),
            Column('metadata', JSONB, nullable=True),
            Column('created_at', DateTime, nullable=False),
            Column('updated_at', DateTime, nullable=False)
        )
        
        monetization_earnings = Table(
            'monetization_earnings', meta,
            Column('id', Integer, primary_key=True),
            Column('link_id', Integer, ForeignKey("monetization_links.id"), nullable=False),
            Column('period_start', DateTime, nullable=False),
            Column('period_end', DateTime, nullable=False),
            Column('clicks', Integer, default=0),
            Column('conversions', Integer, default=0),
            Column('amount', Numeric(10, 2), nullable=False),
            Column('currency', String(3), nullable=False, default="USD"),
            Column('status', String(20), nullable=False, default="pending"),
            Column('payment_date', DateTime, nullable=True),
            Column('payment_reference', String(100), nullable=True),
            Column('notes', Text, nullable=True),
            Column('metadata', JSONB, nullable=True),
            Column('created_at', DateTime, nullable=False),
            Column('updated_at', DateTime, nullable=False)
        )
        
        monetization_reports = Table(
            'monetization_reports', meta,
            Column('id', Integer, primary_key=True),
            Column('report_type', String(20), nullable=False),
            Column('period_start', DateTime, nullable=False),
            Column('period_end', DateTime, nullable=False),
            Column('total_clicks', Integer, default=0),
            Column('total_conversions', Integer, default=0),
            Column('conversion_rate', Float, default=0.0),
            Column('total_revenue', Numeric(10, 2), nullable=False),
            Column('average_order_value', Numeric(10, 2), default=0),
            Column('top_links', JSONB, nullable=True),
            Column('top_videos', JSONB, nullable=True),
            Column('top_countries', JSONB, nullable=True),
            Column('generated_at', DateTime, nullable=False),
            Column('notes', Text, nullable=True)
        )
        
        # Define all tables to check/create
        tables_to_create = [
            view_events, 
            engagement_events, 
            content_analytics, 
            user_analytics,
            monetization_clicks,
            monetization_conversions,
            monetization_earnings,
            monetization_reports
        ]
        
        # Check existing tables
        inspector = db.inspect(db.engine)
        existing_tables = inspector.get_table_names()
        
        # Create missing tables
        conn = db.engine.connect()
        transaction = conn.begin()
        try:
            for table in tables_to_create:
                if table.name not in existing_tables:
                    logger.info(f"Creating table {table.name}...")
                    table.create(conn)
                    logger.info(f"✅ Created table {table.name}")
                else:
                    logger.info(f"Table {table.name} already exists, skipping")
            
            transaction.commit()
            logger.info("✅ Analytics tables created successfully")
        except Exception as e:
            transaction.rollback()
            logger.error(f"❌ Error creating analytics tables: {e}")
            raise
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
    create_analytics_tables()
    update_existing_tables()
    add_foreign_key_constraints()
    logger.info("✅ Schema update completed")

if __name__ == "__main__":
    main()