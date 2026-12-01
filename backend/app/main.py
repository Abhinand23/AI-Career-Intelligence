"""
AI Career Intelligence Platform - Backend API
FastAPI entry point with health check endpoint, database initialization, and application routes.
"""

import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
import app.models  # Import models so Base.metadata is aware of the Application table
from app.routers import applications, interview, resume

# Explicitly load .env file from the backend folder
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_FILE)

# Automatically create all database tables defined in SQLAlchemy models if they do not exist
Base.metadata.create_all(bind=engine)

# Default origins for local development
DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


def get_allowed_origins() -> List[str]:
    """
    Retrieve allowed CORS origins from the ALLOWED_ORIGINS environment variable.
    Supports comma-separated origins. Defaults to local development origins.
    Security constraint: Wildcard origins ('*') are rejected because credentials
    are enabled (allow_credentials=True).
    """
    raw_origins = os.getenv("ALLOWED_ORIGINS", "").strip()
    if not raw_origins:
        return list(DEFAULT_ALLOWED_ORIGINS)

    parsed = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
    # Reject wildcard origin '*' when credentials are enabled as per CORS specifications
    filtered = [origin for origin in parsed if origin != "*"]
    return filtered if filtered else list(DEFAULT_ALLOWED_ORIGINS)


def health_check():
    """
    Health check endpoint to verify that the backend server is running.
    """
    return {
        "status": "running",
        "message": "Backend is working"
    }


def create_app(origins: Optional[List[str]] = None) -> FastAPI:
    """
    Factory function to initialize the FastAPI app with configured CORS and routes.
    """
    application = FastAPI(
        title="AI Career Intelligence Platform API",
        description="Backend service for AI Career Intelligence Platform",
        version="0.1.0"
    )

    allowed_origins = origins if origins is not None else get_allowed_origins()

    # Configure CORS (Cross-Origin Resource Sharing)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include Application CRUD Router
    application.include_router(applications.router)

    # Include Resume Processing Router
    application.include_router(resume.router)

    # Include Interview Preparation Router
    application.include_router(interview.router)

    # Register Health Check
    application.add_api_route(
        "/api/health",
        health_check,
        methods=["GET"],
        tags=["Health"],
        summary="Health Check",
        description="Verify backend server operational status"
    )

    return application


# Default application instance for uvicorn and module imports
app = create_app()
