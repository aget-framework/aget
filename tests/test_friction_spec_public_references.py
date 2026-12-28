"""Regression checks for the public friction specification."""

import re
from pathlib import Path


SPEC_PATH = Path(__file__).resolve().parents[1] / "specs" / "AGET_FRICTION_SPEC.md"

EXPECTED_REQUIREMENT_IDS = {
    "CAP-FRIC-001",
    "CAP-FRIC-001-01",
    "CAP-FRIC-001-02",
    "CAP-FRIC-001-03",
    "CAP-FRIC-001-04",
    "CAP-FRIC-002",
    "CAP-FRIC-002-01",
    "CAP-FRIC-002-02",
    "CAP-FRIC-003",
    "CAP-FRIC-003-01",
    "CAP-FRIC-003-02",
    "CAP-FRIC-004",
    "CAP-FRIC-004-01",
    "CAP-FRIC-004-02",
    "CAP-FRIC-005",
    "CAP-FRIC-005-01",
    "CAP-FRIC-005-02",
    "CAP-FRIC-005-03",
    "CAP-FRIC-005-04",
    "CAP-FRIC-005-05",
    "CAP-FRIC-006",
    "CAP-FRIC-006-01",
    "CAP-FRIC-006-02",
    "CAP-FRIC-006-03",
    "CAP-FRIC-006-04",
    "CAP-FRIC-007",
    "CAP-FRIC-007-01",
    "CAP-FRIC-007-02",
    "CAP-FRIC-007-03",
    "CAP-FRIC-007-04",
    "CAP-FRIC-007-05",
    "CAP-FRIC-007-06",
    "CAP-FRIC-007-07",
    "CAP-FRIC-007-08",
    "CAP-SESSION-013-D",
    "R-CLOSE-018",
    "V-FRIC-001",
    "V-FRIC-002",
    "V-FRIC-003",
    "V-FRIC-004",
    "V-FRIC-005",
    "V-FRIC-006",
    "V-FRIC-007",
}


def test_no_private_lesson_references():
    """R-CI-011: the public specification cites no lesson number of a private repository (L and 2 to 4 digits)."""
    spec_text = SPEC_PATH.read_text(encoding="utf-8")
    references = re.findall(r"\bL[0-9]{2,4}(?:[-–][0-9]+)?\b", spec_text)
    assert not references, f"Private lesson references remain: {references}"


def test_requirement_ids_are_preserved():
    """R-CI-011 cleanup keeps every requirement and validation ID the specification held at version 1.1.0."""
    spec_text = SPEC_PATH.read_text(encoding="utf-8")
    actual_ids = set(
        re.findall(
            r"\b(?:CAP-[A-Z]+|V-FRIC|R-CLOSE)-[0-9]{3}"
            r"(?:-(?:[0-9]{2}|[A-Z]))?\b",
            spec_text,
        )
    )
    missing = EXPECTED_REQUIREMENT_IDS - actual_ids
    assert not missing, f"IDs lost: {sorted(missing)}"


def test_every_requirement_is_still_defined():
    """R-CI-011 cleanup keeps the definition bullet of every numbered friction requirement, not only a mention."""
    spec_text = SPEC_PATH.read_text(encoding="utf-8")
    defined = set(re.findall(r"^- \*\*(CAP-FRIC-[0-9]{3}-[0-9]{2})\*\*", spec_text, re.MULTILINE))
    expected = {i for i in EXPECTED_REQUIREMENT_IDS if re.fullmatch(r"CAP-FRIC-[0-9]{3}-[0-9]{2}", i)}
    assert not expected - defined, f"definitions lost: {sorted(expected - defined)}"
