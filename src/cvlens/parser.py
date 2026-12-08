"""
parser.py
---------
Extracts raw text from CV files (PDF, DOCX and plain text).
"""

from __future__ import annotations

from pathlib import Path

import docx
import pdfplumber

#: Largest file CVLens will open. CVs are rarely over 1 MB, and the cap stops a
#: huge or malicious file from tying up memory and CPU.
MAX_FILE_BYTES = 10 * 1024 * 1024

SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".txt")


class CVLensError(Exception):
    """Base error for problems CVLens reports to the user."""


class UnsupportedFormatError(CVLensError):
    """Raised when the file type is not PDF, DOCX or TXT."""


class FileTooLargeError(CVLensError):
    """Raised when the file is bigger than ``MAX_FILE_BYTES``."""


class ExtractionError(CVLensError):
    """Raised when a supported file cannot be read (corrupt, encrypted, etc.)."""


def extract_text(file_path: str | Path) -> str:
    """
    Detects the file type and extracts its text.

    Parameters:
        file_path: Path to the CV file.

    Returns:
        The extracted text, one line per line of the original document.

    Raises:
        FileNotFoundError: If the file does not exist.
        UnsupportedFormatError: If the extension is not supported.
        FileTooLargeError: If the file is over ``MAX_FILE_BYTES``.
        ExtractionError: If the file is supported but cannot be read.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(SUPPORTED_EXTENSIONS)
        raise UnsupportedFormatError(f"Unsupported file type '{ext or path.name}'. Use one of: {supported}")

    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        raise FileTooLargeError(f"File is {size / 1_048_576:.1f} MB; the limit is {MAX_FILE_BYTES // 1_048_576} MB")

    try:
        if ext == ".pdf":
            return _extract_pdf(path)
        if ext == ".docx":
            return _extract_docx(path)
        return path.read_text(encoding="utf-8", errors="replace")
    except CVLensError:
        raise
    except Exception as exc:  # third-party parsers raise many different types
        raise ExtractionError(f"Could not read {path.name}: {exc}") from exc


def _extract_pdf(path: Path) -> str:
    with pdfplumber.open(path) as pdf:
        # Image-only (scanned) pages return None, so fall back to "".
        return "\n".join(page.extract_text() or "" for page in pdf.pages)


def _extract_docx(path: Path) -> str:
    document = docx.Document(str(path))
    lines = [para.text for para in document.paragraphs]

    # Many CV templates put content in tables, which paragraphs alone miss.
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                lines.extend(para.text for para in cell.paragraphs)

    return "\n".join(lines)
