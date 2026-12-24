"""A second clean-up on the same day keeps the first backup."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import json

SCRIPT = ROOT / "scripts" / "permission_cleanup.py"


def test_the_first_backup_of_the_day_stays_the_original(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    settings = tmp_path / ".claude" / "settings.local.json"
    settings.parent.mkdir()
    original = json.dumps({"permissions": {"allow": ["Bash(one off)", "Bash(git status:*)"], "deny": ["Bash(rm:*)"]}})
    settings.write_text(original)
    for _ in range(3):
        subprocess.run([sys.executable, "-B", str(SCRIPT)], cwd=tmp_path, check=True, capture_output=True)
    backups = sorted(settings.parent.glob("settings.local.json.bak.*"))
    assert backups[0].read_text() == original
    assert len(backups) == 3
    assert json.loads(settings.read_text())["permissions"]["allow"] == ["Bash(git status:*)"]
