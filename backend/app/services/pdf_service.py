"""
Service for extracting text and metadata from PDF files using pypdf.
Handles empty files, corrupted PDFs, encrypted/password-protected PDFs,
and scanned image PDFs containing no extractable text.
"""

import io
from fastapi import HTTPException
from pypdf import PdfReader
from pypdf.errors import PdfReadError

# 5 MB maximum file upload size
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5,242,880 bytes


def extract_text_from_pdf(file_bytes: bytes, filename: str) -> dict:
    """
    Extracts text and metadata from PDF file bytes.

    Args:
        file_bytes: Raw binary content of the uploaded PDF file.
        filename: Name of the uploaded file for reporting metadata.

    Returns:
        dict: Containing 'filename', 'page_count', 'character_count', and 'extracted_text'.

    Raises:
        HTTPException:
            - 400 if the file is empty.
            - 400 if the file exceeds the 5 MB limit.
            - 400 if the PDF is password-protected/encrypted.
            - 400 if the PDF is invalid or corrupted.
            - 400 if the PDF contains no extractable text (e.g. scanned image).
    """
    # 1. Check for empty file
    if not file_bytes or len(file_bytes) == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty. Please upload a valid PDF document."
        )

    # 2. Check 5 MB upload size limit
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail="File size exceeds the 5 MB limit. Please upload a smaller PDF."
        )

    # 3. Read and parse the PDF structure
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except (PdfReadError, Exception) as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid or corrupted PDF file: {str(e)}"
        )

    # 4. Check if the PDF is password protected or encrypted
    if reader.is_encrypted:
        raise HTTPException(
            status_code=400,
            detail="PDF is password-protected or encrypted. Please upload an unprotected PDF."
        )

    # 5. Check page count
    total_pages = len(reader.pages)
    if total_pages == 0:
        raise HTTPException(
            status_code=400,
            detail="The PDF contains no pages."
        )

    # 6. Extract text from each page
    extracted_page_texts = []
    for page in reader.pages:
        try:
            page_text = page.extract_text()
            if page_text:
                extracted_page_texts.append(page_text.strip())
        except Exception:
            # If a specific page fails to extract, continue to next pages
            continue

    combined_text = "\n\n".join([text for text in extracted_page_texts if text]).strip()

    # 7. Check if extractable text was found (handle scanned/image-only PDFs)
    if not combined_text:
        raise HTTPException(
            status_code=400,
            detail="No extractable text found in PDF. Scanned or image-only PDFs are not supported."
        )

    return {
        "filename": filename,
        "page_count": total_pages,
        "character_count": len(combined_text),
        "extracted_text": combined_text
    }
