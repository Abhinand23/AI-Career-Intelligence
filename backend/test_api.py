"""
Comprehensive API test suite for Phase 4, Step 2 (CRUD API Endpoints).

Tests all 5 endpoints:
1. GET /api/applications (empty & with data)
2. POST /api/applications (success & validation errors)
3. GET /api/applications/{id} (success & 404)
4. PUT /api/applications/{id} (success & 404)
5. DELETE /api/applications/{id} (success & 404)
6. GET /api/health (existing health check)

Uses an in-memory SQLite database with dependency injection override to ensure
100% isolation without modifying or polluting the user's local database.
"""

from datetime import date
from unittest.mock import patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db

# 1. Setup isolated in-memory SQLite database for testing
TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Create tables in the in-memory test database
Base.metadata.create_all(bind=test_engine)


# 2. Override get_db dependency to point to the isolated in-memory DB
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

# Initialize FastAPI TestClient
client = TestClient(app)


def test_health_endpoint():
    """Verify existing health endpoint remains functional."""
    print("Testing GET /api/health...")
    response = client.get("/api/health")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert data == {"status": "running", "message": "Backend is working"}
    print("✓ Health endpoint PASSED!")


def test_list_empty_applications():
    """Verify GET /api/applications returns an empty list when DB has no records."""
    print("Testing GET /api/applications (empty database)...")
    response = client.get("/api/applications")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert isinstance(data, list), "Expected list response"
    assert len(data) == 0, f"Expected empty list, got {len(data)} items"
    print("✓ Empty list test PASSED!")


def test_validation_errors():
    """Verify POST /api/applications rejects missing required fields with HTTP 422."""
    print("Testing POST /api/applications validation errors...")
    # Missing company_name and job_role
    response = client.post("/api/applications", json={})
    assert response.status_code == 422, f"Expected 422 for empty body, got {response.status_code}"

    # Empty string for company_name
    response = client.post("/api/applications", json={
        "company_name": "",
        "job_role": "Software Engineer"
    })
    assert response.status_code == 422, f"Expected 422 for empty company name, got {response.status_code}"
    print("✓ Validation error test PASSED!")


def test_crud_lifecycle():
    """Verify complete CRUD lifecycle: POST -> GET -> GET by ID -> PUT -> DELETE."""
    print("Testing full CRUD lifecycle for an application...")

    # --- 1. CREATE (POST) ---
    payload = {
        "company_name": "Google",
        "job_role": "Software Development Engineer",
        "application_date": "2026-11-23",
        "location": "Bangalore, India",
        "job_type": "Full-time",
        "status": "Interview",
        "job_description": "Data Structures, Algorithms, and System Design rounds."
    }
    create_res = client.post("/api/applications", json=payload)
    assert create_res.status_code == 201, f"Expected 201 Created, got {create_res.status_code}"
    created_app = create_res.json()
    assert "id" in created_app and created_app["id"] > 0, "Missing generated ID"
    assert "created_at" in created_app, "Missing created_at timestamp"
    assert created_app["company_name"] == "Google"
    assert created_app["job_role"] == "Software Development Engineer"
    assert created_app["status"] == "Interview"
    app_id = created_app["id"]
    print(f"✓ Created application ID={app_id} (Status 201)")

    # --- 2. LIST (GET all) ---
    list_res = client.get("/api/applications")
    assert list_res.status_code == 200, f"Expected 200, got {list_res.status_code}"
    all_apps = list_res.json()
    assert len(all_apps) == 1, f"Expected 1 application in list, got {len(all_apps)}"
    assert all_apps[0]["id"] == app_id
    print("✓ Retrieved all applications list including new record (Status 200)")

    # --- 3. GET BY ID (GET /api/applications/{id}) ---
    get_res = client.get(f"/api/applications/{app_id}")
    assert get_res.status_code == 200, f"Expected 200, got {get_res.status_code}"
    retrieved_app = get_res.json()
    assert retrieved_app["id"] == app_id
    assert retrieved_app["company_name"] == "Google"
    assert retrieved_app["location"] == "Bangalore, India"
    print(f"✓ Retrieved application by ID={app_id} (Status 200)")

    # --- 4. UPDATE (PUT /api/applications/{id}) ---
    update_payload = {
        "status": "Offer",
        "job_description": "Offer accepted! Package details confirmed."
    }
    put_res = client.put(f"/api/applications/{app_id}", json=update_payload)
    assert put_res.status_code == 200, f"Expected 200, got {put_res.status_code}"
    updated_app = put_res.json()
    assert updated_app["id"] == app_id
    assert updated_app["status"] == "Offer"
    assert updated_app["job_description"] == "Offer accepted! Package details confirmed."
    assert updated_app["company_name"] == "Google"  # Unchanged field remains intact
    print(f"✓ Updated application ID={app_id} status to 'Offer' (Status 200)")

    # --- 5. DELETE (DELETE /api/applications/{id}) ---
    del_res = client.delete(f"/api/applications/{app_id}")
    assert del_res.status_code == 200, f"Expected 200, got {del_res.status_code}"
    del_msg = del_res.json()
    assert "deleted successfully" in del_msg["message"].lower()
    print(f"✓ Deleted application ID={app_id} (Status 200)")

    # Confirm record is gone
    get_after_del = client.get(f"/api/applications/{app_id}")
    assert get_after_del.status_code == 404, f"Expected 404 after deletion, got {get_after_del.status_code}"
    print("✓ Confirmed record returns 404 after deletion")


def test_404_not_found():
    """Verify GET, PUT, and DELETE return HTTP 404 for nonexistent IDs."""
    print("Testing 404 responses for nonexistent IDs...")
    nonexistent_id = 99999

    # GET 404
    get_res = client.get(f"/api/applications/{nonexistent_id}")
    assert get_res.status_code == 404, f"Expected 404 for GET, got {get_res.status_code}"

    # PUT 404
    put_res = client.put(f"/api/applications/{nonexistent_id}", json={"status": "Rejected"})
    assert put_res.status_code == 404, f"Expected 404 for PUT, got {put_res.status_code}"

    # DELETE 404
    del_res = client.delete(f"/api/applications/{nonexistent_id}")
    assert del_res.status_code == 404, f"Expected 404 for DELETE, got {del_res.status_code}"
    print("✓ 404 Not Found tests PASSED!")


def test_crud_rollback_on_database_error():
    """Verify that POST, PUT, and DELETE safely roll back and return HTTP 500 upon database failure."""
    print("Testing CRUD transaction rollback on database exceptions...")
    payload = {
        "company_name": "Rollback Corp",
        "job_role": "Security Engineer",
        "application_date": "2026-11-28",
        "location": "Remote",
        "job_type": "Full-time",
        "status": "Applied",
        "job_description": "Cryptography and secure API development.",
    }

    # 1. Test POST rollback on database commit failure
    with patch.object(Session, "commit", side_effect=SQLAlchemyError("Simulated write error")):
        post_res = client.post("/api/applications", json=payload)
        assert post_res.status_code == 500
        assert "database error occurred while creating" in post_res.json()["detail"].lower()
    print("✓ POST rollback on DB error verified (Status 500)")

    # 2. Verify subsequent requests are unaffected and record was not persisted
    list_res = client.get("/api/applications")
    assert list_res.status_code == 200
    assert not any(app["company_name"] == "Rollback Corp" for app in list_res.json())

    # 3. Create a valid record for PUT and DELETE rollback tests
    create_res = client.post("/api/applications", json=payload)
    assert create_res.status_code == 201
    created_id = create_res.json()["id"]

    # 4. Test PUT rollback on database commit failure
    update_payload = {"status": "Interview", "company_name": "Corrupted Corp"}
    with patch.object(Session, "commit", side_effect=SQLAlchemyError("Simulated update error")):
        put_res = client.put(f"/api/applications/{created_id}", json=update_payload)
        assert put_res.status_code == 500
        assert "database error occurred while updating" in put_res.json()["detail"].lower()

    # Verify the record was rolled back and retained its original status
    get_res = client.get(f"/api/applications/{created_id}")
    assert get_res.status_code == 200
    assert get_res.json()["status"] == "Applied"
    assert get_res.json()["company_name"] == "Rollback Corp"
    print("✓ PUT rollback on DB error verified (Status 500, state preserved)")

    # 5. Test DELETE rollback on database commit failure
    with patch.object(Session, "commit", side_effect=SQLAlchemyError("Simulated delete error")):
        del_res = client.delete(f"/api/applications/{created_id}")
        assert del_res.status_code == 500
        assert "database error occurred while deleting" in del_res.json()["detail"].lower()

    # Verify the record still exists
    get_after_failed_del = client.get(f"/api/applications/{created_id}")
    assert get_after_failed_del.status_code == 200
    print("✓ DELETE rollback on DB error verified (Status 500, record intact)")

    # 6. Clean up the record normally to confirm full subsequent functionality
    clean_del = client.delete(f"/api/applications/{created_id}")
    assert clean_del.status_code == 200
    print("✓ Post-rollback transaction recovery verified!")


def run_all_tests():
    print("=" * 65)
    print("Running Phase 4, Step 2: CRUD API Endpoints Test Suite")
    print("=" * 65)
    test_health_endpoint()
    test_list_empty_applications()
    test_validation_errors()
    test_crud_lifecycle()
    test_404_not_found()
    test_crud_rollback_on_database_error()
    print("=" * 65)
    print("ALL 6 CRUD ENDPOINT & ROLLBACK TESTS PASSED WITH 100% SUCCESS!")
    print("=" * 65)


if __name__ == "__main__":
    run_all_tests()
