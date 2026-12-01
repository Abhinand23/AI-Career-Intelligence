"""
Gemini Service Module for AI Career Intelligence Platform.
Safely configures and initializes the Google GenAI client using the GEMINI_API_KEY environment variable.
Handles AI resume matching against job descriptions using structured generation.
"""

import json
import os
from pathlib import Path
from typing import Optional, Type, TypeVar
from dotenv import load_dotenv
from fastapi import HTTPException, status
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel

from app.schemas import ResumeMatchAnalysis

# Generic type variable for Pydantic models used in structured output
T = TypeVar("T", bound=BaseModel)

# Explicitly load .env file from the backend folder
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_FILE)

# Default model verified for high performance and structured output
DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")


def get_gemini_api_key() -> Optional[str]:
    """
    Retrieve the GEMINI_API_KEY from environment variables.
    Returns None if the key is not set, empty, or still set to the default placeholder.
    """
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or key == "your_api_key_here":
        return None
    return key


def is_gemini_configured() -> bool:
    """
    Check if a valid Gemini API key is configured without exposing the key.
    Useful for health checks and status indicators.
    """
    return get_gemini_api_key() is not None


def _sanitize_message(msg: str) -> str:
    """
    Scrub sensitive credentials (such as the Gemini API key) from any message or exception string.
    """
    if not msg:
        return ""
    key = get_gemini_api_key()
    if key and key in msg:
        return msg.replace(key, "[REDACTED_API_KEY]")
    return msg



def get_gemini_client() -> genai.Client:
    """
    Initialize and return a Google GenAI Client instance.
    Raises a descriptive RuntimeError if the API key is not configured.
    """
    api_key = get_gemini_api_key()
    if not api_key:
        raise RuntimeError(
            "Gemini API key is not configured. "
            "Please add your GEMINI_API_KEY in the backend/.env file."
        )
    return genai.Client(api_key=api_key)


def generate_structured_content(
    prompt: str,
    response_schema: Type[T],
    temperature: float = 0.2,
    client: Optional[genai.Client] = None,
    error_schema_name: Optional[str] = None,
) -> T:
    """
    Reusable helper to generate structured output using Gemini AI, validated into a Pydantic model.
    Applies candidate model fallback, comprehensive HTTP error mapping, key sanitization,
    and markdown code fence stripping.

    Args:
        prompt: Detailed instruction prompt sent to Gemini.
        response_schema: Target Pydantic model class defining the expected JSON structure.
        temperature: Sampling temperature (e.g., 0.2 for analytical tasks, 0.3 for interview generation).
        client: Optional GenAI client instance (useful for mocking/dependency injection).
        error_schema_name: Optional descriptive schema name for error messages (e.g. 'analysis', 'interview').

    Returns:
        T: Validated instance of the given Pydantic response_schema.

    Raises:
        HTTPException:
            - 500: If Gemini API key is not configured or client initialization fails.
            - 429: If Gemini rate limit or quota is exceeded (RESOURCE_EXHAUSTED).
            - 502: If API key is invalid/unauthorized, or network/service fails, or response schema validation fails.
            - 503: If Gemini service is temporarily overloaded (UNAVAILABLE).
    """
    # 1. Validate that the API key is configured
    if not is_gemini_configured():
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Gemini API key is not configured on the backend. Please set GEMINI_API_KEY in backend/.env."
        )

    # 2. Get client if not supplied
    if client is None:
        try:
            client = get_gemini_client()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to initialize Gemini AI client: {str(e)}"
            )

    # 3. Configure structured JSON output with Pydantic schema
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=response_schema,
        temperature=temperature,
    )

    # 4. Call Gemini API with candidate model fallback and comprehensive error handling
    candidate_models = [DEFAULT_GEMINI_MODEL]
    for fallback in ["gemini-3.5-flash", "gemini-3.8-flash"]:
        if fallback not in candidate_models:
            candidate_models.append(fallback)

    response = None
    last_error = None

    for model_name in candidate_models:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )
            if response and response.text:
                break
        except APIError as api_err:
            status_code = getattr(api_err, "code", None)
            err_msg = str(api_err)

            # Permanent authorization error - do not retry
            if status_code in (400, 403) and ("API_KEY_INVALID" in err_msg or "PERMISSION_DENIED" in err_msg):
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="Gemini API key is invalid or unauthorized. Please verify the key in backend/.env."
                )
            # Permanent quota limit reached - do not retry
            if status_code == 429 or "RESOURCE_EXHAUSTED" in err_msg:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Gemini API rate limit or quota exceeded. Please wait a moment and try again."
                )
            # Transient 503 or retired 404 - attempt next candidate model
            last_error = api_err
            continue
        except Exception as exc:
            last_error = exc
            continue

    if response is None or not response.text:
        if isinstance(last_error, APIError):
            code = getattr(last_error, "code", None)
            err_str = str(last_error)
            if code == 503 or "UNAVAILABLE" in err_str:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Gemini AI service is temporarily experiencing high demand. Please try again shortly."
                )
            safe_err = _sanitize_message(getattr(last_error, 'message', 'AI service error'))
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Gemini API returned an error ({code}): {safe_err}"
            )
        if last_error:
            safe_exc = _sanitize_message(str(last_error))
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Failed to communicate with Gemini AI service: {safe_exc}"
            )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gemini API returned an empty or blank response."
        )

    # 5. Validate response text presence
    if not response or not response.text:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gemini API returned an empty or blank response."
        )

    # 6. Validate and parse with Pydantic (never blindly trust raw model output)
    schema_label = error_schema_name if error_schema_name else getattr(response_schema, "__name__", "required")
    try:
        return response_schema.model_validate_json(response.text)
    except Exception:
        # Fallback for text that might be wrapped in markdown code blocks
        clean_text = response.text.strip()
        if clean_text.startswith("```"):
            parts = clean_text.split("```")
            if len(parts) >= 2:
                clean_text = parts[1]
                if clean_text.startswith("json"):
                    clean_text = clean_text[4:]
        try:
            return response_schema.model_validate_json(clean_text.strip())
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Gemini response could not be validated against the required {schema_label} schema."
            )


def analyze_resume_match(
    resume_text: str,
    job_description: str,
    client: Optional[genai.Client] = None
) -> ResumeMatchAnalysis:
    """
    Compare resume text with a job description using Gemini AI.
    Returns structured analysis validated by Pydantic.

    Args:
        resume_text: Plain text extracted from candidate resume.
        job_description: Text of the target job description.
        client: Optional genai.Client instance (useful for testing/dependency injection).

    Returns:
        ResumeMatchAnalysis: Validated Pydantic schema with match_score, skills, suggestions, and summary.
    """
    prompt = f"""
You are an expert technical recruiter and AI Career Intelligence analyst.
Compare the following candidate's resume text against the target job description requirements.

CRITICAL EVALUATION RULES:
1. The match score must strictly reflect direct evidence found in the resume compared with the job requirements.
2. DO NOT hallucinate, invent, or assume any skills, qualifications, or experience not explicitly evidenced in the resume.
3. Provide an honest, realistic match score from 0 to 100:
   - 90-100: Exceptional match with nearly all required and preferred skills directly demonstrated.
   - 70-89: Strong match covering the core requirements with minor gaps.
   - 50-69: Moderate match with transferable skills but notable gaps in key requirements.
   - 0-49: Low match lacking essential required qualifications or skills.
4. Categorize skills objectively:
   - matching_skills: Specific technical and professional skills clearly evident in BOTH the resume and the job requirements.
   - missing_skills: Key skills and requirements mentioned in the job description that are NOT found in the resume.
   - improvement_suggestions: Clear, actionable recommendations to improve the resume or bridge qualification gaps.
   - analysis_summary: A concise, objective assessment explaining why the candidate received this match score.

=== CANDIDATE RESUME ===
{resume_text}

=== TARGET JOB DESCRIPTION ===
{job_description}
""".strip()

    return generate_structured_content(
        prompt=prompt,
        response_schema=ResumeMatchAnalysis,
        temperature=0.2,
        client=client,
        error_schema_name="analysis",
    )
