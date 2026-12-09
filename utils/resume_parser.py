"""Read text out of PDF and DOCX resumes."""

from pathlib import Path

import pdfplumber
from docx import Document


class ResumeReadError(Exception):
    """Raised when a resume file cannot be read."""


def _read_pdf(path):
    pages = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                pages.append(page_text)
    return "\n".join(pages)


def _read_docx(path):
    document = Document(path)
    parts = [paragraph.text for paragraph in document.paragraphs]
    # Many resumes put content inside tables, so read those too.
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def extract_text(file_path):
    """Return the text of a .pdf or .docx file."""
    path = Path(file_path)
    suffix = path.suffix.lower()

    try:
        if suffix == ".pdf":
            text = _read_pdf(path)
        elif suffix == ".docx":
            text = _read_docx(path)
        else:
            raise ResumeReadError(f"Unsupported file type: {suffix}. Use PDF or DOCX.")
    except ResumeReadError:
        raise
    except Exception as error:
        raise ResumeReadError(f"Could not read {path.name}: {error}") from error

    text = text.strip()
    if not text:
        raise ResumeReadError(
            f"No text found in {path.name}. It may be a scanned image; "
            "please upload a text-based PDF or DOCX."
        )
    return text
