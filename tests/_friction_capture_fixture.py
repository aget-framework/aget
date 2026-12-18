"""Isolated-member fixture for the S1 friction capture writer (gh#3386, V340-08).

Each member is a throwaway git repository holding only the two shipped files, so the
hook runs exactly as the harness runs it (`python3 -I -B scripts/capture_friction.py`,
the prompt payload on stdin) and no test touches this repository's own capture file.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MODULE = "scripts/friction_review_ext.py"
HOOK = "scripts/capture_friction.py"
CAPTURE = "sessions/friction_captures.md"
MARK = ".git/aget_s1_capture_hwm.json"
OBSTRUCTION = ".git/aget_s1_capture_hwm.json.tmp"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def stage(root, module_source=None):
    """Create an isolated member under `root`; `module_source` overrides the shipped writer."""
    (root / "scripts").mkdir()
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    (root / HOOK).write_bytes((REPO / HOOK).read_bytes())
    (root / MODULE).write_bytes(module_source if module_source is not None else (REPO / MODULE).read_bytes())
    return root


def submit(root, event="same", text="fixture", session="test", field="event_id"):
    """One hook delivery; returns 'logged' or 'unavailable' from what the session would see."""
    payload = {"prompt": "record friction: " + text, "session_id": session}
    if event is not None:
        payload[field] = event
    proc = subprocess.run([sys.executable, "-I", "-B", HOOK], input=json.dumps(payload),
                          cwd=root, text=True, capture_output=True, timeout=30, check=True)
    if "UNAVAILABLE, NOT logged" in proc.stdout:
        return "unavailable"
    if "[friction-capture] logged to " in proc.stdout:
        return "logged"
    raise AssertionError(proc.stderr or proc.stdout)


def state(root):
    """Disk effects, judged independently of what the hook printed."""
    data = (root / CAPTURE).read_bytes()
    mark = root / MARK
    obj = json.loads(mark.read_bytes()) if mark.exists() else {}
    return {"frames": data.count(b"## FRICTION "), "marked": len(obj.get("ids", {})),
            "exact": obj.get("length") == len(data) and obj.get("sha256") == sha(data)}


def capture_ids(root):
    data = (root / CAPTURE).read_bytes()
    return {line.split(b"capture-id: ")[1].split(b" ")[0].decode()
            for line in data.splitlines() if line.startswith(b"## FRICTION ")}
