"""CVLens: analyse CVs and get clear, actionable feedback."""

from .analyser import CVReport, analyse_cv, analyse_text
from .parser import (
    CVLensError,
    ExtractionError,
    FileTooLargeError,
    UnsupportedFormatError,
    extract_text,
)

__version__ = "1.0.0"

__all__ = [
    "CVLensError",
    "CVReport",
    "ExtractionError",
    "FileTooLargeError",
    "UnsupportedFormatError",
    "__version__",
    "analyse_cv",
    "analyse_text",
    "extract_text",
]
