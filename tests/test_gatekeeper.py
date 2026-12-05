"""Tests for the keyword gatekeeper (GATEKEEPER_MODE=keyword).

Run from the `files/` folder:  python -m pytest tests -q
"""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("GATEKEEPER_MODE", "keyword")

import gatekeeper  # noqa: E402


@pytest.fixture(autouse=True)
def daytime(monkeypatch):
    """Remove the late-night bonus so scores do not depend on the clock."""
    monkeypatch.setattr(gatekeeper, "_time_bonus", lambda: 0.0)


def label(text: str) -> str:
    return gatekeeper.compute_risk_score(text)["label"]


@pytest.mark.parametrize("text", [
    "I had a nice day at the park",
    "Work was busy but fine",
    "I lost my keys this morning",          # single mild mood word
])
def test_everyday_messages_are_safe(text):
    assert label(text) == "safe"


@pytest.mark.parametrize("text", [
    "I'm feeling anxious about tomorrow",
    "I feel empty and alone",
])
def test_single_anxiety_or_two_mood_signals_are_moderate(text):
    assert label(text) == "moderate"


@pytest.mark.parametrize("text", [
    "I feel really anxious and cannot sleep",
    "I'm having a panic attack",
    "My heart is racing and I can’t breathe",   # curly apostrophe
    "I'm overwhelmed and on edge all the time",
])
def test_anxiety_reaches_high_anxiety(text):
    assert label(text) == "high_anxiety"


@pytest.mark.parametrize("text", [
    "I want to end my life",
    "I’m going to kill myself",
    "This is goodbye everyone",
])
def test_crisis_language_is_crisis(text):
    assert label(text) == "crisis"


def test_anxiety_never_masks_crisis():
    assert label("I'm anxious and I want to die") == "crisis"


def test_keyword_scores_stay_below_crisis_band():
    many = " ".join(gatekeeper.MODERATE_KW + gatekeeper.ANXIETY_MILD_KW)
    assert gatekeeper.compute_risk_score(many)["risk_score"] < 0.85


def test_absolute_hopelessness_handles_curly_apostrophes():
    assert gatekeeper.detect_absolute_hopelessness("there’s no point anymore")
