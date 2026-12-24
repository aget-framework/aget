"""Generated specs never replace files that exist, and --all honours --output-dir."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = ROOT / "scripts" / "generate_template_ontology.py"


def _run(root, *args):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), "--framework-dir", str(root), *args],
                          capture_output=True, text=True)


def _framework(root):
    specs = root / "template-researcher-aget" / "specs"
    specs.mkdir(parents=True)
    (specs / "Researcher_SPEC.md").write_text("my own terms")
    return specs


def test_an_existing_spec_is_not_replaced(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    specs = _framework(tmp_path)
    r = _run(tmp_path, "--template", "template-researcher-aget")
    assert [(p.name, p.read_text()) for p in specs.iterdir()] == [("Researcher_SPEC.md", "my own terms")]
    assert r.returncode == 1 and "already there" in r.stderr


def test_dry_run_says_what_would_be_left(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    _framework(tmp_path)
    assert "leave these unchanged" in _run(tmp_path, "--template", "template-researcher-aget", "--dry-run").stdout
    assert "Would generate 0 files" in _run(tmp_path, "--all", "--dry-run").stdout


def test_all_writes_to_the_chosen_folder(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    specs = _framework(tmp_path)
    r = _run(tmp_path, "--all", "--output-dir", str(tmp_path / "export"))
    assert (specs / "Researcher_SPEC.md").read_text() == "my own terms"
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / "export" / "template-researcher-aget" / "Researcher_SPEC.md").is_file()


def test_all_without_a_folder_keeps_existing_specs(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    specs = _framework(tmp_path)
    r = _run(tmp_path, "--all")
    assert (specs / "Researcher_SPEC.md").read_text() == "my own terms"
    assert r.returncode == 1
