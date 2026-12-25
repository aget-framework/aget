"""--bisect restores the tree between test files, and puts unsaved edits back as they were."""
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = ROOT / "scripts" / "run_suite_gated.py"


def _repo(root):
    def git(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                        "-c", "core.hooksPath=/dev/null", *a], cwd=root, check=True, capture_output=True)
    (root / "tests").mkdir()
    (root / "plan.md").write_text("saved\n")
    (root / "tracked.txt").write_text("clean\n")
    (root / "tests" / "test_writes.py").write_text(
        "from pathlib import Path\ndef test_w():\n"
        "    Path(__file__).parents[1].joinpath('tracked.txt').write_text('changed by a test')\n")
    git("init", "-q")
    git("add", ".")
    git("commit", "-q", "-m", "base")
    return root


def _bisect(root):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), str(root), "--bisect"], capture_output=True, text=True)


def test_unsaved_edits_survive(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    repo = _repo(tmp_path)
    (repo / "plan.md").write_text("an hour of unsaved work\n")
    r = _bisect(repo)
    assert (repo / "plan.md").read_text() == "an hour of unsaved work\n"
    assert r.returncode == 2 and "test_writes.py" in r.stdout
    assert (repo / "tracked.txt").read_text() == "clean\n"


def test_an_edit_that_a_test_writes_over_is_put_back(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    repo = _repo(tmp_path)
    (repo / "tracked.txt").write_text("my unsaved line\n")
    _bisect(repo)
    assert (repo / "tracked.txt").read_text() == "my unsaved line\n"


def test_a_clean_tree_is_still_bisected_and_restored(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    repo = _repo(tmp_path)
    r = _bisect(repo)
    assert r.returncode == 2 and "test_writes.py" in r.stdout
    assert (repo / "tracked.txt").read_text() == "clean\n"


def _env(tmp_path):
    (tmp_path / "temp").mkdir(exist_ok=True)
    return {**os.environ, "TMPDIR": str(tmp_path / "temp"), "PYTHONDONTWRITEBYTECODE": "1"}


def _while_it_runs(repo, act):
    """Start a bisect whose one test waits, act in the middle of it, and return what it printed."""
    p = subprocess.Popen([sys.executable, "-B", "-u", str(SCRIPT), str(repo), "--bisect"], stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, start_new_session=True, env=_env(repo.parent),
                         # a suite started in the background ignores Ctrl-C, and so would its children
                         preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
    end = time.monotonic() + 60
    while not (repo / ".git" / "started").exists():
        if p.poll() is not None or time.monotonic() > end:
            p.kill()
            raise AssertionError("the waiting test never started: " + p.communicate()[0])
        time.sleep(0.05)
    act(p)
    return p.communicate(timeout=120)[0]


def _slow(repo, line):
    """A test that does `line`, says so, and then waits for .git/go, a minute at most; an interrupt ends it earlier"""
    (repo / "tests" / "test_writes.py").write_text(
        "import time\nfrom pathlib import Path\ndef test_w():\n    root = Path(__file__).parents[1]\n"
        f"    {line}\n    (root / '.git/started').write_text('')\n"
        "    for _ in range(1200):\n        if (root / '.git/go').exists():\n            break\n        time.sleep(0.05)\n")
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qam", "slow"], cwd=repo, check=True)


def _saved(repo):
    return [p.read_text() for p in repo.parent.glob("temp/repo.bisect-saved-*/**/*") if p.is_file()]


def test_text_saved_during_the_run_is_kept_aside(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    (tmp_path / "repo").mkdir()
    repo = _repo(tmp_path / "repo")
    _slow(repo, "pass")
    (repo / "plan.md").write_text("edited before\n")

    def act(p):
        (repo / "plan.md").write_text("edited before\nand during\n")
        (repo / "tracked.txt").write_text("first edit during the run\n")
        (repo / ".git" / "go").write_text("")
    out = _while_it_runs(repo, act)
    assert sorted(_saved(repo)) == ["edited before\nand during\n", "first edit during the run\n"], out
    assert "Do not edit files here while this runs" in out and "bisect-saved" in out


def test_edits_come_back_after_ctrl_c(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    (tmp_path / "repo").mkdir()
    repo = _repo(tmp_path / "repo")
    _slow(repo, "(root / 'plan.md').write_text('written by a test')")
    (repo / "plan.md").write_text("an hour of unsaved work\n")
    _while_it_runs(repo, lambda p: p.send_signal(signal.SIGINT))
    assert (repo / "plan.md").read_text() == "an hour of unsaved work\n"


def test_a_change_left_by_ctrl_c_is_named(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    (tmp_path / "repo").mkdir()
    repo = _repo(tmp_path / "repo")
    _slow(repo, "(root / 'tracked.txt').write_text('written by a test')")
    out = _while_it_runs(repo, lambda p: p.send_signal(signal.SIGINT))
    assert "tracked.txt: changed while tests/test_writes.py ran" in out


def test_a_folder_above_that_nobody_may_write_to(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    (tmp_path / "above" / "repo").mkdir(parents=True)
    repo = _repo(tmp_path / "above" / "repo")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path / "above", check=True)
    (tmp_path / "above" / ".gitignore").write_text("repo/\n")
    (repo / "tracked.txt").write_text("a private line\n")
    (tmp_path / "above").chmod(0o555)
    try:
        r = subprocess.run([sys.executable, "-B", str(SCRIPT), str(repo), "--bisect"], capture_output=True, text=True, env=_env(tmp_path))
        beside = sorted(p.name for p in (tmp_path / "above").iterdir())
    finally:
        (tmp_path / "above").chmod(0o755)
    assert (repo / "tracked.txt").read_text() == "a private line\n", r.stdout + r.stderr
    assert beside == [".git", ".gitignore", "repo"] and "Traceback" not in r.stderr


def test_permissions_and_odd_names_survive(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    repo = _repo(tmp_path)
    for name in ("run.sh", "Fragen?.md", "FragenX.md"):
        (repo / name).write_text("saved\n")
    (repo / "tests" / "test_writes.py").write_text(
        "from pathlib import Path\ndef test_w():\n    root = Path(__file__).parents[1]\n"
        "    (root / 'run.sh').unlink()\n    (root / 'Fragen?.md').write_text('changed by a test')\n")
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "more"], cwd=repo, check=True)
    (repo / "run.sh").write_text("edited\n")
    (repo / "run.sh").chmod(0o755)
    (repo / "FragenX.md").write_text("an hour of unsaved work\n")
    _bisect(repo)
    assert (repo / "run.sh").read_text() == "edited\n" and os.access(repo / "run.sh", os.X_OK)
    assert (repo / "FragenX.md").read_text() == "an hour of unsaved work\n"
    assert (repo / "Fragen?.md").read_text() == "saved\n"


def test_the_warning_stands_in_a_clean_run_too(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    (tmp_path / "repo").mkdir()
    repo = _repo(tmp_path / "repo")
    (repo / "tests" / "test_writes.py").write_text("def test_ok():\n    pass\n")
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qam", "ok"], cwd=repo, check=True)
    r = subprocess.run([sys.executable, "-B", str(SCRIPT), str(repo), "--bisect"], capture_output=True, text=True, env=_env(tmp_path))
    assert r.returncode == 0 and "Do not edit files here while this runs" in r.stdout
    assert not list(tmp_path.glob("**/*bisect-saved*"))


def test_a_link_put_in_place_of_an_edited_file_is_not_written_through(tmp_path):
    """requirement-pending: a maintenance script never loses a person's own text"""
    repo = _repo(tmp_path)
    (repo / " a.txt").write_text("saved\n")
    (repo / "tests" / "test_writes.py").write_text(
        "from pathlib import Path\ndef test_w():\n    root = Path(__file__).parents[1]\n    (root / 'plan.md').unlink()\n"
        "    (root / 'plan.md').symlink_to('letter.txt')\n    (root / ' a.txt').write_text('changed by a test')\n")
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "more"], cwd=repo, check=True)
    (repo / "letter.txt").write_text("never committed\n")
    (repo / "plan.md").write_text("an hour of unsaved work\n")
    _bisect(repo)
    assert (repo / "letter.txt").read_text() == "never committed\n"
    assert (repo / "plan.md").read_text() == "an hour of unsaved work\n" and not (repo / "plan.md").is_symlink()
    assert (repo / " a.txt").read_text() == "saved\n"
