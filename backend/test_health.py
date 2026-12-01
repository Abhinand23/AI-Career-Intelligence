"""
Verification script for FastAPI health endpoint.
"""
from app.main import health_check

def test_health_endpoint():
    response = health_check()
    print(f"Direct handler response: {response}")
    assert response == {
        "status": "running",
        "message": "Backend is working"
    }, f"Unexpected response body: {response}"
    print("Health check endpoint verification PASSED!")

if __name__ == "__main__":
    test_health_endpoint()
