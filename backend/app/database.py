"""
Database configuration and session management using SQLAlchemy.
"""

from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Locate the SQLite database file inside the 'backend' folder
BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "career_intelligence.db"
DATABASE_URL = f"sqlite:///{DB_FILE}"

# Create the SQLAlchemy Engine
# Note: check_same_thread=False is needed only for SQLite to allow multiple threads in FastAPI
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# SessionLocal is the factory for creating new database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class from which all database models will inherit
Base = declarative_base()

def get_db():
    """
    Dependency generator for database sessions.
    Yields a session and guarantees it is closed after use.
    Rolls back transaction if an unhandled exception occurs.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
