"""
SQLAlchemy ORM models for the AI Career Intelligence Platform.
"""

from datetime import date, datetime, timezone
from sqlalchemy import Column, Integer, String, Date, DateTime, Text
from app.database import Base


class Application(Base):
    """
    SQLAlchemy model representing a job application in the database.
    Maps to the 'applications' table in SQLite.
    """
    __tablename__ = "applications"

    # Primary key: automatically generated integer
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Required fields
    company_name = Column(String, nullable=False)
    job_role = Column(String, nullable=False)
    application_date = Column(Date, nullable=False, default=date.today)

    # Optional and categorized fields
    location = Column(String, nullable=True)
    job_type = Column(String, nullable=False, default="Full-time")
    status = Column(String, nullable=False, default="Applied")
    job_description = Column(Text, nullable=True)

    # Metadata: automatically populated timestamp
    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return (
            f"<Application(id={self.id}, company='{self.company_name}', "
            f"role='{self.job_role}', status='{self.status}')>"
        )
