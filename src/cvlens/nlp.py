"""
nlp.py
------
Loads the spaCy pipeline once and shares it across modules.
"""

from __future__ import annotations

import warnings
from functools import lru_cache

import spacy
from spacy.language import Language

MODEL_NAME = "en_core_web_sm"


@lru_cache(maxsize=1)
def get_nlp() -> Language:
    """
    Returns the shared spaCy pipeline, loading it on first use.

    Uses ``en_core_web_sm`` when installed, which adds lemmas so "leading" and
    "led" both count as the verb "lead". Without it, CVLens falls back to a
    blank English tokenizer and still works, with slightly simpler verb checks.
    """
    try:
        # Only the tagger and lemmatizer are needed; skipping the parser and
        # named-entity recogniser makes loading and analysis faster.
        return spacy.load(MODEL_NAME, disable=["parser", "ner"])
    except OSError:
        warnings.warn(
            f"spaCy model '{MODEL_NAME}' not found, using a basic tokenizer. "
            f"Install it with: python -m spacy download {MODEL_NAME}",
            RuntimeWarning,
            stacklevel=2,
        )
        return spacy.blank("en")


def has_lemmas(nlp: Language) -> bool:
    """True when the pipeline can produce lemmas."""
    return "lemmatizer" in nlp.pipe_names
