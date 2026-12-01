"""
Test suite to verify backend CORS configuration for Phase 8.
Tests:
1. Default origins when ALLOWED_ORIGINS is not set (retains http://localhost:5173).
2. Custom single origin parsed from ALLOWED_ORIGINS.
3. Multiple comma-separated origins parsed and trimmed from ALLOWED_ORIGINS.
4. Rejection/filtering of wildcard '*' origin when credentials are enabled.
5. Graceful fallback on empty or whitespace-only ALLOWED_ORIGINS.
6. HTTP request headers for allowed origin (including credentials).
7. HTTP preflight OPTIONS request for allowed origin.
8. HTTP request headers omitted for disallowed origin.
9. Custom origin enforcement on application instance.
"""

import os
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app, create_app, get_allowed_origins, DEFAULT_ALLOWED_ORIGINS


def test_default_origins_when_env_unset():
    """Verify default origins are returned when ALLOWED_ORIGINS is unset or empty."""
    print("Testing default allowed origins when env is unset...")
    with patch.dict(os.environ, {}, clear=True):
        origins = get_allowed_origins()
        assert "http://localhost:5173" in origins, "Expected http://localhost:5173 in default origins"
        assert origins == DEFAULT_ALLOWED_ORIGINS
    print("✓ Default origins test PASSED!")


def test_custom_single_origin():
    """Verify a single custom origin is correctly parsed."""
    print("Testing custom single origin from ALLOWED_ORIGINS...")
    with patch.dict(os.environ, {"ALLOWED_ORIGINS": "https://mycareerplatform.com"}):
        origins = get_allowed_origins()
        assert origins == ["https://mycareerplatform.com"]
    print("✓ Custom single origin test PASSED!")


def test_custom_multiple_origins():
    """Verify multiple comma-separated origins are parsed with whitespace trimmed."""
    print("Testing multiple comma-separated origins with whitespace...")
    with patch.dict(os.environ, {
        "ALLOWED_ORIGINS": "http://localhost:5173, https://career-intel.app , https://staging.career-intel.app"
    }):
        origins = get_allowed_origins()
        assert origins == [
            "http://localhost:5173",
            "https://career-intel.app",
            "https://staging.career-intel.app"
        ]
    print("✓ Multiple comma-separated origins test PASSED!")


def test_disallow_wildcard_with_credentials():
    """Verify wildcard '*' is rejected/stripped when credentials are enabled."""
    print("Testing rejection of wildcard '*' with credentials...")
    # Solo wildcard falls back to safe default
    with patch.dict(os.environ, {"ALLOWED_ORIGINS": "*"}):
        origins = get_allowed_origins()
        assert "*" not in origins, "Wildcard origin '*' must not be allowed when credentials are true"
        assert origins == DEFAULT_ALLOWED_ORIGINS

    # Wildcard combined with valid origin filters out wildcard only
    with patch.dict(os.environ, {"ALLOWED_ORIGINS": "*, https://trusted.example.com"}):
        origins = get_allowed_origins()
        assert "*" not in origins
        assert origins == ["https://trusted.example.com"]
    print("✓ Wildcard rejection test PASSED!")


def test_empty_or_whitespace_origins():
    """Verify empty or whitespace-only origins fall back to default."""
    print("Testing whitespace-only ALLOWED_ORIGINS...")
    with patch.dict(os.environ, {"ALLOWED_ORIGINS": "   ,  ,,   "}):
        origins = get_allowed_origins()
        assert origins == DEFAULT_ALLOWED_ORIGINS
    print("✓ Empty/whitespace origins fallback test PASSED!")


def test_http_cors_headers_allowed_origin():
    """Verify HTTP response includes CORS headers for an allowed origin."""
    print("Testing HTTP response headers for allowed origin...")
    client = TestClient(app)
    response = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert response.headers.get("access-control-allow-credentials") == "true"
    print("✓ HTTP response headers for allowed origin test PASSED!")


def test_http_cors_preflight_allowed_origin():
    """Verify HTTP OPTIONS preflight request succeeds for an allowed origin."""
    print("Testing HTTP OPTIONS preflight for allowed origin...")
    client = TestClient(app)
    response = client.options("/api/health", headers={
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "GET"
    })
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert response.headers.get("access-control-allow-credentials") == "true"
    print("✓ HTTP preflight for allowed origin test PASSED!")


def test_http_cors_headers_disallowed_origin():
    """Verify HTTP response omits CORS headers for an unauthorized origin."""
    print("Testing HTTP response headers for disallowed origin...")
    client = TestClient(app)
    response = client.get("/api/health", headers={"Origin": "https://unauthorized-domain.com"})
    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
    print("✓ HTTP response headers for disallowed origin test PASSED!")


def test_http_cors_custom_origin_enforcement():
    """Verify custom origins are enforced when application is initialized with custom list."""
    print("Testing custom origin enforcement on app instance...")
    custom_app = create_app(origins=["https://production.career-intel.app"])
    client = TestClient(custom_app)

    # Allowed custom origin
    res_allowed = client.get("/api/health", headers={"Origin": "https://production.career-intel.app"})
    assert res_allowed.headers.get("access-control-allow-origin") == "https://production.career-intel.app"

    # Default localhost is not allowed if custom list does not include it
    res_disallowed = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert "access-control-allow-origin" not in res_disallowed.headers
    print("✓ Custom origin enforcement test PASSED!")


def run_all_tests():
    print("=" * 60)
    print("Running CORS Configuration Tests")
    print("=" * 60)
    test_default_origins_when_env_unset()
    test_custom_single_origin()
    test_custom_multiple_origins()
    test_disallow_wildcard_with_credentials()
    test_empty_or_whitespace_origins()
    test_http_cors_headers_allowed_origin()
    test_http_cors_preflight_allowed_origin()
    test_http_cors_headers_disallowed_origin()
    test_http_cors_custom_origin_enforcement()
    print("=" * 60)
    print("ALL 9 CORS CONFIGURATION TESTS PASSED WITH 100% SUCCESS!")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
