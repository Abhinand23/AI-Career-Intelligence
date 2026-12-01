"""
Test suite to verify secure Gemini API configuration and shared structured generation helper in the backend.
Tests:
1. Graceful handling of missing/empty API key.
2. Rejection of placeholder default key.
3. Successful initialization of genai.Client when key is present (without exposing the key).
4. generate_structured_content helper success with Pydantic schema validation.
5. generate_structured_content helper markdown code fence stripping.
6. generate_structured_content candidate model fallback on transient failure.
7. generate_structured_content error handling and HTTP status code mappings.
"""

import json
import os
from unittest.mock import MagicMock, patch
from fastapi import HTTPException
from google.genai import Client
from google.genai.errors import APIError
from pydantic import BaseModel

from app.services.gemini_service import (
    DEFAULT_GEMINI_MODEL,
    generate_structured_content,
    get_gemini_api_key,
    get_gemini_client,
    is_gemini_configured,
)


class DummySchema(BaseModel):
    message: str
    score: int


def test_missing_key_behavior():
    """Verify missing key returns None and raises descriptive RuntimeError on client init."""
    print("Testing missing API key behavior...")
    with patch.dict(os.environ, {"GEMINI_API_KEY": ""}, clear=True):
        assert get_gemini_api_key() is None, "Expected None for empty API key"
        assert is_gemini_configured() is False, "Expected False for is_gemini_configured"

        try:
            get_gemini_client()
            assert False, "Expected RuntimeError when initializing client with missing key"
        except RuntimeError as e:
            assert "Gemini API key is not configured" in str(e)
            print("✓ Missing key correctly raises RuntimeError:", e)

    print("✓ Missing key behavior test PASSED!")


def test_placeholder_key_behavior():
    """Verify default placeholder key is rejected."""
    print("Testing placeholder key rejection...")
    with patch.dict(os.environ, {"GEMINI_API_KEY": "your_api_key_here"}):
        assert get_gemini_api_key() is None, "Expected None for placeholder key"
        assert is_gemini_configured() is False, "Expected False for placeholder key"
    print("✓ Placeholder key rejection test PASSED!")


def test_client_initialization_with_key():
    """Verify genai.Client initializes successfully when key is set (without printing key)."""
    print("Testing client initialization with key present...")
    with patch.dict(os.environ, {"GEMINI_API_KEY": "AIzaSyDummyTestKeyForConfigCheck"}):
        assert is_gemini_configured() is True, "Expected True when key is set"
        client = get_gemini_client()
        assert isinstance(client, Client), "Expected genai.Client instance"
        print("✓ Client initialized successfully as:", type(client))
    print("✓ Client initialization test PASSED!")


def test_shared_helper_success():
    """Verify generate_structured_content produces validated Pydantic model."""
    print("Testing generate_structured_content success...")
    mock_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.text = json.dumps({"message": "structured output", "score": 95})
    mock_client.models.generate_content.return_value = mock_resp

    result = generate_structured_content(
        prompt="Test prompt",
        response_schema=DummySchema,
        temperature=0.2,
        client=mock_client
    )
    assert isinstance(result, DummySchema)
    assert result.message == "structured output"
    assert result.score == 95
    print("✓ generate_structured_content success test PASSED!")


def test_shared_helper_markdown_fence_stripping():
    """Verify generate_structured_content parses responses wrapped in markdown code blocks."""
    print("Testing generate_structured_content markdown fence stripping...")
    mock_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.text = "```json\n{\"message\": \"fenced json\", \"score\": 88}\n```"
    mock_client.models.generate_content.return_value = mock_resp

    result = generate_structured_content(
        prompt="Test prompt",
        response_schema=DummySchema,
        temperature=0.2,
        client=mock_client
    )
    assert isinstance(result, DummySchema)
    assert result.message == "fenced json"
    assert result.score == 88
    print("✓ generate_structured_content markdown fence stripping test PASSED!")


def test_shared_helper_candidate_model_fallback():
    """Verify generate_structured_content falls back to next candidate model on transient error."""
    print("Testing generate_structured_content candidate model fallback...")
    mock_client = MagicMock()
    transient_err = APIError(503, {"error": {"message": "UNAVAILABLE: overloaded"}})
    mock_resp = MagicMock()
    mock_resp.text = json.dumps({"message": "from fallback model", "score": 92})

    mock_client.models.generate_content.side_effect = [transient_err, mock_resp]

    result = generate_structured_content(
        prompt="Test prompt",
        response_schema=DummySchema,
        temperature=0.2,
        client=mock_client
    )
    assert result.message == "from fallback model"
    assert mock_client.models.generate_content.call_count == 2
    # Verify first call used DEFAULT_GEMINI_MODEL and second used fallback model
    calls = mock_client.models.generate_content.call_args_list
    assert calls[0].kwargs["model"] == DEFAULT_GEMINI_MODEL
    assert calls[1].kwargs["model"] == "gemini-3.5-flash"
    print("✓ generate_structured_content candidate model fallback test PASSED!")


def test_shared_helper_error_mappings():
    """Verify generate_structured_content maps API errors to correct HTTP status codes."""
    print("Testing generate_structured_content error status mappings...")

    # 1. 429 RESOURCE_EXHAUSTED -> HTTP 429
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = APIError(
        429, {"error": {"message": "RESOURCE_EXHAUSTED: Rate limit reached"}}
    )
    try:
        generate_structured_content("Prompt", DummySchema, client=mock_client)
        assert False, "Expected HTTPException 429"
    except HTTPException as e:
        assert e.status_code == 429

    # 2. 400 API_KEY_INVALID -> HTTP 502
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = APIError(
        400, {"error": {"message": "API_KEY_INVALID: Key invalid"}}
    )
    try:
        generate_structured_content("Prompt", DummySchema, client=mock_client)
        assert False, "Expected HTTPException 502"
    except HTTPException as e:
        assert e.status_code == 502

    # 3. 503 UNAVAILABLE on all candidates -> HTTP 503
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = APIError(
        503, {"error": {"message": "UNAVAILABLE: Overloaded"}}
    )
    try:
        generate_structured_content("Prompt", DummySchema, client=mock_client)
        assert False, "Expected HTTPException 503"
    except HTTPException as e:
        assert e.status_code == 503

    # 4. Invalid schema / malformed output -> HTTP 502
    mock_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.text = "This is not valid json at all."
    mock_client.models.generate_content.return_value = mock_resp
    try:
        generate_structured_content("Prompt", DummySchema, client=mock_client, error_schema_name="dummy")
        assert False, "Expected HTTPException 502 for schema mismatch"
    except HTTPException as e:
        assert e.status_code == 502
        assert "dummy" in e.detail

    print("✓ generate_structured_content error status mappings test PASSED!")


def run_all_tests():
    print("=" * 60)
    print("Running Gemini Configuration & Shared Helper Tests")
    print("=" * 60)
    test_missing_key_behavior()
    test_placeholder_key_behavior()
    test_client_initialization_with_key()
    test_shared_helper_success()
    test_shared_helper_markdown_fence_stripping()
    test_shared_helper_candidate_model_fallback()
    test_shared_helper_error_mappings()
    print("=" * 60)
    print("ALL GEMINI CONFIGURATION & SHARED HELPER TESTS PASSED WITH 100% SUCCESS!")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
