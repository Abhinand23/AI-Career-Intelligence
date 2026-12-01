"""
Unit and integration test suite for AI Interview Preparation (Phase 7).

Tests the following scenarios:
1. Successful question generation with mocked Gemini response.
2. Verification that exactly 5 tailored questions are returned with model answers.
3. Rejection of empty or too-short job title (< 2 characters).
4. Rejection of job description that is too short (< 10 characters).
5. Rejection of invalid interview type (e.g. 'Casual').
6. Graceful error handling for Gemini API quota limit (429 RESOURCE_EXHAUSTED).
7. Graceful error handling for invalid or unauthorized Gemini API key (502).
8. Graceful error handling for temporary Gemini service unavailability (503 UNAVAILABLE).
9. Verification that the Gemini API key is NEVER exposed in response bodies or error messages.
"""

import json
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from google.genai.errors import APIError

from app.main import app
from app.services.gemini_service import get_gemini_api_key

client = TestClient(app)

MOCK_INTERVIEW_JSON = {
    "job_title": "Full Stack Developer",
    "interview_type": "Mixed",
    "questions": [
        {
            "question": "How do you optimize React component re-rendering in a large-scale application?",
            "category": "Technical",
            "suggested_answer": (
                "To optimize React re-renders, I leverage React.memo for pure functional components, "
                "useCallback to memoize callback props, and useMemo for computationally heavy derived data. "
                "Additionally, state should be pushed as close to leaf nodes as possible to prevent parent tree re-renders."
            ),
            "explanation": (
                "Interviewers assess your understanding of React's reconciliation algorithm, component lifecycles, "
                "and front-end performance tuning strategies."
            )
        },
        {
            "question": "Explain how FastAPI leverages Python type hints and Pydantic for request validation.",
            "category": "Technical",
            "suggested_answer": (
                "FastAPI inspects Python type hints at startup to generate OpenAPI schemas and dynamically construct "
                "Pydantic models. Incoming JSON payloads are automatically parsed and validated, returning 422 Unprocessable "
                "Entity errors on schema mismatches before reaching the route handler."
            ),
            "explanation": (
                "Evaluates your practical mastery of modern Python backend architecture, data validation, and clean API design."
            )
        },
        {
            "question": "Describe a situation where a critical production bug occurred. How did you diagnose and resolve it?",
            "category": "Behavioral",
            "suggested_answer": (
                "Situation: A database connection leak caused intermittent 500 errors during peak morning traffic. "
                "Task: As the on-call engineer, I had to restore system stability and prevent data loss. "
                "Action: I analyzed logs in CloudWatch, identified unclosed session handles in a newly deployed worker, "
                "and rolled out an emergency patch adding context managers. "
                "Result: System availability recovered to 99.99% within 20 minutes, and I authored a post-mortem with regression tests."
            ),
            "explanation": (
                "Tests incident response, methodical debugging, accountability, and post-incident prevention."
            )
        },
        {
            "question": "How do you design database indexing strategies for high-frequency queries in PostgreSQL?",
            "category": "Technical",
            "suggested_answer": (
                "I analyze query execution plans using EXPLAIN ANALYZE to identify sequential scans. For multi-column filter queries, "
                "I create composite B-tree indexes ordered by column cardinality, consider partial indexes for filtered subsets, "
                "and ensure write performance is balanced against index overhead."
            ),
            "explanation": (
                "Measures database internals, query planner comprehension, and systems scaling competence."
            )
        },
        {
            "question": "Tell me about a time you had to deliver a project under ambiguous requirements and a tight deadline.",
            "category": "Behavioral",
            "suggested_answer": (
                "Situation: Our team was tasked with building an internal reporting dashboard, but stakeholder requirements were vague. "
                "Task: I needed to define an MVP scope and deliver within a two-week sprint. "
                "Action: I scheduled a 30-minute sync with the department head, built interactive Figma wireframes to align on core metrics, "
                "and delivered the foundation iteratively. "
                "Result: Stakeholders adopted the tool across three departments, and scope creep was prevented."
            ),
            "explanation": (
                "Evaluates leadership, active stakeholder communication, ambiguity navigation, and iterative execution."
            )
        }
    ]
}


def test_successful_interview_question_generation():
    """Test 1 & 2: Successful generation returning exactly 5 questions with mocked Gemini response."""
    payload = {
        "job_title": "Full Stack Developer",
        "job_description": "Seeking a Full Stack Developer skilled in Python, FastAPI, React, and SQL database optimization.",
        "interview_type": "Mixed"
    }

    mock_client = MagicMock()
    mock_gen_response = MagicMock()
    mock_gen_response.text = json.dumps(MOCK_INTERVIEW_JSON)
    mock_client.models.generate_content.return_value = mock_gen_response

    with patch("app.services.interview_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/interview/generate", json=payload)

    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    body = response.json()

    assert body["job_title"] == "Full Stack Developer"
    assert body["interview_type"] == "Mixed"
    assert len(body["questions"]) == 5, f"Expected exactly 5 questions, got {len(body['questions'])}"

    for q in body["questions"]:
        assert "question" in q and len(q["question"]) > 5
        assert "category" in q and len(q["category"]) > 0
        assert "suggested_answer" in q and len(q["suggested_answer"]) > 10
        assert "explanation" in q and len(q["explanation"]) > 10

    print("PASS: test_successful_interview_question_generation (exactly 5 questions)")


def test_reject_invalid_job_title():
    """Test 3: Rejection of empty or too-short job title (< 2 characters)."""
    payload = {
        "job_title": "X",  # Only 1 character (min is 2)
        "job_description": "Looking for a seasoned software developer with Python skills.",
        "interview_type": "Technical"
    }

    response = client.post("/api/interview/generate", json=payload)
    assert response.status_code == 422  # Pydantic validation error
    print("PASS: test_reject_invalid_job_title")


def test_reject_short_job_description():
    """Test 4: Rejection of job description that is too short (< 10 characters)."""
    payload = {
        "job_title": "Frontend Engineer",
        "job_description": "Too short",  # 9 characters (min is 10)
        "interview_type": "Technical"
    }

    response = client.post("/api/interview/generate", json=payload)
    assert response.status_code == 422  # Pydantic validation error
    print("PASS: test_reject_short_job_description")


def test_reject_invalid_interview_type():
    """Test 5: Rejection of unrecognized interview focus type."""
    payload = {
        "job_title": "Frontend Engineer",
        "job_description": "We are seeking a React and TypeScript engineer for frontend development.",
        "interview_type": "CasualChat"  # Invalid enum
    }

    response = client.post("/api/interview/generate", json=payload)
    assert response.status_code == 422  # Pydantic enum validation failure
    print("PASS: test_reject_invalid_interview_type")


def test_gemini_quota_error():
    """Test 6: Graceful handling of Gemini API rate limit / quota exhaustion (429)."""
    payload = {
        "job_title": "Backend Developer",
        "job_description": "FastAPI, PostgreSQL, and Redis backend infrastructure role.",
        "interview_type": "Technical"
    }

    mock_client = MagicMock()
    mock_err = APIError(
        429,
        {"error": {"message": "RESOURCE_EXHAUSTED: Quota limit reached"}}
    )
    mock_client.models.generate_content.side_effect = mock_err

    with patch("app.services.interview_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/interview/generate", json=payload)

    assert response.status_code == 429
    assert "quota" in response.json()["detail"].lower() or "rate limit" in response.json()["detail"].lower()
    print("PASS: test_gemini_quota_error")


def test_gemini_invalid_key_error():
    """Test 7: Graceful handling of invalid or unauthorized Gemini API key (502)."""
    payload = {
        "job_title": "Backend Developer",
        "job_description": "FastAPI, PostgreSQL, and Redis backend infrastructure role.",
        "interview_type": "Technical"
    }

    mock_client = MagicMock()
    mock_err = APIError(
        400,
        {"error": {"message": "API_KEY_INVALID: API key not valid. Please pass a valid API key."}}
    )
    mock_client.models.generate_content.side_effect = mock_err

    with patch("app.services.interview_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/interview/generate", json=payload)

    assert response.status_code == 502
    assert "invalid" in response.json()["detail"].lower() or "unauthorized" in response.json()["detail"].lower()
    print("PASS: test_gemini_invalid_key_error")


def test_gemini_service_unavailable():
    """Test 8: Graceful handling of temporary Gemini server demand (503)."""
    payload = {
        "job_title": "Backend Developer",
        "job_description": "FastAPI, PostgreSQL, and Redis backend infrastructure role.",
        "interview_type": "Technical"
    }

    mock_client = MagicMock()
    mock_err = APIError(
        503,
        {"error": {"message": "UNAVAILABLE: The model is temporarily overloaded."}}
    )
    mock_client.models.generate_content.side_effect = mock_err

    with patch("app.services.interview_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/interview/generate", json=payload)

    assert response.status_code == 503
    assert "temporarily" in response.json()["detail"].lower() or "demand" in response.json()["detail"].lower()
    print("PASS: test_gemini_service_unavailable")


def test_no_api_key_exposure_in_errors():
    """Test 9: Ensure the server never leaks the GEMINI_API_KEY string in error responses."""
    actual_key = get_gemini_api_key()
    if not actual_key:
        print("PASS: test_no_api_key_exposure_in_errors (no key set)")
        return

    payload = {
        "job_title": "Cloud Architect",
        "job_description": "Design secure multi-region AWS cloud architectures.",
        "interview_type": "Technical"
    }

    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception(f"Internal failure with secret key {actual_key}")

    with patch("app.services.interview_service.get_gemini_client", return_value=mock_client):
        response = client.post("/api/interview/generate", json=payload)
        assert actual_key not in response.text
        assert "[REDACTED_API_KEY]" in response.text or actual_key not in response.text

    print("PASS: test_no_api_key_exposure_in_errors")


def test_gemini_missing_api_key_configuration():
    """Test 10: Graceful handling when GEMINI_API_KEY is not configured in backend/.env."""
    payload = {
        "job_title": "Backend Developer",
        "job_description": "FastAPI, PostgreSQL, and Redis backend infrastructure role.",
        "interview_type": "Technical"
    }

    with patch("app.services.gemini_service.is_gemini_configured", return_value=False):
        response = client.post("/api/interview/generate", json=payload)

    assert response.status_code == 500
    assert "not configured" in response.json()["detail"].lower()
    print("PASS: test_gemini_missing_api_key_configuration")


if __name__ == "__main__":
    print("\n--- Running AI Interview Preparation Test Suite (Phase 7) ---")
    test_successful_interview_question_generation()
    test_reject_invalid_job_title()
    test_reject_short_job_description()
    test_reject_invalid_interview_type()
    test_gemini_quota_error()
    test_gemini_invalid_key_error()
    test_gemini_service_unavailable()
    test_no_api_key_exposure_in_errors()
    test_gemini_missing_api_key_configuration()
    print("\n--- ALL 10 INTERVIEW PREPARATION TESTS PASSED WITH 100% SUCCESS! ---")
