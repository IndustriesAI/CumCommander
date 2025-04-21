"""
VibeStream - Database Status Check Script
This script checks the PostgreSQL database connection and lists tables
"""
import os
import sys
import logging
from sqlalchemy import inspect, text
from app import app, db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("db_check")

def check_connection():
    """Check database connection"""
    with app.app_context():
        try:
            result = db.session.execute(text("SELECT 1")).scalar()
            if result == 1:
                logger.info("✅ Successfully connected to PostgreSQL database")
                return True
            else:
                logger.error("Failed to connect to database")
                return False
        except Exception as e:
            logger.error(f"❌ Database connection error: {e}")
            return False

def list_tables():
    """List all tables in the database"""
    with app.app_context():
        try:
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            if tables:
                logger.info(f"Found {len(tables)} tables in the database:")
                for i, table in enumerate(sorted(tables), 1):
                    logger.info(f"{i}. {table}")
            else:
                logger.info("No tables found in the database")
            return tables
        except Exception as e:
            logger.error(f"❌ Error listing tables: {e}")
            return []

def check_table_columns(table_name):
    """Check columns for a specific table"""
    with app.app_context():
        try:
            inspector = inspect(db.engine)
            columns = inspector.get_columns(table_name)
            if columns:
                logger.info(f"Table '{table_name}' has {len(columns)} columns:")
                for i, column in enumerate(columns, 1):
                    col_type = str(column['type'])
                    logger.info(f"{i}. {column['name']} ({col_type})")
            else:
                logger.info(f"No columns found for table '{table_name}'")
            return columns
        except Exception as e:
            logger.error(f"❌ Error checking table columns: {e}")
            return []

def check_database_size():
    """Check database size"""
    with app.app_context():
        try:
            # Get the database name from the connection URL
            db_name = os.environ.get("PGDATABASE")
            if not db_name:
                logger.error("Could not determine database name")
                return
                
            # Query to get database size
            query = text("""
                SELECT pg_size_pretty(pg_database_size(current_database())) as db_size,
                       pg_database_size(current_database()) as db_size_bytes
            """)
            result = db.session.execute(query).fetchone()
            
            if result:
                logger.info(f"Database size: {result.db_size} ({result.db_size_bytes:,} bytes)")
            else:
                logger.info("Could not determine database size")
        except Exception as e:
            logger.error(f"❌ Error checking database size: {e}")

def main():
    """Run all database checks"""
    if check_connection():
        tables = list_tables()
        if tables and len(sys.argv) > 1:
            # If a table name is provided as argument, show its columns
            table_name = sys.argv[1]
            if table_name in tables:
                check_table_columns(table_name)
            else:
                logger.error(f"Table '{table_name}' not found in database")
        check_database_size()

if __name__ == "__main__":
    main()