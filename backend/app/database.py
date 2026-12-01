
"""
Database configuration and session management using SQLAlchemy.
Supports SQLite locally and PostgreSQL in production.
"""

import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Use DATABASE_URL from the environment when deployed.
# Otherwise, use the local SQLite database.
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    # Render/Neon PostgreSQL connection
    # Normalize older postgres:// URLs if necessary.
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    elif DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = DATABASE_URL.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )

    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
    )
else:
    # Local SQLite database
    BASE_DIR = Path(__file__).resolve().parent.parent
    DB_FILE = BASE_DIR / "career_intelligence.db"
    DATABASE_URL = f"sqlite:///{DB_FILE}"

    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
    )

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# SQLAlchemy model base
Base = declarative_base()


def get_db():
    """
    Provides a database session and guarantees cleanup.
    Rolls back the transaction if an unhandled exception occurs.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
