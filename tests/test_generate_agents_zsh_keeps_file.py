"""The alias generator never replaces a file that exists."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = ROOT / "scripts" / "generate_agents_zsh.py"


def _run(root, out):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), "--scan", str(root), "--output", str(out)],
                          capture_output=True, text=True)


def test_hand_made_aliases_survive(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    (tmp_path / "code" / "my-aget" / ".aget").mkdir(parents=True)
    (tmp_path / "code" / "my-aget" / "AGENTS.md").write_text("# x")
    out = tmp_path / "agents.zsh"
    out.write_text("alias mine='ls'\n")
    r = _run(tmp_path / "code", out)
    assert out.read_text() == "alias mine='ls'\n"
    assert r.returncode == 1 and "agents.zsh.new" in r.stderr
    assert _run(tmp_path / "code", tmp_path / "agents.zsh.new").returncode == 0
    assert (tmp_path / "agents.zsh.new").read_text()
