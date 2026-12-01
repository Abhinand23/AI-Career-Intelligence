"""
Resume router providing endpoints for resume document processing, text extraction,
and AI-powered resume matching against job descriptions using Gemini.
Separate from application CRUD routes to maintain modularity.
"""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from app.schemas import ResumeExtractResponse, ResumeMatchResponse
from app.services.gemini_service import analyze_resume_match
from app.services.pdf_service import extract_text_from_pdf

router = APIRouter(
    prefix="/api/resume",
    tags=["Resume"]
)


@router.post(
    "/extract",
    response_model=ResumeExtractResponse,
    status_code=status.HTTP_200_OK,
    summary="Extract text and metadata from PDF resume",
    description=(
        "Upload a PDF resume file via multipart/form-data. "
        "Extracts readable text and calculates metadata (page count, character count). "
        "Enforces a 5 MB file size limit and validates against corrupt, password-protected, "
        "empty, or scanned image-only PDFs."
    )
)
async def extract_resume_text(
    file: UploadFile = File(..., description="PDF resume file to extract (max 5 MB)")
) -> ResumeExtractResponse:
    """
    Endpoint for uploading a resume PDF and extracting its text content and metadata.
    """
    # 1. Validate that a file was uploaded and has a filename
    if not file or not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file was provided in the upload request."
        )

    # 2. Validate that the file extension is .pdf
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files (.pdf) are supported. Please upload a valid PDF document."
        )

    # 3. Read the binary content of the file
    try:
        file_bytes = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to read uploaded file: {str(e)}"
        )

    # 4. Delegate PDF extraction and validation to the PDF service
    extracted_data = extract_text_from_pdf(
        file_bytes=file_bytes,
        filename=file.filename
    )

    return ResumeExtractResponse(**extracted_data)


@router.post(
    "/match",
    response_model=ResumeMatchResponse,
    status_code=status.HTTP_200_OK,
    summary="Match PDF resume against job description using Gemini AI",
    description=(
        "Upload a PDF resume file and provide a job description via multipart/form-data. "
        "Job description must be between 10 and 10,000 characters. "
        "Extracts resume text, sends it to Gemini AI for evidence-based matching, and "
        "returns structured evaluation containing match score (0-100), matching skills, "
        "missing skills, improvement suggestions, and analysis summary."
    )
)
async def match_resume_with_job(
    file: UploadFile = File(..., description="PDF resume file (max 5 MB)"),
    job_description: str = Form(..., description="Target job description requirements (10 to 10,000 characters)")
) -> ResumeMatchResponse:
    """
    Endpoint for comparing a candidate resume against a job description using Gemini AI.
    """
    # 1. Validate job description input
    if not job_description or not job_description.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job description cannot be empty. Please provide the target job requirements."
        )

    clean_job_desc = job_description.strip()
    if len(clean_job_desc) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job description is too short. Please provide a detailed job description."
        )

    if len(clean_job_desc) > 10000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job description is too long. Maximum allowed length is 10,000 characters."
        )

    # 2. Validate uploaded file presence and extension
    if not file or not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file was provided in the upload request."
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files (.pdf) are supported. Please upload a valid PDF document."
        )

    # 3. Read the binary content of the PDF
    try:
        file_bytes = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to read uploaded file: {str(e)}"
        )

    # 4. Re-use existing PDF service (handles 5 MB limit, corruption, empty, scanned/blank, encrypted)
    extracted_data = extract_text_from_pdf(
        file_bytes=file_bytes,
        filename=file.filename
    )

    # 5. Perform Gemini AI analysis
    analysis = analyze_resume_match(
        resume_text=extracted_data["extracted_text"],
        job_description=clean_job_desc
    )

    # 6. Return combined metadata and structured analysis
    return ResumeMatchResponse(
        filename=extracted_data["filename"],
        character_count=extracted_data["character_count"],
        match_score=analysis.match_score,
        matching_skills=analysis.matching_skills,
        missing_skills=analysis.missing_skills,
        improvement_suggestions=analysis.improvement_suggestions,
        analysis_summary=analysis.analysis_summary
    )
