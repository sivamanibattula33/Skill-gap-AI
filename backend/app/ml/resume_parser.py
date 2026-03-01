"""
Resume text extraction from PDF using pdfplumber.
- Handles multi-page PDFs and preserves reading order.
- Normalizes whitespace for downstream NLP.
"""
from pathlib import Path
from typing import BinaryIO

import pdfplumber

from app.utils.exceptions import ResumeParseError


def extract_text_from_pdf(source: str | Path | BinaryIO) -> str:
    """
    Extract plain text from a PDF file.

    Why pdfplumber: preserves layout and table structure better than PyPDF2 for
    resume-style documents; no external binaries (unlike pdftotext). Good balance
    of quality and dependency footprint for production.

    Args:
        source: File path (str or Path) or file-like object (bytes/stream).

    Returns:
        Normalized full text of the document.

    Raises:
        ResumeParseError: If PDF is invalid, encrypted, or empty.
    """
    try:
        if isinstance(source, (str, Path)):
            path = Path(source)
            if not path.exists():
                raise ResumeParseError(f"File not found: {path}")
            with pdfplumber.open(path) as pdf:
                text = _pages_to_text(pdf)
        else:
            with pdfplumber.open(source) as pdf:
                text = _pages_to_text(pdf)
    except pdfplumber.pdfminer.pdfparser.PDFSyntaxError as e:
        raise ResumeParseError(f"Invalid or corrupted PDF: {e}") from e
    except Exception as e:
        if "ResumeParseError" in type(e).__name__:
            raise
        raise ResumeParseError(f"Failed to extract text from PDF: {e}") from e

    text = _normalize_text(text)
    if not text or not text.strip():
        raise ResumeParseError("PDF produced no extractable text (possibly image-only or empty).")
    return text


def _pages_to_text(pdf: pdfplumber.PDF) -> str:
    """Concatenate text from all pages in order."""
    parts = []
    for page in pdf.pages:
        page_text = page.extract_text()
        if page_text:
            parts.append(page_text)
    return "\n\n".join(parts)


def _normalize_text(text: str) -> str:
    """Collapse whitespace and strip for consistent NLP input."""
    import re
    text = re.sub(r"\s+", " ", text)
    return text.strip()
