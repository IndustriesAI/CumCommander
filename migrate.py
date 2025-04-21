"""
VibeStream - Database Migration Script

This script handles the initialization and migration of the PostgreSQL database
using Flask-Migrate. It automates the process of creating migration files and
upgrading the database.
"""
import os
import sys
import logging
from flask_migrate import init, migrate, upgrade, current

from app import app, db
import models  # Import all models to ensure they are registered with SQLAlchemy

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("migration")

def initialize_migrations():
    """Initialize the migrations directory if it doesn't exist"""
    with app.app_context():
        if not os.path.exists("migrations/alembic.ini"):
            logger.info("Initializing migrations directory...")
            init()
            logger.info("Migrations directory initialized.")
        else:
            logger.info("Migrations directory already exists.")

def create_migration(message="database migration"):
    """Create a new migration file"""
    with app.app_context():
        logger.info("Creating new migration...")
        migrate(message=message)
        logger.info("Migration file created.")

def upgrade_database():
    """Upgrade the database to the latest migration"""
    with app.app_context():
        logger.info("Upgrading database to latest version...")
        upgrade()
        logger.info("Database upgrade completed.")

def check_database_version():
    """Check the current database version"""
    with app.app_context():
        if current.is_set():
            # We have a current migration, upgrade might be needed
            logger.info("Current database revision: %s", current())
        else:
            logger.info("No current revision found.")

if __name__ == "__main__":
    # Check for command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "init":
            initialize_migrations()
        elif command == "migrate":
            message = "automatic migration"
            if len(sys.argv) > 2:
                message = sys.argv[2]
            create_migration(message)
        elif command == "upgrade":
            upgrade_database()
        elif command == "check":
            check_database_version()
        elif command == "all":
            # Run all steps in sequence
            initialize_migrations()
            create_migration("initial migration")
            upgrade_database()
        else:
            logger.error("Unknown command: %s", command)
            print(f"Usage: python {sys.argv[0]} <init|migrate|upgrade|check|all> [migration_message]")
            sys.exit(1)
    else:
        print(f"Usage: python {sys.argv[0]} <init|migrate|upgrade|check|all> [migration_message]")