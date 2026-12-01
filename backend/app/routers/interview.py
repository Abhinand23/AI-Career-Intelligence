"""
Interview Preparation router providing endpoints for generating tailored interview questions
and model answers using Gemini AI.
Separate from application CRUD and resume routes to maintain modularity.
"""

from fastapi import APIRouter, status
from app.schemas import InterviewGenerateRequest, InterviewGenerateResponse
from app.services.interview_service import generate_interview_questions

router = APIRouter(
    prefix="/api/interview",
    tags=["Interview Prep"]
)


@router.post(
    "/generate",
    response_model=InterviewGenerateResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate tailored interview questions with suggested answers",
    description=(
        "Accepts a job title, job description, and interview focus type (Technical, Behavioral, or Mixed). "
        "Prompts Gemini AI to generate exactly 5 realistic, high-yield interview questions, "
        "complete with model answers (demonstrating the STAR method for behavioral questions) "
        "and explanations of interviewer evaluation criteria."
    )
)
async def generate_questions(
    request: InterviewGenerateRequest
) -> InterviewGenerateResponse:
    """
    Generate 5 tailored interview questions based on job requirements and interview format.
    """
    return generate_interview_questions(
        job_title=request.job_title.strip(),
        job_description=request.job_description.strip(),
        interview_type=request.interview_type.value
    )
