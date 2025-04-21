"""
Crux - Database Module
Database connection and session management for the Crux framework
"""
import os
import logging
from contextlib import contextmanager

import sqlalchemy
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from crux.config import crux_config

# Configure logger
logger = logging.getLogger('crux.database')

# Create declarative base class
Base = declarative_base()

# Create engine and session factory
engine = sqlalchemy.create_engine(
    crux_config.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database, create tables"""
    try:
        # Import all models to ensure they're registered
        from crux.models.analytics import ViewEvent, EngagementEvent, ContentAnalytics, UserAnalytics
        
        # Create tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise


def get_db_session() -> Session:
    """Get a database session"""
    session = SessionLocal()
    try:
        return session
    except Exception as e:
        session.close()
        logger.error(f"Error getting database session: {e}")
        raise


@contextmanager
def db_session():
    """Database session context manager"""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Error in database session: {e}")
        raise
    finally:
        session.close()