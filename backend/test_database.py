"""
Comprehensive test suite for Backend Database Setup (Phase 4, Step 1).
Verifies:
1. Database connection and SQLite engine initialization.
2. Table creation for the Application model.
3. Insertion and retrieval of an Application record using SQLAlchemy sessions.
4. Field types, auto-generated ID, and timestamp population.
5. Continued operation of the /api/health endpoint.
"""

from datetime import date
from sqlalchemy import text, inspect
from app.database import engine, SessionLocal, Base
from app.models import Application
from app.main import health_check


def test_database_connection():
    """Verify that SQLAlchemy can connect to the SQLite database."""
    print("Testing database connection...")
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1")).scalar()
        assert result == 1, f"Expected 1, got {result}"
    print("✓ Database connection test PASSED!")


def test_table_creation():
    """Verify that the 'applications' table is created with expected columns."""
    print("Testing table creation...")
    # Ensure tables are created
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)
    tables = inspector.get_table_names()
    assert "applications" in tables, f"'applications' table missing from {tables}"

    columns = {col["name"]: col for col in inspector.get_columns("applications")}
    required_cols = [
        "id",
        "company_name",
        "job_role",
        "application_date",
        "location",
        "job_type",
        "status",
        "job_description",
        "created_at",
    ]
    for col_name in required_cols:
        assert col_name in columns, f"Column '{col_name}' missing from 'applications' table"

    # Verify primary key
    pk_cols = inspector.get_pk_constraint("applications")["constrained_columns"]
    assert "id" in pk_cols, f"Expected 'id' to be primary key, got {pk_cols}"

    print("✓ Table creation and schema test PASSED!")


def test_insert_and_retrieve_application():
    """Verify inserting and querying an Application record via SQLAlchemy session."""
    print("Testing insert and retrieval of Application record...")
    db = SessionLocal()
    try:
        # Create a sample application
        sample_app = Application(
            company_name="Google",
            job_role="Software Development Engineer",
            application_date=date(2026, 11, 23),
            location="Bangalore, India",
            job_type="Full-time",
            status="Interview",
            job_description="DSA and system design rounds scheduled.",
        )

        db.add(sample_app)
        db.commit()
        db.refresh(sample_app)

        # Assert ID is automatically generated
        assert sample_app.id is not None and sample_app.id > 0, "ID was not generated"
        app_id = sample_app.id

        # Retrieve the record in a fresh query
        retrieved_app = db.query(Application).filter(Application.id == app_id).first()
        assert retrieved_app is not None, "Failed to retrieve the inserted application"
        assert retrieved_app.company_name == "Google"
        assert retrieved_app.job_role == "Software Development Engineer"
        assert retrieved_app.location == "Bangalore, India"
        assert retrieved_app.job_type == "Full-time"
        assert retrieved_app.status == "Interview"
        assert retrieved_app.job_description == "DSA and system design rounds scheduled."
        assert retrieved_app.created_at is not None, "created_at was not populated"

        print(f"✓ Retrieved application: {retrieved_app}")

        # Clean up test record
        db.delete(retrieved_app)
        db.commit()

        # Confirm deletion
        deleted_app = db.query(Application).filter(Application.id == app_id).first()
        assert deleted_app is None, "Test record was not cleaned up"

        print("✓ Insert, retrieval, and cleanup test PASSED!")
    finally:
        db.close()


def test_health_endpoint_remains_functional():
    """Verify that existing health endpoint still works seamlessly."""
    print("Testing /api/health endpoint handler...")
    response = health_check()
    assert response == {
        "status": "running",
        "message": "Backend is working",
    }, f"Unexpected response: {response}"
    print("✓ Health check endpoint test PASSED!")


def test_get_db_session_lifecycle_and_rollback():
    """Verify get_db dependency yields active session, rolls back on exception, and always closes."""
    print("Testing get_db session lifecycle and rollback...")
    from unittest.mock import MagicMock, patch
    from app.database import get_db

    # 1. Verify clean close on normal completion
    gen = get_db()
    db = next(gen)
    assert db.is_active is True
    try:
        next(gen)
    except StopIteration:
        pass

    # 2. Verify rollback and close on unhandled exception
    with patch("app.database.SessionLocal") as mock_session_factory:
        mock_session = MagicMock()
        mock_session_factory.return_value = mock_session

        gen = get_db()
        session = next(gen)
        assert session == mock_session

        try:
            gen.throw(RuntimeError("Unexpected processing crash"))
            assert False, "Expected RuntimeError"
        except RuntimeError:
            pass

        mock_session.rollback.assert_called_once()
        mock_session.close.assert_called_once()
    print("✓ get_db session lifecycle and rollback test PASSED!")


def run_all_tests():
    print("=" * 60)
    print("Running Phase 4, Step 1 Database Verification Tests")
    print("=" * 60)
    test_database_connection()
    test_table_creation()
    test_insert_and_retrieve_application()
    test_health_endpoint_remains_functional()
    test_get_db_session_lifecycle_and_rollback()
    print("=" * 60)
    print("ALL PHASE 4, STEP 1 TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
