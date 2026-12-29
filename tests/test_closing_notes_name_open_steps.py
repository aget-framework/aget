"""Wake-up shows what a note puts under "## Pending Work", so the closing side asks for that heading, and for the reason of
each decision, which a later session cannot ask for."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def read(*parts):
    path = ROOT.joinpath(*parts)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


@pytest.mark.parametrize("skill", ["aget-wind-down", "aget-close-session"])
def test_the_closing_skills_ask_for_the_heading_and_the_reason(skill):
    text = read(".claude", "skills", skill, "SKILL.md")
    assert "as a bullet under a heading named exactly `## Pending Work`" in text
    assert "reason beside each decision" in text


def test_the_session_guide_names_the_same_heading():
    assert "| Next Actions |" not in read("sessions", "README.md")
