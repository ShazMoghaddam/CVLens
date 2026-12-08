"""
section_detector.py
-------------------
Splits CV text into sections by recognising heading lines.
"""

from __future__ import annotations

import re

#: Section name -> headings that start it. Matched against the whole line, so
#: "5 years of experience in SQL" is body text, not an Experience heading.
SECTION_HEADERS: dict[str, tuple[str, ...]] = {
    "summary": (
        "summary",
        "professional summary",
        "profile",
        "professional profile",
        "personal profile",
        "personal statement",
        "about me",
        "objective",
        "career objective",
    ),
    "skills": (
        "skills",
        "technical skills",
        "key skills",
        "core skills",
        "core competencies",
        "skills and competencies",
    ),
    "experience": (
        "experience",
        "work experience",
        "professional experience",
        "relevant experience",
        "employment",
        "employment history",
        "work history",
        "career history",
    ),
    "education": (
        "education",
        "education and training",
        "qualifications",
        "academic background",
    ),
    "projects": ("projects", "key projects", "selected projects", "portfolio"),
    "certifications": ("certifications", "certificates", "courses", "training"),
}

#: Text before the first heading (usually name and contact details).
HEADER_SECTION = "header"

_HEADING_TO_SECTION = {heading: name for name, headings in SECTION_HEADERS.items() for heading in headings}
_CLEAN = re.compile(r"[^a-z& ]+")


def _normalise_heading(line: str) -> str:
    """Lowercase, drop punctuation such as ':' or '|', and collapse spaces."""
    text = _CLEAN.sub(" ", line.lower()).replace("&", " and ")
    return " ".join(text.split())


def match_heading(line: str) -> str | None:
    """Returns the section name if ``line`` is a heading, otherwise None."""
    if len(line.strip()) > 40:  # headings are short
        return None
    return _HEADING_TO_SECTION.get(_normalise_heading(line))


def detect_sections(text: str) -> dict[str, str]:
    """
    Splits CV text into sections.

    Parameters:
        text: Raw CV text.

    Returns:
        Section name -> section body (heading line excluded). Text before the
        first heading goes under ``"header"``. If a heading appears twice, the
        two bodies are joined rather than the first being lost.
    """
    sections: dict[str, list[str]] = {HEADER_SECTION: []}
    current = HEADER_SECTION

    for line in text.splitlines():
        section = match_heading(line)
        if section:
            current = section
            sections.setdefault(current, [])
            continue
        sections[current].append(line)

    return {name: "\n".join(lines).strip() for name, lines in sections.items()}
