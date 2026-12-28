"""The release procedure keeps its past incident as an example, without naming the organisation."""

import re
from pathlib import Path

SOP = Path(__file__).resolve().parents[1] / "sops" / "SOP_release_process.md"
# the incident's line, verbatim: a name put back into it, in any form, changes it
INCIDENT = "v3.1.0 template-spec-engineer-aget contained a client company's proprietary name in:"


def test_the_incident_example_quotes_no_name():
    """CAP-SEC-003-03: the incident is told in its generic form and no organisation is quoted anywhere after a label."""
    lines = SOP.read_text(encoding="utf-8").split("\n")
    # counts only: a failing assertion must not print what it found
    told = sum(line == INCIDENT for line in lines)
    quoted = sum(bool(re.search(r'client name\s+"[^"]+"', line, re.IGNORECASE)) for line in lines)
    assert (told, quoted) == (1, 0), "the release procedure tells its incident differently, or quotes a name"


def test_the_incident_and_its_lesson_stay():
    """CAP-SEC-003-03: the rule keeps its example, so a reader still sees what went wrong and why the check exists."""
    assert "extracted from private agents may contain proprietary information" in SOP.read_text(encoding="utf-8")
