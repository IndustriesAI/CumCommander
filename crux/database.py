"""
Crux - Database Module
Provides database connection and session management
"""
import logging
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from crux.config import crux_config

# Create SQLAlchemy engine
engine = create_engine(
    crux_config.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base model class
Base = declarative_base()

# Logger
logger = logging.getLogger('crux.database')


def get_db() -> Session:
    """
    Create and yield a database session
    
    Yields:
        Session: SQLAlchemy database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session() -> Session:
    """
    Get a database session (non-generator version)
    
    Returns:
        Session: SQLAlchemy database session
    """
    return SessionLocal()


# Function to initialize database
def init_db() -> None:
    """Initialize database tables if they don't exist"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise