from pathlib import Path

import pytest
from conftest import GOOD_CV, write_docx, write_pdf

from cvlens import parser
from cvlens.parser import ExtractionError, FileTooLargeError, UnsupportedFormatError, extract_text


def test_pdf_text_is_extracted(good_pdf: Path) -> None:
    text = extract_text(good_pdf)
    assert "alex.taylor@example.com" in text
    assert "Work Experience" in text


def test_docx_text_is_extracted(good_docx: Path) -> None:
    # Regression: v0 imported Document from xml.dom.minidom, so every DOCX crashed.
    text = extract_text(good_docx)
    assert "Professional Summary" in text


def test_docx_tables_are_included(tmp_path: Path) -> None:
    path = write_docx(tmp_path / "table.docx", "Skills", table_rows=["Python and SQL"])
    assert "Python and SQL" in extract_text(path)


def test_pdf_with_image_only_page_does_not_crash(tmp_path: Path) -> None:
    # Regression: page.extract_text() returns None for pages with no text layer.
    path = write_pdf(tmp_path / "scan.pdf", GOOD_CV, blank_first_page=True)
    assert "Alex Taylor" in extract_text(path)


def test_txt_is_supported(good_txt: Path) -> None:
    assert extract_text(good_txt) == GOOD_CV


def test_extension_is_case_insensitive(tmp_path: Path) -> None:
    path = write_pdf(tmp_path / "CV.PDF", "Hello")
    assert "Hello" in extract_text(path)


def test_missing_file_raises() -> None:
    with pytest.raises(FileNotFoundError):
        extract_text("does/not/exist.pdf")


def test_unsupported_format_raises(tmp_path: Path) -> None:
    path = tmp_path / "cv.odt"
    path.write_text("x")
    with pytest.raises(UnsupportedFormatError):
        extract_text(path)


def test_large_file_is_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(parser, "MAX_FILE_BYTES", 10)
    path = tmp_path / "cv.txt"
    path.write_text("x" * 11)
    with pytest.raises(FileTooLargeError):
        extract_text(path)


def test_corrupt_file_raises_friendly_error(tmp_path: Path) -> None:
    path = tmp_path / "broken.pdf"
    path.write_bytes(b"not really a pdf")
    with pytest.raises(ExtractionError):
        extract_text(path)
