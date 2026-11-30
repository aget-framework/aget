"""launch_batch.baseline_settings (v3.38.0 pre-tag proof, F-G22-6; principal ruling 2026-10-24 "kit: baseline skips
hooks"): a receiver's BASELINE session loads no SessionEnd hook, so a member's own wind-down cannot write a session note
into the tree while its baseline is recorded. Every other hook event is kept; the migration session's command keeps the
packet's settings file; a settings file whose digest differs from the packet refuses; the tree check is unchanged."""
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_s = importlib.util.spec_from_file_location("launch_batch", ROOT / "scripts/migration_kit/launch_batch.py")
lb = importlib.util.module_from_spec(_s)
_s.loader.exec_module(lb)

HOOKS = {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "guard.sh"}]}],
         "SessionEnd": [{"hooks": [{"type": "command", "command": "python3 scripts/wind_down.py --json"}]}],
         "UserPromptSubmit": [{"hooks": [{"type": "command", "command": "capture.py"}]}]}


def receiver(tmp_path, hooks=HOOKS):
    body = (json.dumps({"hooks": hooks}, indent=2) + "\n").encode()
    p = tmp_path / "stage_settings.json"
    p.write_bytes(body)
    return {"aget": "R", "settings": {"path": str(p), "sha256": hashlib.sha256(body).hexdigest()},
            "baseline_prompt": "Make exactly one Bash call: python3 -m pytest -q"}


def test_the_baseline_settings_drop_session_end_only(tmp_path):
    r = receiver(tmp_path)
    ev = tmp_path / "ev"
    ev.mkdir()
    rec = lb.baseline_settings(r, ev)
    got = json.loads(Path(rec["path"]).read_text())
    assert sorted(got["hooks"]) == ["PreToolUse", "UserPromptSubmit"]
    assert got["hooks"]["PreToolUse"] == HOOKS["PreToolUse"]
    assert rec["hook_events_omitted"] == ["SessionEnd"]
    assert rec["sha256"] == hashlib.sha256(Path(rec["path"]).read_bytes()).hexdigest()
    assert Path(rec["path"]).parent == ev                           # written in the kit's evidence, not the receiver


def test_the_baseline_command_uses_it_and_the_migration_command_does_not(tmp_path):
    r = receiver(tmp_path)
    ev = tmp_path / "ev"
    ev.mkdir()
    rec = lb.baseline_settings(r, ev)
    b = lb.baseline_command(r, "sid", "Bash", ["Bash(gh:*)"], "python3 -m pytest -q", rec["path"])
    assert b[b.index("--settings") + 1] == rec["path"]
    m = lb.command(dict(r, allowlist=["Bash(x)"], prompt="p"), "/stage", "sid", "Bash", ["Bash(gh:*)"])
    assert m[m.index("--settings") + 1] == r["settings"]["path"]  # the migration session keeps every hook


@pytest.mark.parametrize("path", [None, "", "PACKET"])
def test_the_baseline_command_requires_its_own_settings_file(tmp_path, path):
    """Codex SO2: no route back to the packet's file (which keeps SessionEnd) — missing, empty or the packet's own."""
    r = receiver(tmp_path)
    with pytest.raises(ValueError, match="its own settings file"):
        lb.baseline_command(r, "sid", "Bash", [], "python3 -m pytest -q",
                            r["settings"]["path"] if path == "PACKET" else path)


def test_a_settings_file_changed_since_the_packet_refuses(tmp_path):
    r = receiver(tmp_path)
    Path(r["settings"]["path"]).write_text('{"hooks": {}}\n')
    ev = tmp_path / "ev"
    ev.mkdir()
    with pytest.raises(ValueError, match="differs from the packet digest"):
        lb.baseline_settings(r, ev)


def test_no_session_end_hook_is_a_no_op(tmp_path):
    r = receiver(tmp_path, {"PreToolUse": HOOKS["PreToolUse"]})
    ev = tmp_path / "ev"
    ev.mkdir()
    rec = lb.baseline_settings(r, ev)
    assert rec["hook_events_omitted"] == [] and rec["hook_events"] == ["PreToolUse"]


def test_run_baseline_still_compares_the_tree():
    src = inspect.getsource(lb.run_baseline)
    assert "baseline_settings(r, ev)" in src
    assert '"tree_unchanged": status_before == status_after and head == r["head"]' in src
