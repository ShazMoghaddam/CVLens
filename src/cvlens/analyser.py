"""
analyser.py
-----------
Runs the full CVLens pipeline and returns a report.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path

from .feedback_generator import generate_feedback
from .parser import extract_text
from .quality_checks import analyse_quality, word_count
from .section_detector import HEADER_SECTION, detect_sections
from .skills_extractor import extract_skills


@dataclass
class CVReport:
    """Everything CVLens found in one CV."""

    file: str
    word_count: int
    sections: list[str]
    skills: dict[str, list[str]]
    feedback: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def analyse_text(text: str, source: str = "<text>") -> CVReport:
    """Analyses CV text that has already been extracted."""
    sections = detect_sections(text)
    skills = extract_skills(text)
    words = word_count(text)
    issues = analyse_quality(sections, total_words=words)
    return CVReport(
        file=source,
        word_count=words,
        sections=[name for name, body in sections.items() if name != HEADER_SECTION and body],
        skills=skills,
        feedback=generate_feedback(issues, skills),
    )


def analyse_cv(file_path: str | Path) -> CVReport:
    """
    Reads a CV file and analyses it.

    Parameters:
        file_path: Path to a PDF, DOCX or TXT file.

    Returns:
        A ``CVReport``.
    """
    path = Path(file_path)
    return analyse_text(extract_text(path), source=path.name)
