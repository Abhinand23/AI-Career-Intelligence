"""
Unit and integration test suite for Gemini-powered Resume Matching (Phase 6.4).

Tests the following scenarios:
1. Successful resume-job match with mocked Gemini response (verifying structured JSON output).
2. Rejection of empty job description.
3. Rejection of job description that is too short (< 10 characters).
4. Rejection of job description that is too long (> 10,000 characters).
5. Acceptance of valid job description at 10,000 characters boundary.
6. Rejection of non-PDF resume uploads (.docx, .txt).
7. Rejection of empty PDF files (0 bytes).
8. Rejection of corrupted/malformed PDF files.
9. Rejection of blank / scanned image PDFs with no extractable text.
10. Rejection of PDFs exceeding the 5 MB file size limit.
11. Graceful error handling for Gemini API quota limit (429 RESOURCE_EXHAUSTED).
12. Graceful error handling for invalid / unauthorized Gemini API key (502).
13. Graceful error handling for temporary Gemini service unavailability (503 UNAVAILABLE).
14. Graceful error handling for malformed / non-JSON Gemini responses (502).
15. Graceful error handling when GEMINI_API_KEY is not configured (500).
16. Verification that the Gemini API key is NEVER exposed in response bodies or error messages.
"""

import json
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from google.genai.errors import APIError

from app.main import app
from app.services.gemini_service import get_gemini_api_key
from test_resume_extract import create_blank_pdf_bytes, create_sample_pdf_bytes

client = TestClient(app)

MOCK_MATCH_JSON = {
    "match_score": 85,
    "matching_skills": ["Python", "FastAPI", "SQLAlchemy", "RESTful APIs"],
    "missing_skills": ["Docker", "Kubernetes", "AWS"],
    "improvement_suggestions": [
        "Include hands-on containerization experience with Docker.",
        "Highlight cloud deployment projects using AWS or GCP.",
        "Add metrics demonstrating performance improvements achieved."
    ],
    "analysis_summary": (
        "The candidate is a strong match for backend development with solid Python and FastAPI fundamentals. "
        "Gaps exist in cloud infrastructure and containerization skills required by the job."
    )
}


def test_successful_resume_match_mocked():
    """Test 1: Successful match with mocked Gemini structured response."""
    pdf_bytes = create_sample_pdf_bytes("Senior Python Developer with 4 years FastAPI and SQL experience.")
    files = {
        "file": ("developer_resume.pdf", pdf_bytes, "application/pdf")
    }
    data = {
        "job_description": "We are seeking a Senior Python Engineer experienced in FastAPI, SQLAlchemy, and Docker."
    }

    mock_client = MagicMock()
    mock_gen_response = MagicMock()
    mock_gen_response.text = json.dumps(MOCK_MATCH_JSON)
    mock_client.models.generate_content.return_value = mock_gen_response

    with patch("app.services.gemini_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/resume/match", files=files, data=data)

    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    body = response.json()

    assert body["filename"] == "developer_resume.pdf"
    assert body["character_count"] > 0
    assert body["match_score"] == 85
    assert "Python" in body["matching_skills"]
    assert "FastAPI" in body["matching_skills"]
    assert "Docker" in body["missing_skills"]
    assert len(body["improvement_suggestions"]) == 3
    assert "strong match" in body["analysis_summary"]
    print("PASS: test_successful_resume_match_mocked")


def test_reject_empty_job_description():
    """Test 2: Rejection of empty or whitespace-only job description."""
    pdf_bytes = create_sample_pdf_bytes("Python Developer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    data = {"job_description": "   "}

    response = client.post("/api/resume/match", files=files, data=data)
    assert response.status_code == 400
    assert "job description cannot be empty" in response.json()["detail"].lower()
    print("PASS: test_reject_empty_job_description")


def test_reject_short_job_description():
    """Test 3: Rejection of overly short job description."""
    pdf_bytes = create_sample_pdf_bytes("Python Developer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    data = {"job_description": "Hire me"}

    response = client.post("/api/resume/match", files=files, data=data)
    assert response.status_code == 400
    assert "too short" in response.json()["detail"].lower()
    print("PASS: test_reject_short_job_description")


def test_reject_overlong_job_description():
    """Test 3b: Rejection of job description exceeding 10,000 characters."""
    pdf_bytes = create_sample_pdf_bytes("Python Developer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    # 10,001 characters
    data = {"job_description": "A" * 10001}

    response = client.post("/api/resume/match", files=files, data=data)
    assert response.status_code == 400
    assert "too long" in response.json()["detail"].lower()
    assert "10,000" in response.json()["detail"] or "10000" in response.json()["detail"]
    print("PASS: test_reject_overlong_job_description")


def test_valid_boundary_job_description():
    """Test 3c: Acceptance of valid job description at 10,000 characters boundary."""
    pdf_bytes = create_sample_pdf_bytes("Python Developer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    # Exactly 10,000 characters
    prefix = "We are seeking a Senior Python Engineer. "
    filler = "Key skills include FastAPI, PostgreSQL, Docker, and Kubernetes. "
    repetitions = (10000 - len(prefix)) // len(filler)
    remainder = 10000 - len(prefix) - (repetitions * len(filler))
    data = {"job_description": prefix + (filler * repetitions) + ("X" * remainder)}
    assert len(data["job_description"].strip()) == 10000

    mock_client = MagicMock()
    mock_gen_response = MagicMock()
    mock_gen_response.text = json.dumps(MOCK_MATCH_JSON)
    mock_client.models.generate_content.return_value = mock_gen_response

    with patch("app.services.gemini_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/resume/match", files=files, data=data)

    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    body = response.json()
    assert body["match_score"] == 85
    print("PASS: test_valid_boundary_job_description")


def test_reject_non_pdf_file():
    """Test 4: Rejection of non-PDF file upload."""
    files = {"file": ("resume.docx", b"PK fake docx content", "application/vnd.openxmlformats")}
    data = {"job_description": "Full Stack Engineer with React and Python skills."}

    response = client.post("/api/resume/match", files=files, data=data)
    assert response.status_code == 400
    assert "only pdf files" in response.json()["detail"].lower()
    print("PASS: test_reject_non_pdf_file")


def test_reject_empty_pdf():
    """Test 5: Rejection of empty 0-byte PDF."""
    files = {"file": ("empty.pdf", b"", "application/pdf")}
    data = {"job_description": "Full Stack Engineer with React and Python skills."}

    response = client.post("/api/resume/match", files=files, data=data)
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()
    print("PASS: test_reject_empty_pdf")


def test_reject_corrupted_pdf():
    """Test 6: Rejection of corrupted/malformed PDF."""
    files = {"file": ("corrupt.pdf", b"%PDF-1.4 completely corrupted binary data", "application/pdf")}
    data = {"job_description": "Full Stack Engineer with React and Python skills."}

    response = client.post("/api/resume/match", files=files, data=data)
    assert response.status_code == 400
    assert "corrupted" in response.json()["detail"].lower() or "invalid" in response.json()["detail"].lower()
    print("PASS: test_reject_corrupted_pdf")


def test_reject_scanned_or_blank_pdf():
    """Test 7: Rejection of PDF with no extractable text (blank/scanned)."""
    blank_bytes = create_blank_pdf_bytes()
    files = {"file": ("scanned.pdf", blank_bytes, "application/pdf")}
    data = {"job_description": "Full Stack Engineer with React and Python skills."}

    response = client.post("/api/resume/match", files=files, data=data)
    assert response.status_code == 400
    assert "no extractable text" in response.json()["detail"].lower()
    print("PASS: test_reject_scanned_or_blank_pdf")


def test_reject_oversized_pdf():
    """Test 8: Rejection of PDF exceeding 5 MB limit."""
    oversized = b"%PDF-1.4 " + (b"A" * (5 * 1024 * 1024 + 512))
    files = {"file": ("huge.pdf", oversized, "application/pdf")}
    data = {"job_description": "Full Stack Engineer with React and Python skills."}

    response = client.post("/api/resume/match", files=files, data=data)
    assert response.status_code in (400, 413)
    assert "5 mb" in response.json()["detail"].lower()
    print("PASS: test_reject_oversized_pdf")


def test_gemini_quota_exceeded_error_handling():
    """Test 9: Graceful handling of Gemini API rate limit or quota exceeded."""
    pdf_bytes = create_sample_pdf_bytes("Python Engineer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    data = {"job_description": "Senior Python Backend Engineer position."}

    mock_client = MagicMock()
    mock_err = APIError(
        429,
        {"error": {"message": "RESOURCE_EXHAUSTED: Quota exceeded for Generate Content API requests"}}
    )
    mock_client.models.generate_content.side_effect = mock_err

    with patch("app.services.gemini_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/resume/match", files=files, data=data)

    assert response.status_code == 429
    assert "quota" in response.json()["detail"].lower() or "rate limit" in response.json()["detail"].lower()
    print("PASS: test_gemini_quota_exceeded_error_handling")


def test_gemini_invalid_key_error_handling():
    """Test 10: Graceful handling of invalid or unauthorized Gemini API key."""
    pdf_bytes = create_sample_pdf_bytes("Python Engineer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    data = {"job_description": "Senior Python Backend Engineer position."}

    mock_client = MagicMock()
    mock_err = APIError(
        400,
        {"error": {"message": "API_KEY_INVALID: API key not valid. Please pass a valid API key."}}
    )
    mock_client.models.generate_content.side_effect = mock_err

    with patch("app.services.gemini_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/resume/match", files=files, data=data)

    assert response.status_code == 502
    assert "invalid" in response.json()["detail"].lower() or "unauthorized" in response.json()["detail"].lower()
    print("PASS: test_gemini_invalid_key_error_handling")


def test_gemini_server_unavailable_error_handling():
    """Test 11: Graceful handling of temporary Gemini 503 high demand."""
    pdf_bytes = create_sample_pdf_bytes("Python Engineer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    data = {"job_description": "Senior Python Backend Engineer position."}

    mock_client = MagicMock()
    mock_err = APIError(
        503,
        {"error": {"message": "UNAVAILABLE: The service is currently experiencing high demand."}}
    )
    mock_client.models.generate_content.side_effect = mock_err

    with patch("app.services.gemini_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/resume/match", files=files, data=data)

    assert response.status_code == 503
    assert "temporarily" in response.json()["detail"].lower() or "demand" in response.json()["detail"].lower()
    print("PASS: test_gemini_server_unavailable_error_handling")


def test_gemini_invalid_json_response_handling():
    """Test 12: Graceful handling when Gemini returns non-JSON or invalid schema."""
    pdf_bytes = create_sample_pdf_bytes("Python Engineer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    data = {"job_description": "Senior Python Backend Engineer position."}

    mock_client = MagicMock()
    mock_gen_response = MagicMock()
    # Malformed response missing match_score and other required fields
    mock_gen_response.text = "I cannot evaluate this resume at this time."
    mock_client.models.generate_content.return_value = mock_gen_response

    with patch("app.services.gemini_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/resume/match", files=files, data=data)

    assert response.status_code == 502
    assert "schema" in response.json()["detail"].lower() or "format" in response.json()["detail"].lower()
    print("PASS: test_gemini_invalid_json_response_handling")


def test_gemini_missing_api_key_configuration():
    """Test 13: Graceful handling when GEMINI_API_KEY is not configured in backend/.env."""
    pdf_bytes = create_sample_pdf_bytes("Python Engineer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    data = {"job_description": "Senior Python Backend Engineer position."}

    with patch("app.services.gemini_service.is_gemini_configured", return_value=False):
        response = client.post("/api/resume/match", files=files, data=data)

    assert response.status_code == 500
    assert "not configured" in response.json()["detail"].lower()
    print("PASS: test_gemini_missing_api_key_configuration")


def test_no_api_key_leakage():
    """Test 14: Ensure the actual GEMINI_API_KEY string is NEVER leaked in any API response."""
    actual_key = get_gemini_api_key()
    if not actual_key:
        print("PASS: test_no_api_key_leakage (no key to leak)")
        return

    # Test an error scenario
    pdf_bytes = create_sample_pdf_bytes("Python Engineer")
    files = {"file": ("resume.pdf", pdf_bytes, "application/pdf")}
    data = {"job_description": "Senior Python Developer."}

    # Simulate an error
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception(f"Internal connection failure with token {actual_key}")
    with patch("app.services.gemini_service.get_gemini_client", return_value=mock_client):
        # We also sanitize unexpected errors so the key is never exposed
        response = client.post("/api/resume/match", files=files, data=data)
        # Verify the key is not in response text
        assert actual_key not in response.text
    print("PASS: test_no_api_key_leakage")


if __name__ == "__main__":
    print("\n--- Running Gemini Resume Matcher Test Suite (Phase 6.4) ---")
    test_successful_resume_match_mocked()
    test_reject_empty_job_description()
    test_reject_short_job_description()
    test_reject_overlong_job_description()
    test_valid_boundary_job_description()
    test_reject_non_pdf_file()
    test_reject_empty_pdf()
    test_reject_corrupted_pdf()
    test_reject_scanned_or_blank_pdf()
    test_reject_oversized_pdf()
    test_gemini_quota_exceeded_error_handling()
    test_gemini_invalid_key_error_handling()
    test_gemini_server_unavailable_error_handling()
    test_gemini_invalid_json_response_handling()
    test_gemini_missing_api_key_configuration()
    test_no_api_key_leakage()
    print("\n--- ALL 16 RESUME MATCH TESTS PASSED WITH 100% SUCCESS! ---")
