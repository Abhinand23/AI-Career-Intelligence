"""
Unit and integration test suite for Resume PDF Extraction (Phase 6.3).

Tests the following scenarios:
1. Successful text extraction from a valid PDF (verifying extracted_text, filename, page_count, character_count).
2. Rejection of non-PDF file extensions (e.g., .docx, .txt).
3. Rejection of empty files (0 bytes).
4. Rejection of corrupted / malformed PDF files.
5. Rejection of password-protected / encrypted PDFs.
6. Rejection of PDFs with no extractable text (blank or scanned image PDFs).
7. Rejection of files exceeding the 5 MB size limit.
8. Non-regression check: existing endpoints (/api/health and /api/applications) remain operational.
"""

import io
from fastapi.testclient import TestClient
from pypdf import PdfReader, PdfWriter

from app.main import app

client = TestClient(app)


def create_sample_pdf_bytes(text: str = "Software Engineer Resume\nPython, FastAPI, React") -> bytes:
    """Helper to generate a valid PDF containing extractable text in memory."""
    # A valid minimal PDF template with text stream
    raw_pdf = f"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >>
endobj
4 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
5 0 obj
<< /Length {len(text) + 30} >>
stream
BT
/F1 12 Tf
72 712 Td
({text}) Tj
ET
endstream
endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000227 00000 n 
0000000301 00000 n 
trailer
<< /Size 6 /Root 1 0 R >>
startxref
400
%%EOF""".encode("latin-1")

    reader = PdfReader(io.BytesIO(raw_pdf))
    writer = PdfWriter()
    writer.append(reader)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def create_blank_pdf_bytes() -> bytes:
    """Helper to generate a valid PDF with no extractable text (simulating scanned/empty PDF)."""
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def create_encrypted_pdf_bytes(password: str = "secret123") -> bytes:
    """Helper to generate a password-protected PDF in memory."""
    sample_bytes = create_sample_pdf_bytes("Confidential Information")
    reader = PdfReader(io.BytesIO(sample_bytes))
    writer = PdfWriter()
    writer.append(reader)
    writer.encrypt(password)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def test_successful_pdf_extraction():
    """Test 1: Successfully extract text from a valid PDF."""
    pdf_bytes = create_sample_pdf_bytes("John Doe Resume - Full Stack Developer")
    files = {
        "file": ("john_doe_resume.pdf", pdf_bytes, "application/pdf")
    }

    response = client.post("/api/resume/extract", files=files)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    
    data = response.json()
    assert data["filename"] == "john_doe_resume.pdf"
    assert data["page_count"] == 1
    assert "John Doe Resume" in data["extracted_text"]
    assert data["character_count"] == len(data["extracted_text"])
    print("PASS: test_successful_pdf_extraction")


def test_reject_non_pdf_file():
    """Test 2: Rejection of non-PDF file extension."""
    files = {
        "file": ("resume.docx", b"PK\x03\x04 fake docx binary data", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    }

    response = client.post("/api/resume/extract", files=files)
    assert response.status_code == 400
    assert "Only PDF files" in response.json()["detail"]
    print("PASS: test_reject_non_pdf_file")


def test_reject_empty_file():
    """Test 3: Rejection of an empty (0 byte) file."""
    files = {
        "file": ("empty.pdf", b"", "application/pdf")
    }

    response = client.post("/api/resume/extract", files=files)
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()
    print("PASS: test_reject_empty_file")


def test_reject_corrupted_pdf():
    """Test 4: Rejection of a malformed or corrupted PDF."""
    files = {
        "file": ("corrupted.pdf", b"%PDF-1.4 completely corrupted binary content not valid xref", "application/pdf")
    }

    response = client.post("/api/resume/extract", files=files)
    assert response.status_code == 400
    assert "corrupted" in response.json()["detail"].lower() or "invalid" in response.json()["detail"].lower()
    print("PASS: test_reject_corrupted_pdf")


def test_reject_password_protected_pdf():
    """Test 5: Rejection of password-protected / encrypted PDF."""
    encrypted_bytes = create_encrypted_pdf_bytes("mypassword")
    files = {
        "file": ("locked_resume.pdf", encrypted_bytes, "application/pdf")
    }

    response = client.post("/api/resume/extract", files=files)
    assert response.status_code == 400
    assert "password-protected" in response.json()["detail"].lower() or "encrypted" in response.json()["detail"].lower()
    print("PASS: test_reject_password_protected_pdf")


def test_reject_scanned_or_empty_text_pdf():
    """Test 6: Rejection of a PDF with no extractable text (scanned/blank)."""
    blank_bytes = create_blank_pdf_bytes()
    files = {
        "file": ("scanned_resume.pdf", blank_bytes, "application/pdf")
    }

    response = client.post("/api/resume/extract", files=files)
    assert response.status_code == 400
    assert "no extractable text" in response.json()["detail"].lower()
    print("PASS: test_reject_scanned_or_empty_text_pdf")


def test_reject_oversized_file():
    """Test 7: Rejection of file exceeding the 5 MB limit."""
    # Create fake oversized file (5 MB + 1 KB)
    oversized_bytes = b"%PDF-1.4 " + (b"A" * (5 * 1024 * 1024 + 1024))
    files = {
        "file": ("giant_resume.pdf", oversized_bytes, "application/pdf")
    }

    response = client.post("/api/resume/extract", files=files)
    assert response.status_code in (400, 413)
    assert "5 mb" in response.json()["detail"].lower()
    print("PASS: test_reject_oversized_file")


def test_existing_endpoints_unaffected():
    """Test 8: Ensure existing /api/health and /api/applications still function."""
    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "running"

    apps_res = client.get("/api/applications")
    assert apps_res.status_code == 200
    assert isinstance(apps_res.json(), list)
    print("PASS: test_existing_endpoints_unaffected")


if __name__ == "__main__":
    print("\n--- Running Resume PDF Extraction Tests ---")
    test_successful_pdf_extraction()
    test_reject_non_pdf_file()
    test_reject_empty_file()
    test_reject_corrupted_pdf()
    test_reject_password_protected_pdf()
    test_reject_scanned_or_empty_text_pdf()
    test_reject_oversized_file()
    test_existing_endpoints_unaffected()
    print("\n--- ALL RESUME PDF EXTRACTION TESTS PASSED! ---")
