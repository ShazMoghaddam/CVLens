"""
feedback_generator.py
---------------------
Turns detected issues into clear, actionable advice.
"""

from __future__ import annotations

from .quality_checks import Issue

#: Issue code -> advice. Keyed by code, so rewording a message never breaks it.
ADVICE: dict[str, str] = {
    "missing_summary": "Add a two to three line summary at the top saying who you are and what you're looking for.",
    "missing_skills": "Add a Skills section so recruiters and screening tools can spot your strengths quickly.",
    "missing_experience": "Add an Experience section, even with projects, freelance or volunteer work.",
    "missing_education": "Add an Education section with your qualifications and any relevant courses.",
    "weak_summary": "Expand your summary to cover your focus, key strengths and the role you want.",
    "weak_skills": "List more of your skills, grouped (for example languages, tools, soft skills).",
    "weak_experience": "Describe each role with a few bullets on what you did and the results.",
    "weak_education": "Add your institution, qualification and dates to the Education section.",
    "no_email": "Add a professional email address near your name.",
    "too_short": "Add more detail on your experience and achievements; aim for one to two pages.",
    "too_long": "Cut older or less relevant detail; most CVs work best at one to two pages.",
    "no_bullets": "Use bullet points in your Experience section so it is easy to scan.",
    "few_action_verbs": "Start experience bullets with strong verbs such as built, led, improved or delivered.",
    "no_metrics": "Add numbers to show impact, for example 'cut report time by 40%'.",
    "no_technical_skills": "Mention the technical skills the roles you're applying for expect.",
}


def generate_feedback(issues: list[Issue], skills: dict[str, list[str]]) -> list[dict[str, str]]:
    """
    Converts issues into actionable feedback.

    Parameters:
        issues: Issues from ``analyse_quality``.
        skills: Skills from ``extract_skills``.

    Returns:
        One dict per item with ``code``, ``severity``, ``message`` and ``advice``.
    """
    items = list(issues)
    if not skills.get("technical"):
        items.append(Issue("no_technical_skills", "low", "No technical skills recognised"))

    return [{**issue.to_dict(), "advice": ADVICE.get(issue.code, issue.message)} for issue in items]
