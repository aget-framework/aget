"""Migration moves framework folders to the archive and never replaces an earlier archive."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = ROOT / "scripts" / "migrate_template_to_v3.py"


def _run(path):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), str(path), "--execute"], capture_output=True, text=True)


def _template(root):
    for rel, text in {".aget/version.json": "{}", ".aget/specs/OLD.md": "old spec", "docs/mine.md": "my own note"}.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)
    return root


def _texts(root):
    return [p.read_text() for p in root.rglob("*") if p.is_file()]


def test_a_note_in_docs_is_archived_not_deleted(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    t = _template(tmp_path / "template-x-aget")
    r = _run(t)
    assert "my own note" in _texts(t), r.stdout
    assert not (t / "docs").exists()


def test_a_second_run_keeps_the_first_archive(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    t = _template(tmp_path / "template-x-aget")
    _run(t)
    (t / ".aget/specs").mkdir(exist_ok=True)
    (t / ".aget/specs/NEW.md").write_text("new spec")
    r = _run(t)
    assert {"old spec", "new spec"} <= set(_texts(t)), r.stdout
    assert r.returncode == 0


def test_two_folders_of_one_name_are_both_archived(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    t = _template(tmp_path / "template-x-aget")
    (t / ".aget/docs").mkdir()
    (t / ".aget/docs/inner.md").write_text("inner docs")
    r = _run(t)
    assert {"my own note", "inner docs"} <= set(_texts(t)), r.stdout
    assert r.returncode == 0


def test_a_second_archive_stays_out_of_git(tmp_path):
    """requirement-pending: a maintenance script never lets a private file into Git"""
    t = _template(tmp_path / "template-x-aget")
    (t / ".gitignore").write_text("sessions/\n")
    for n in (1, 2, 3):
        (t / ".aget/sessions").mkdir(exist_ok=True)
        (t / f".aget/sessions/SESSION_{n}.md").write_text(f"private record {n}")
        _run(t)
    assert {"private record 1", "private record 2", "private record 3"} <= set(_texts(t))
    subprocess.run(["git", "init", "-q"], cwd=t, check=True)
    subprocess.run(["git", "add", "-A"], cwd=t, check=True)
    staged = subprocess.run(["git", "ls-files"], cwd=t, capture_output=True, text=True).stdout
    assert "SESSION" not in staged and "OLD.md" in staged


def test_a_linked_docs_folder_stays_a_working_link(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    t = _template(tmp_path / "template-x-aget")
    (t / "docs").rename(tmp_path / "shared docs")
    (t / "docs").symlink_to("../shared docs")
    _run(t)
    assert (t / "docs").is_symlink() and any((t / "docs").iterdir())
