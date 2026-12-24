"""A lesson record's own header is never replaced by a guessed one."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = ROOT / "scripts" / "migrate_ldoc_to_v2.py"
HEADER = """---
id: L1
title: "Mine"
format_version: "2.0"
created: 2026-01-02
summary: "What I learned"
enforcement: blocking
---

Body with a script in it.
"""


def _run(path, *args):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), str(path), *args], capture_output=True, text=True)


def test_a_quoted_version_counts_as_done(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    f = tmp_path / "L1_mine.md"
    f.write_text(HEADER)
    r = _run(tmp_path)
    assert f.read_text() == HEADER
    assert r.returncode == 0 and "Already v2" in r.stdout
    assert _run(tmp_path, "--validate").returncode == 0


def test_a_blank_line_before_the_header_changes_nothing(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    f = tmp_path / "L1_mine.md"
    f.write_text("\n" + HEADER)
    _run(tmp_path)
    assert f.read_text() == "\n" + HEADER


def test_another_header_is_left_alone(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    f = tmp_path / "L1_mine.md"
    text = HEADER.replace('format_version: "2.0"\n', "")
    f.write_text(text)
    r = _run(tmp_path)
    assert f.read_text() == text
    assert r.returncode == 1 and "Left unchanged" in r.stdout


def test_an_old_backup_survives_and_plain_records_still_migrate(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    f = tmp_path / "L2_plain.md"
    f.write_text("# L2\n\nPlain text.\n")
    (tmp_path / "L2_plain.md.bak").write_text("my own copy")
    assert _run(tmp_path).returncode == 0
    assert (tmp_path / "L2_plain.md.bak").read_text() == "my own copy"
    assert 'format_version: "2.0"' in f.read_text() and "Plain text." in f.read_text()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["L2_plain.md", "L2_plain.md.bak"]
