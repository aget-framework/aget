"""Absorbed v3.34 delivered repairs: a verified denominator and a Markdown pending-work list.

The v3.34 composed payload delivered these to receivers outside a release; canon absorbs them here
(principal rulings v338dir:R2 absorbnext, R4 combinedfile, R5 samebytes). Every case except the two
shape-regression cases (a report silent on skips, and one reporting zero skips) fails against plain
v3.37.0 `scripts/wind_down.py`.
"""
import importlib.util
import json
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/wind_down.py"
spec = importlib.util.spec_from_file_location("wind_down_delivered_repairs", SCRIPT)
WD = importlib.util.module_from_spec(spec)
spec.loader.exec_module(WD)


@pytest.fixture
def agent(tmp_path, monkeypatch):
    (tmp_path / ".aget").mkdir()
    (tmp_path / "scripts").mkdir()
    monkeypatch.delenv("AGET_WIND_DOWN_HEALTH_TIMEOUT", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    return tmp_path


def _health_script(agent, report, exit_code=0):
    (agent / "scripts/health_check.py").write_text(
        f"import sys\nprint({json.dumps(json.dumps(report))})\nsys.exit({exit_code})\n")


def test_skipped_checks_leave_the_denominator_and_are_reported(agent):
    _health_script(agent, {"status": "warning",
                           "summary": {"passed": 2, "total": 4, "skipped": 1, "warnings": 1}}, 1)
    health = WD.run_health_check(agent)
    assert (health["status"], health["checks_passed"], health["checks_total"], health["checks_skipped"]) == \
        ("warning", 2, 3, 1)
    output = WD.format_human_output({**WD.get_wind_down_data(agent), "health_check": health})
    assert "Health Gate: WARNING (2/3 passed)" in output
    assert "Health checks skipped: 1 (not verified)" in output


def test_all_skipped_is_not_a_healthy_close(agent):
    _health_script(agent, {"status": "healthy", "summary": {"passed": 0, "total": 2, "skipped": 2}})
    health = WD.run_health_check(agent)
    assert health["status"] == "unknown"
    assert health["checks_total"] == 0 and health["checks_skipped"] == 2
    assert "no verified observations" in health["message"]
    output = WD.format_human_output({**WD.get_wind_down_data(agent), "health_check": health})
    assert "Health check passed" not in output
    assert "Health checks skipped: 2 (not verified)" in output


def test_a_report_without_skips_is_unchanged(agent):
    _health_script(agent, {"status": "healthy", "summary": {"passed": 3, "total": 3}})
    health = WD.run_health_check(agent)
    assert (health["status"], health["checks_total"]) == ("healthy", 3)
    assert "checks_skipped" not in health   # v3.37.0's exact result shape when nothing was skipped
    output = WD.format_human_output({**WD.get_wind_down_data(agent), "health_check": health})
    assert "Health Gate: Health check passed (3/3)" in output
    assert "Health checks skipped" not in output


def test_a_report_of_zero_skips_carries_the_zero(agent):
    """Receivers that carry the delivered file assert `checks_skipped == 0` on such a report."""
    _health_script(agent, {"status": "healthy", "summary": {"passed": 5, "total": 5, "skipped": 0,
                                                            "warnings": 0, "errors": 0}})
    assert WD.run_health_check(agent) == {"status": "healthy", "checks_passed": 5, "checks_total": 5,
                                          "checks_skipped": 0, "warnings": 0, "errors": 0, "message": ""}


def test_a_crash_after_json_still_excludes_skips(agent):
    _health_script(agent, {"status": "healthy", "summary": {"passed": 1, "total": 3, "skipped": 2}}, 3)
    health = WD.run_health_check(agent)
    assert health["status"] == "error" and health["errors"] >= 1
    assert (health["checks_total"], health["checks_skipped"]) == (1, 2)


@pytest.mark.parametrize("pending, expected, absent", [
    (["PROJECT_PLAN_a.md (Gate 2)", "PROJECT_PLAN_b.md"], "- PROJECT_PLAN_a.md (Gate 2)\n- PROJECT_PLAN_b.md", "['"),
    ([], "## Pending Work\n\nNone.\n", "[]"),
])
def test_session_file_lists_pending_work_as_markdown(agent, pending, expected, absent):
    rel = WD.create_session_file(agent, {"pending_work": pending, "handoff_notes": "n"}, mandatory=bool(pending))
    text = (agent / rel).read_text()
    section = text.split("## Pending Work", 1)[1].split("---", 1)[0]
    assert expected in text
    assert absent not in section
