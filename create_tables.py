import os
import logging
from sqlalchemy import create_engine, MetaData
from app.db.models import Base

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database connection
DATABASE_URL = os.environ.get("DATABASE_URL")
logger.info(f"Connecting to database: {DATABASE_URL}")

if not DATABASE_URL:
    logger.error("DATABASE_URL environment variable not set")
    exit(1)

# Create engine and metadata
engine = create_engine(DATABASE_URL)
metadata = MetaData()

# Drop all tables
logger.info("Dropping all existing tables...")
Base.metadata.drop_all(bind=engine)

# Create all tables
logger.info("Creating all tables...")
Base.metadata.create_all(bind=engine)

logger.info("Database tables successfully recreated.")