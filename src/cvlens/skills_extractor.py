"""
skills_extractor.py
-------------------
Finds skills in CV text with spaCy's PhraseMatcher.
"""

from __future__ import annotations

from functools import lru_cache

from spacy.matcher import PhraseMatcher

from .nlp import get_nlp

#: Category -> skills, written the way they should be displayed. Matching is
#: case-insensitive and works for multi-word skills like "machine learning".
SKILL_TAXONOMY: dict[str, tuple[str, ...]] = {
    "technical": (
        "Python",
        "SQL",
        "Java",
        "JavaScript",
        "TypeScript",
        "C++",
        "Machine Learning",
        "Deep Learning",
        "Natural Language Processing",
        "NLP",
        "Computer Vision",
        "Statistics",
        "Data Analysis",
        "Data Visualisation",
        "Data Visualization",
        "Data Engineering",
        "ETL",
        "A/B Testing",
        "Time Series",
        "Pandas",
        "NumPy",
        "scikit-learn",
        "TensorFlow",
        "PyTorch",
        "spaCy",
        "Matplotlib",
        "Seaborn",
        "Plotly",
        "Flask",
        "FastAPI",
        "Django",
        "REST APIs",
        "HTML",
        "CSS",
        "React",
    ),
    "tools": (
        "Git",
        "GitHub",
        "Docker",
        "Kubernetes",
        "AWS",
        "Azure",
        "GCP",
        "Excel",
        "Power BI",
        "Tableau",
        "Looker",
        "Jupyter",
        "Airflow",
        "Spark",
        "Snowflake",
        "PostgreSQL",
        "MySQL",
        "MongoDB",
        "Linux",
        "Jira",
    ),
    "soft": (
        "Communication",
        "Teamwork",
        "Collaboration",
        "Leadership",
        "Problem Solving",
        "Problem-Solving",
        "Critical Thinking",
        "Stakeholder Management",
        "Time Management",
        "Attention to Detail",
        "Mentoring",
        "Presentation",
        "Adaptability",
    ),
}

# Spelling variants that should be reported under one name.
_CANONICAL = {
    "data visualization": "Data Visualisation",
    "problem-solving": "Problem Solving",
    "nlp": "Natural Language Processing",
}


@lru_cache(maxsize=1)
def _build_matcher() -> PhraseMatcher:
    nlp = get_nlp()
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    for category, skills in SKILL_TAXONOMY.items():
        matcher.add(category, [nlp.make_doc(skill) for skill in skills])
    return matcher


def _display_names() -> dict[str, str]:
    names = {skill.lower(): skill for skills in SKILL_TAXONOMY.values() for skill in skills}
    names.update(_CANONICAL)
    return names


def extract_skills(text: str) -> dict[str, list[str]]:
    """
    Extracts skills from CV text.

    Parameters:
        text: CV text.

    Returns:
        ``{"technical": [...], "tools": [...], "soft": [...]}``. Each list is
        de-duplicated and sorted alphabetically.
    """
    nlp = get_nlp()
    doc = nlp.make_doc(text)  # tokenising is all PhraseMatcher needs
    matcher = _build_matcher()
    names = _display_names()

    found: dict[str, set[str]] = {category: set() for category in SKILL_TAXONOMY}
    for match_id, start, end in matcher(doc):
        category = nlp.vocab.strings[match_id]
        found[category].add(names[doc[start:end].text.lower()])

    return {category: sorted(skills, key=str.lower) for category, skills in found.items()}
