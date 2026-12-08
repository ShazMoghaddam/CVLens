import pytest

from cvlens.feedback_generator import ADVICE, generate_feedback
from cvlens.quality_checks import Issue, analyse_quality, bullet_lines, count_action_verb_bullets
from cvlens.section_detector import detect_sections, match_heading
from cvlens.skills_extractor import extract_skills


def codes(issues: list[Issue]) -> set[str]:
    return {issue.code for issue in issues}


# Sections ------------------------------------------------------------------


def test_sections_are_detected(good_text: str) -> None:
    sections = detect_sections(good_text)
    for name in ("summary", "skills", "experience", "education", "projects", "certifications"):
        assert sections.get(name), name
    assert "alex.taylor@example.com" in sections["header"]


def test_body_text_mentioning_a_heading_word_is_not_a_heading() -> None:
    # Regression: v0 switched section on any line containing "experience".
    assert match_heading("5 years of experience in SQL") is None
    assert match_heading("Work Experience:") == "experience"
    assert match_heading("SKILLS") == "skills"
    assert match_heading("Education & Training") == "education"


def test_repeated_heading_keeps_both_bodies() -> None:
    sections = detect_sections("Skills\nPython\nEducation\nBSc\nSkills\nSQL")
    assert sections["skills"] == "Python\nSQL"


# Skills --------------------------------------------------------------------


def test_multi_word_skills_are_found() -> None:
    # Regression: v0 matched single tokens, so these were never found.
    skills = extract_skills("Strong in machine learning, problem solving and Power BI.")
    assert "Machine Learning" in skills["technical"]
    assert "Problem Solving" in skills["soft"]
    assert "Power BI" in skills["tools"]


def test_skills_are_unique_sorted_and_case_insensitive() -> None:
    skills = extract_skills("python PYTHON Python sql docker")
    assert skills["technical"] == ["Python", "SQL"]
    assert skills["tools"] == ["Docker"]


def test_spelling_variants_are_merged() -> None:
    skills = extract_skills("Data visualization and problem-solving")
    assert skills["technical"] == ["Data Visualisation"]
    assert skills["soft"] == ["Problem Solving"]


# Quality checks ------------------------------------------------------------


def test_good_cv_has_no_issues(good_text: str) -> None:
    assert analyse_quality(detect_sections(good_text)) == []


def test_missing_sections_and_email_are_flagged() -> None:
    found = codes(analyse_quality(detect_sections("Just a name")))
    assert {"missing_summary", "missing_skills", "missing_experience", "missing_education", "no_email"} <= found
    assert "too_short" in found


def test_all_bullet_styles_are_recognised() -> None:
    text = "- dash\n• dot\n* star\n▪ square\n1. number\nplain line"
    assert len(bullet_lines(text)) == 5


def test_action_verbs_match_whole_first_words_only() -> None:
    # Regression: v0 counted "led" inside "called" and "tackled".
    assert count_action_verb_bullets(["Called customers daily", "Tackled backlog"]) == 0
    assert count_action_verb_bullets(["Led a team", "Built an API", "Leading the migration"]) == 3


def test_experience_without_bullets_or_numbers_is_flagged() -> None:
    plain = detect_sections("Experience\nWorked at a shop for a while doing many different tasks.")
    assert "no_bullets" in codes(analyse_quality(plain))

    no_numbers = detect_sections("Experience\n- Built things\n- Led people\n- Improved stuff")
    assert "no_metrics" in codes(analyse_quality(no_numbers))


def test_issues_are_sorted_by_severity() -> None:
    order = {"high": 0, "medium": 1, "low": 2}
    issues = analyse_quality(detect_sections("Experience\nDid some work"))
    ranks = [order[i.severity] for i in issues]
    assert ranks == sorted(ranks)


# Feedback ------------------------------------------------------------------


def test_every_issue_code_has_advice() -> None:
    issues = analyse_quality(detect_sections("Experience\n- Called people"))
    for item in generate_feedback(issues, {"technical": []}):
        assert item["code"] in ADVICE


def test_missing_technical_skills_adds_feedback() -> None:
    feedback = generate_feedback([], {"technical": [], "tools": [], "soft": []})
    assert [item["code"] for item in feedback] == ["no_technical_skills"]


# Without the spaCy model ---------------------------------------------------


def test_works_without_the_spacy_model(monkeypatch: pytest.MonkeyPatch) -> None:
    import spacy

    from cvlens import nlp, skills_extractor

    def missing_model(*args, **kwargs):
        raise OSError("model not installed")

    monkeypatch.setattr(spacy, "load", missing_model)
    nlp.get_nlp.cache_clear()
    skills_extractor._build_matcher.cache_clear()
    try:
        with pytest.warns(RuntimeWarning, match="not found"):
            assert count_action_verb_bullets(["Led a team", "Called people", "Built an app"]) == 2
        assert extract_skills("machine learning")["technical"] == ["Machine Learning"]
    finally:
        nlp.get_nlp.cache_clear()
        skills_extractor._build_matcher.cache_clear()
