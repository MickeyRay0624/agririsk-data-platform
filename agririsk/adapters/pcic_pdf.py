"""Bounded local PDF text extraction. This function does not send data to a model."""

from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO

from pypdf import PdfReader


@dataclass(frozen=True)
class ReportPage:
    number: int
    text: str
    text_hash: str


@dataclass(frozen=True)
class ParsedReport:
    file_hash: str
    pages: tuple[ReportPage, ...]


def extract_pages(content: bytes, max_upload_mb: int = 10, max_pages: int = 20) -> ParsedReport:
    if max_upload_mb <= 0 or max_pages <= 0:
        raise ValueError("Report limits must be positive")
    if len(content) > max_upload_mb * 1024 * 1024:
        raise ValueError("PDF exceeds the configured file size")
    if not content.startswith(b"%PDF-"):
        raise ValueError("Expected a PDF document")
    reader = PdfReader(BytesIO(content))
    if reader.is_encrypted:
        raise ValueError("Encrypted PDFs require a separate approved workflow")
    if not 0 < len(reader.pages) <= max_pages:
        raise ValueError("PDF page count is outside the configured limit")
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(ReportPage(number, text, sha256(text.encode()).hexdigest()))
    return ParsedReport(sha256(content).hexdigest(), tuple(pages))
