"""The next session names the work left open: wake-up lists the active goals of governance/GOALS.md, and the wind-down
instructions count the person's own open steps and this session's uncommitted work."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAKE_UP = ROOT / "scripts" / "wake_up.py"


def _goal(number, title, status):
    return "### G-%03d %s\n\n- **type**: Achieve\n- **status**: %s\n\n" % (number, title, status)


def _made_up_agent(folder, goals, wake_up_config=None):
    (folder / ".aget").mkdir()
    (folder / ".aget" / "version.json").write_text(json.dumps({"agent_name": "made-up", "aget_version": "3.0.0"}))
    config = dict(wake_up_config or {}, show_release_currency=False)  # no network in a test
    (folder / ".aget" / "config.json").write_text(json.dumps({"wake_up": config}))
    (folder / "governance").mkdir()
    (folder / "governance" / "GOALS.md").write_text(goals, encoding="utf-8")


def _wake(folder):
    run = subprocess.run([sys.executable, "-B", str(WAKE_UP), "--dir", str(folder)],
                         capture_output=True, text=True, timeout=120)
    assert run.returncode == 0, run.stderr
    return run.stdout


def _listed(output):
    if "Open goals (governance/GOALS.md):" not in output:
        return []
    block = output.split("Open goals (governance/GOALS.md):\n", 1)[1].split("\n\n", 1)[0]
    return [line.strip()[2:] for line in block.splitlines()]


def test_wake_up_lists_the_active_goals_the_newest_first(tmp_path):
    """requirement-pending: no requirement ID exists yet for the wake-up goals list (v3.41.1)"""
    goals = "# Goals\n\n```one line```\n\n```\n"  # a one-line fence, and one never closed, before every goal
    goals += "".join(_goal(n, "open goal %d" % n, "active") for n in range(1, 8))
    goals += _goal(8, "reached", "achieved (was active since June)") + _goal(9, "dropped", "inactive")
    _made_up_agent(tmp_path, goals)
    listed = _listed(_wake(tmp_path))
    assert listed == ["G-%03d open goal %d" % (n, n) for n in (7, 6, 5, 4, 3)] + ["... +2 more"]


def test_wake_up_can_be_told_not_to_list_goals(tmp_path):
    """requirement-pending: no requirement ID exists yet for the wake-up goals list (v3.41.1)"""
    _made_up_agent(tmp_path, _goal(1, "open goal", "active"), {"show_open_goals": False})
    assert "Open goals" not in _wake(tmp_path)


def test_wake_up_says_when_the_goals_file_cannot_be_read(tmp_path, monkeypatch):
    """requirement-pending: no requirement ID exists yet for the wake-up goals list (v3.41.1)"""
    spec = importlib.util.spec_from_file_location("wake_up_open_goals_test", str(WAKE_UP))
    wake_up = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wake_up)
    _made_up_agent(tmp_path, _goal(1, "open goal", "active"))

    def refuse(*args, **kwargs):
        raise PermissionError("made-up refusal")

    monkeypatch.setattr(Path, "read_text", refuse)
    assert wake_up.get_open_goals(tmp_path) == ["(governance/GOALS.md could not be read)"]


def test_the_wind_down_line_counts_the_persons_steps_and_uncommitted_work():
    """requirement-pending: no requirement ID exists yet for the wind-down open-steps wording (v3.41.1)"""
    text = (ROOT / ".claude" / "skills" / "aget-wind-down" / "SKILL.md").read_text(encoding="utf-8")
    assert "the person's own open steps count too: name them as theirs" in text
    assert "this session's own work that is not committed is an open step" in text
    assert "write `None.` only when nothing is open, yours or theirs" in text
