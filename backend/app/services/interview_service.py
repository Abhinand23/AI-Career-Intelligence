"""
Interview Preparation Service for AI Career Intelligence Platform.
Generates tailored, high-yield interview questions with model answers and interviewer evaluation criteria.
Reuses Gemini client, models, fallback resilience, and error sanitization from gemini_service.py.
"""

from typing import Optional
from google import genai

from app.schemas import InterviewGenerateResponse
from app.services.gemini_service import (
    DEFAULT_GEMINI_MODEL,
    _sanitize_message,
    generate_structured_content,
    get_gemini_client,
    is_gemini_configured,
)


def generate_interview_questions(
    job_title: str,
    job_description: str,
    interview_type: str = "Mixed",
    client: Optional[genai.Client] = None
) -> InterviewGenerateResponse:
    """
    Generate exactly 5 tailored interview questions with suggested answers and explanations.

    Args:
        job_title: Target job role title.
        job_description: Detailed job description or requirements.
        interview_type: Focus area ('Technical', 'Behavioral', or 'Mixed').
        client: Optional genai.Client instance for testing / dependency injection.

    Returns:
        InterviewGenerateResponse: Structured response with 5 questions, suggested answers, and explanations.

    Raises:
        HTTPException: On validation failure, quota limit, invalid key, or AI service errors.
    """
    # Initialize client if not supplied, supporting test patch on interview_service.get_gemini_client
    if client is None:
        try:
            client = get_gemini_client()
        except Exception:
            client = None

    # Construct prompt
    prompt = f"""
You are an expert technical interviewer and talent assessment leader at premier tech organizations.
Generate exactly 5 realistic, high-impact interview questions tailored specifically for the candidate applying for this role.

ROLE DETAILS:
- Target Job Title: {job_title}
- Target Job Description: {job_description}
- Interview Focus Type: {interview_type}

QUESTION GENERATION CRITERIA:
1. Generate EXACTLY 5 questions (no more, no less).
2. Deeply align questions with the technical stack, frameworks, problem space, and seniority required in the job description.
3. Depending on the requested Interview Focus Type:
   - If 'Technical': All 5 questions must be technical (e.g. system design, architecture, framework concepts, API design, debugging, concurrency, performance optimization).
   - If 'Behavioral': All 5 questions must be behavioral or situational (e.g. conflict resolution, leading initiatives, cross-functional collaboration, navigating ambiguity, managing tight deadlines).
   - If 'Mixed': Produce a balanced blend of 3 Technical questions covering core skills and 2 Behavioral questions assessing leadership, teamwork, or culture fit.
4. For EACH of the 5 questions, provide:
   - 'question': The exact question an interviewer would ask.
   - 'category': The category ('Technical', 'Behavioral', or 'Situational').
   - 'suggested_answer': A comprehensive, model candidate response.
     * For Behavioral questions, format the answer clearly using the STAR framework: [Situation, Task, Action, Result].
     * For Technical questions, explain key architectural concepts, trade-offs, and practical code/design patterns.
   - 'explanation': What specific signals the hiring committee is evaluating and actionable coaching tips to stand out.
5. Populate 'job_title' with "{job_title}" and 'interview_type' with "{interview_type}".
""".strip()

    return generate_structured_content(
        prompt=prompt,
        response_schema=InterviewGenerateResponse,
        temperature=0.3,
        client=client,
        error_schema_name="interview",
    )
