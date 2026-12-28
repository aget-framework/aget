"""The shipped close skill gives the closing line's options one meaning."""

import re
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/aget-close-session/SKILL.md"
HEADINGS = [
    "#### `--time-box M`",
    "#### `--retro`",
    "#### `--observations`",
    "#### Where these go in the closing message",
    "#### An option this text does not define",
]


def _section():
    text = SKILL.read_text(encoding="utf-8")
    match = re.search(r"^### Options on the line$(.*?)^### Phase 1:", text, re.MULTILINE | re.DOTALL)
    assert match, "the close skill has no section on the options of the closing line"
    return match.group(1)


def test_each_option_is_defined_once():
    """CAP-SESSION-013: --time-box, --retro, --observations and an undefined option each have one definition."""
    section = _section()
    assert [section.count(heading) for heading in HEADINGS] == [1] * len(HEADINGS)


def test_no_option_files_or_publishes_anything():
    """CAP-SESSION-013: the retrospective files no lesson or issue, and the observations publish nothing."""
    section = _section()
    assert "This option files no lesson and no issue." in section
    assert "This option files no issue and publishes nothing." in section


def test_the_version_that_carries_the_options_is_named_everywhere():
    """CAP-SESSION-013: the footer and both closed_by values name the skill version that carries the options."""
    text = SKILL.read_text(encoding="utf-8")
    assert "*aget-close-session v1.1.0*" in text
    assert re.findall(r"aget-close-session/(\d+\.\d+\.\d+)", text) == ["1.1.0", "1.1.0"]


def test_the_time_box_has_its_call_and_the_note_always_exists():
    """CAP-SESSION-013: the clock call is among the allowed calls, and a note is written when wind-down made none."""
    text = SKILL.read_text(encoding="utf-8")
    assert "3. `date`, in a call of its own, only where `--time-box` asks for a clock reading" in text
    assert "if it created none (it does so only when work is pending), write the note in `sessions/`" in text


def test_each_option_keeps_its_meaning():
    """CAP-SESSION-013: the sentences that give the options their meaning stand in the section."""
    section = _section()
    for sentence in (
        "A line that starts with `after` means: finish the work this session was already asked to do, then close.",
        "M is a ceiling in wall-clock minutes on the close itself.",
        "Never invent a reading.",
        "M never removes a required part.",
        "Read the clock then, and again just before you write the closing message",
        "Add this line to the closing message, once, under `- Session:`, with the clock readings:",
        "`- Time box: M min · used U min (HH:MM–HH:MM) · kept`",
        "over by K min: <cause>`",
        "do not close yet and commit nothing: say in one line what is awaited, what is saved but not committed",
        "A run this session started itself (a test, a build) is its own work: wait for it.",
        "If no number follows `--time-box`, apply no time box",
        "Use these three headings, each with at least one concrete line about this session:",
        "Write them as a numbered list, each with its evidence, under `## Observations` in the session note.",
        "Say in the closing message, in one line, that it was not recognised and was not acted on",
        "Do not guess at it, correct a misspelling, accept an abbreviation, or drop it silently",
    ):
        assert sentence in section, sentence
