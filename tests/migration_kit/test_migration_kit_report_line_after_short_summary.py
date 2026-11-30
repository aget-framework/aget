"""The kit's report line follows pytest's short test summary (v3.38.0 pre-tag proof, F-G22-7).

A batch session's Bash tool result keeps only the head and the tail of a long output (about 5000 characters each;
F-G22-2 raised the capture so the tail is the run's true end, not where the display cuts it). The plugin printed its
`aget-kit-report:` line inside the terminal summary, above the short test summary pytest's terminal reporter prints
afterwards. A receiver with 93 FAILED/ERROR lines (about 10000 characters of short summary) left the line in the cut
middle, and its baseline read INCONCLUSIVE with "0 kit report line(s)" although the run was complete. The line now
comes after the short summary; pytest's count line follows. The report checks are unchanged. Codex SO1 (FWK-R013): a
summary that raised prints no marker, as before the change."""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

from _kit_report import requires_monitoring

ROOT = Path(__file__).resolve().parents[2]


def load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


RB = load("result_binding", "scripts/migration_kit/result_binding.py")
N = 120          # enough FAILED lines that the short summary alone is longer than the kept tail


def run_suite(tmp_path, conftest=None):
    suite = tmp_path / "suite"
    (suite / "tests").mkdir(parents=True)
    (suite / "tests" / "test_many.py").write_text(
        "import pytest\n@pytest.mark.parametrize('i', range(%d))\n"
        "def test_a_failure_with_a_name_long_enough_to_fill_its_short_summary_line(i):\n    assert i < 0\n" % N)
    if conftest:
        (suite / "conftest.py").write_text(conftest)
    report = tmp_path / "report.jsonl"
    token = RB.new_report(report)
    # isolated from the operator's options and installed plugins (Codex SO1): only the kit's plugin is added
    base = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")} | {
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "NO_COLOR": "1"}
    env = RB.report_env(base, report, token)
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rfE", "-p", "no:cacheprovider", "--color=no"],
                       cwd=suite, env=env, capture_output=True, text=True, timeout=300)
    return p, report, token


def harness_view(out, keep=5000):
    """A long tool result as a session sees it: head, the truncation marker, tail."""
    if len(out) <= 2 * keep:
        return out
    return f"{out[:keep]}\n\n... [{len(out) - 2 * keep} characters truncated] ...\n\n{out[-keep:]}"


def test_the_report_line_follows_the_short_summary(tmp_path):
    p, _, _ = run_suite(tmp_path)
    lines = p.stdout.splitlines()
    marks = [i for i, ln in enumerate(lines) if ln.startswith(RB.REPORT_MARK)]
    failed = [i for i, ln in enumerate(lines) if ln.startswith("FAILED ")]
    count = [i for i, ln in enumerate(lines) if f"{N} failed" in ln]
    assert p.returncode == 1 and len(marks) == 1 and len(failed) == N and count
    assert failed[-1] < marks[0] < count[-1]           # after every short-summary line, before the count line


@requires_monitoring
def test_a_long_short_summary_keeps_the_line_in_the_kept_tail(tmp_path):
    p, report, token = run_suite(tmp_path)
    view = harness_view(p.stdout)
    assert "characters truncated" in view               # the output is long enough to be cut
    ids, why, _ = RB.report_failures(str(report), token, view)
    assert why is None and len(ids) == N


def test_a_view_without_the_line_still_refuses(tmp_path):
    """Unchanged report check: a result whose kept parts hold no report line reads incomplete, as before."""
    p, report, token = run_suite(tmp_path)
    cut = "\n".join(ln for ln in harness_view(p.stdout).splitlines() if not ln.startswith(RB.REPORT_MARK))
    ids, why, _ = RB.report_failures(str(report), token, cut)
    assert ids == [] and why == "0 kit report line(s) in the output, not exactly one well-formed line"


def test_a_summary_that_raised_prints_no_marker(tmp_path):
    """Codex SO1: an inner terminal-summary hook that raises leaves no marker (the plain hook never ran then)."""
    p, report, token = run_suite(tmp_path, conftest=(
        "def pytest_terminal_summary(terminalreporter):\n    raise RuntimeError('summary failed')\n"))
    assert "summary failed" in (p.stdout + p.stderr)
    assert RB.REPORT_MARK not in p.stdout
    ids, why, _ = RB.report_failures(str(report), token, p.stdout)
    assert why == "0 kit report line(s) in the output, not exactly one well-formed line"
