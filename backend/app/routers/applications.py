"""
CRUD API endpoints for job applications.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Application
from app.schemas import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    MessageResponse,
)

router = APIRouter(
    prefix="/api/applications",
    tags=["Applications"]
)


@router.get(
    "",
    response_model=List[ApplicationResponse],
    summary="List all job applications",
    description="Retrieve all stored job applications. Returns an empty list if none exist."
)
def get_applications(db: Session = Depends(get_db)):
    """
    Fetch all applications from the database, ordered by most recently created first.
    """
    try:
        applications = db.query(Application).order_by(Application.id.desc()).all()
        return applications
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while retrieving applications."
        )


@router.get(
    "/{id}",
    response_model=ApplicationResponse,
    summary="Get application by ID",
    description="Retrieve details for a specific job application by its ID."
)
def get_application(id: int, db: Session = Depends(get_db)):
    """
    Fetch a single application by ID. Raises HTTP 404 if not found.
    """
    try:
        application = db.query(Application).filter(Application.id == id).first()
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"A database error occurred while retrieving application with ID {id}."
        )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application with ID {id} not found"
        )
    return application


@router.post(
    "",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new job application",
    description="Validate incoming data, insert a new application record into SQLite, and return it."
)
def create_application(
    application_in: ApplicationCreate,
    db: Session = Depends(get_db)
):
    """
    Create and persist a new job application record.
    Safely commits or rolls back on database failure.
    """
    new_application = Application(
        company_name=application_in.company_name,
        job_role=application_in.job_role,
        application_date=application_in.application_date,
        location=application_in.location,
        job_type=application_in.job_type,
        status=application_in.status,
        job_description=application_in.job_description,
    )
    try:
        db.add(new_application)
        db.commit()
        db.refresh(new_application)
        return new_application
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while creating the application."
        )
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while creating the application."
        )


@router.put(
    "/{id}",
    response_model=ApplicationResponse,
    summary="Update a job application",
    description="Update fields of an existing job application by ID. Returns 404 if not found."
)
def update_application(
    id: int,
    application_in: ApplicationUpdate,
    db: Session = Depends(get_db)
):
    """
    Update fields of an existing application.
    Safely commits or rolls back on database failure.
    """
    try:
        application = db.query(Application).filter(Application.id == id).first()
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"A database error occurred while retrieving application with ID {id}."
        )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application with ID {id} not found"
        )

    # Extract only the fields explicitly provided in the request body
    update_data = application_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(application, field, value)

    try:
        db.commit()
        db.refresh(application)
        return application
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"A database error occurred while updating application with ID {id}."
        )
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred while updating application with ID {id}."
        )


@router.delete(
    "/{id}",
    response_model=MessageResponse,
    summary="Delete a job application",
    description="Remove a job application from the database by ID. Returns 404 if not found."
)
def delete_application(id: int, db: Session = Depends(get_db)):
    """
    Delete a job application from the database.
    Safely commits or rolls back on database failure.
    """
    try:
        application = db.query(Application).filter(Application.id == id).first()
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"A database error occurred while retrieving application with ID {id}."
        )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application with ID {id} not found"
        )

    try:
        db.delete(application)
        db.commit()
        return MessageResponse(
            message=f"Application with ID {id} deleted successfully"
        )
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"A database error occurred while deleting application with ID {id}."
        )
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred while deleting application with ID {id}."
        )
