"""
Pydantic schemas for request and response validation in the AI Career Intelligence Platform.
"""

from datetime import date, datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ApplicationBase(BaseModel):
    """
    Base schema containing shared application fields.
    """
    company_name: str = Field(..., min_length=1, description="Name of the company (required)")
    job_role: str = Field(..., min_length=1, description="Job role or title (required)")
    application_date: date = Field(default_factory=date.today, description="Date of application")
    location: Optional[str] = Field(None, description="Job location (e.g. Bangalore, Remote)")
    job_type: str = Field(default="Full-time", description="Job type: Full-time, Internship, etc.")
    status: str = Field(default="Applied", description="Current status: Applied, Assessment, Interview, Offer, Rejected")
    job_description: Optional[str] = Field(None, description="Optional job description or notes")


class ApplicationCreate(ApplicationBase):
    """
    Schema for creating a new job application via POST /api/applications.
    Inherits all required fields from ApplicationBase.
    """
    pass


class ApplicationUpdate(BaseModel):
    """
    Schema for updating an existing job application via PUT /api/applications/{id}.
    All fields are optional to allow updating only the fields that changed.
    """
    company_name: Optional[str] = Field(None, min_length=1, description="Updated company name")
    job_role: Optional[str] = Field(None, min_length=1, description="Updated job role")
    application_date: Optional[date] = Field(None, description="Updated application date")
    location: Optional[str] = Field(None, description="Updated location")
    job_type: Optional[str] = Field(None, description="Updated job type")
    status: Optional[str] = Field(None, description="Updated application status")
    job_description: Optional[str] = Field(None, description="Updated job description or notes")


class ApplicationResponse(ApplicationBase):
    """
    Schema for returning an application in API responses.
    Includes the database-generated ID and created_at timestamp.
    """
    id: int
    created_at: datetime

    # Enable ORM mode so Pydantic can read attributes from SQLAlchemy model instances
    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    """
    Generic response schema for messages (e.g. deletion confirmation).
    """
    message: str


class ResumeExtractResponse(BaseModel):
    """
    Response schema for extracted resume text and metadata.
    """
    filename: str = Field(..., description="Original name of the uploaded PDF file")
    page_count: int = Field(..., description="Number of pages in the PDF")
    character_count: int = Field(..., description="Total number of characters extracted")
    extracted_text: str = Field(..., description="Cleaned text extracted from the PDF")


class ResumeMatchAnalysis(BaseModel):
    """
    Structured analysis fields produced by Gemini comparing resume vs job description.
    """
    match_score: int = Field(
        ...,
        ge=0,
        le=100,
        description="Relevance match score from 0 to 100 based strictly on resume evidence"
    )
    matching_skills: list[str] = Field(
        default_factory=list,
        description="Skills and qualifications present in both the resume and job requirements"
    )
    missing_skills: list[str] = Field(
        default_factory=list,
        description="Key skills and requirements mentioned in the job description that are missing from the resume"
    )
    improvement_suggestions: list[str] = Field(
        default_factory=list,
        description="Actionable recommendations for the candidate to improve alignment with the job"
    )
    analysis_summary: str = Field(
        ...,
        description="Concise summary explaining the match score and candidate fit"
    )


class ResumeMatchResponse(ResumeMatchAnalysis):
    """
    Complete API response for /api/resume/match including file metadata.
    """
    filename: str = Field(..., description="Original name of the uploaded PDF resume")
    character_count: int = Field(..., description="Total characters in the extracted resume")


class InterviewType(str, Enum):
    """
    Supported interview focus areas.
    """
    TECHNICAL = "Technical"
    BEHAVIORAL = "Behavioral"
    MIXED = "Mixed"


class InterviewQuestion(BaseModel):
    """
    A single interview question with role-specific candidate coaching.
    """
    question: str = Field(..., description="The interview question text")
    category: str = Field(..., description="Category: Technical, Behavioral, or Situational")
    suggested_answer: str = Field(..., description="Exemplary model answer (using STAR framework for behavioral or technical reasoning for technical)")
    explanation: str = Field(..., description="Explanation of what the interviewer evaluates and tips to excel")


class InterviewGenerateRequest(BaseModel):
    """
    Request schema for generating tailored interview questions.
    """
    job_title: str = Field(..., min_length=2, max_length=150, description="Target job title (e.g. Full Stack Developer)")
    job_description: str = Field(..., min_length=10, description="Target job description requirements and responsibilities")
    interview_type: InterviewType = Field(default=InterviewType.MIXED, description="Interview focus: Technical, Behavioral, or Mixed")


class InterviewGenerateResponse(BaseModel):
    """
    Response schema returning exactly 5 tailored interview questions with suggested answers.
    """
    job_title: str = Field(..., description="Target job title")
    interview_type: str = Field(..., description="Selected interview format (Technical, Behavioral, or Mixed)")
    questions: list[InterviewQuestion] = Field(..., min_length=5, max_length=5, description="Exactly 5 tailored interview questions")



