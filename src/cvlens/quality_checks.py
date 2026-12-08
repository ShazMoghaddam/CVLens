"""
quality_checks.py
-----------------
Rule-based checks on CV structure and content.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from .nlp import get_nlp, has_lemmas

REQUIRED_SECTIONS = ("summary", "skills", "experience", "education")

#: A required section with fewer words than this counts as weak.
MIN_SECTION_WORDS = 8

#: Typical one to two page CV range, in words.
MIN_WORDS = 300
MAX_WORDS = 1100

#: How many experience bullets should start with a strong action verb.
MIN_ACTION_VERBS = 3

#: Base forms of strong action verbs. With the spaCy model installed, CVLens
#: compares lemmas, so "led", "leading" and "leads" all count as "lead".
ACTION_VERBS = frozenset(
    {
        "achieve", "analyse", "analyze", "automate", "build", "collaborate",
        "create", "cut", "deliver", "deploy", "design", "develop", "drive",
        "engineer", "establish", "grow", "implement", "improve", "increase",
        "launch", "lead", "manage", "mentor", "migrate", "optimise", "optimize",
        "own", "reduce", "redesign", "research", "save", "scale", "ship",
        "streamline", "train", "transform", "win",
    }
)  # fmt: skip

#: Past-tense forms, used when only the basic tokenizer is available.
_PAST_FORMS = frozenset(
    {
        "achieved", "analysed", "analyzed", "automated", "built", "collaborated",
        "created", "cut", "delivered", "deployed", "designed", "developed",
        "drove", "engineered", "established", "grew", "implemented", "improved",
        "increased", "launched", "led", "managed", "mentored", "migrated",
        "optimised", "optimized", "owned", "reduced", "redesigned", "researched",
        "saved", "scaled", "shipped", "streamlined", "trained", "transformed",
        "won",
    }
)  # fmt: skip

#: Characters that start a bullet point, including those PDFs often produce.
_BULLET = re.compile(r"^\s*(?:[-*•●▪◦‣∙·–]|\d+[.)])\s+")
_NUMBER = re.compile(r"\d")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


@dataclass(frozen=True)
class Issue:
    """One problem found in a CV."""

    code: str
    severity: str  # "high", "medium" or "low"
    message: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def word_count(text: str) -> int:
    return len(text.split())


def bullet_lines(text: str) -> list[str]:
    """Returns the bullet-point lines in ``text`` with the bullet removed."""
    return [_BULLET.sub("", line).strip() for line in text.splitlines() if _BULLET.match(line)]


def count_action_verb_bullets(bullets: list[str]) -> int:
    """Counts bullets whose first word is a strong action verb."""
    if not bullets:
        return 0
    nlp = get_nlp()
    use_lemmas = has_lemmas(nlp)
    count = 0
    for doc in nlp.pipe(bullets):
        first = next((tok for tok in doc if tok.is_alpha), None)
        if first is None:
            continue
        word = first.lower_
        lemma = first.lemma_.lower() if use_lemmas else word
        if lemma in ACTION_VERBS or word in ACTION_VERBS or word in _PAST_FORMS:
            count += 1
    return count


def analyse_quality(sections: dict[str, str], total_words: int | None = None) -> list[Issue]:
    """
    Runs quality checks across CV sections.

    Parameters:
        sections: Section name -> text, as returned by ``detect_sections``.
        total_words: Word count of the whole CV. Defaults to the words in
            ``sections``, which leaves out the heading lines.

    Returns:
        Issues found, most severe first.
    """
    issues: list[Issue] = []
    full_text = "\n".join(sections.values())

    # Missing or weak sections
    for name in REQUIRED_SECTIONS:
        body = sections.get(name)
        if body is None:
            issues.append(Issue(f"missing_{name}", "high", f"No {name.title()} section found"))
        elif word_count(body) < MIN_SECTION_WORDS:
            issues.append(Issue(f"weak_{name}", "medium", f"{name.title()} section is very short"))

    # Contact details
    if not _EMAIL.search(full_text):
        issues.append(Issue("no_email", "high", "No email address found"))

    # Overall length
    words = total_words if total_words is not None else word_count(full_text)
    if words < MIN_WORDS:
        issues.append(Issue("too_short", "medium", f"CV is short ({words} words)"))
    elif words > MAX_WORDS:
        issues.append(Issue("too_long", "medium", f"CV is long ({words} words)"))

    # Experience bullets, verbs and numbers
    experience = sections.get("experience", "")
    if experience:
        bullets = bullet_lines(experience)
        if not bullets:
            issues.append(Issue("no_bullets", "medium", "Experience section has no bullet points"))
        else:
            verbs = count_action_verb_bullets(bullets)
            if verbs < MIN_ACTION_VERBS:
                issues.append(
                    Issue(
                        "few_action_verbs",
                        "medium",
                        f"Only {verbs} experience bullet(s) start with a strong action verb",
                    )
                )
            if not any(_NUMBER.search(bullet) for bullet in bullets):
                issues.append(Issue("no_metrics", "low", "Experience bullets have no numbers or measurable results"))

    order = {"high": 0, "medium": 1, "low": 2}
    return sorted(issues, key=lambda issue: order[issue.severity])
