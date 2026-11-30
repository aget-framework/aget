"""Principal #9: declare receiver collection settings; keep undeclared narrowing refused."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from _kit_report import requires_monitoring

KIT = Path(__file__).resolve().parents[2] / "scripts/migration_kit"
sys.path.insert(0, str(KIT))
spec = importlib.util.spec_from_file_location("parallel_selection_runner", KIT / "run_suite_parallel.py")
RUNNER = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RUNNER)
RB = RUNNER.RBND


def receiver(tmp_path, ini, body):
    root = tmp_path / "receiver"
    (root / "tests").mkdir(parents=True)
    (root / "pytest.ini").write_text("[pytest]\n" + ini)
    (root / "tests/test_a.py").write_text(body)
    return root


def reported(tmp_path, root, name, argv, base=None):
    report = tmp_path / (name + ".jsonl")
    token = RB.new_report(report)
    env = RB.report_env(dict(os.environ if base is None else base), report, token)
    p = subprocess.run([sys.executable, *argv], cwd=root, env=env, capture_output=True, text=True)
    out = p.stdout + p.stderr
    rows = [json.loads(line) for line in report.read_text().splitlines()]
    _, why, _ = RB.report_failures(report, token, out)
    ids = {r["nodeid"] for r in rows if r.get("rec") == "event" and r["when"] == "call"}
    return p, why, rows, ids


@requires_monitoring
@pytest.mark.parametrize("ini,body,bare", [
    ("python_files = test_*.py\npython_classes = Test*\npython_functions = test_*\n",
     "def test_yes():\n    pass\ndef testHidden():\n    assert False\n", False),
    ("python_files = test_*.py\npython_classes = Check*\npython_functions = check_*\n",
     "class CheckGroup:\n    def check_yes(self):\n        pass\n", False),
    ("testpaths = tests\n", "def test_yes():\n    pass\n", True),
])
def test_declared_settings_admit_same_population_and_preserve_report_environment(tmp_path, ini, body, bare):
    root = receiver(tmp_path, ini, body)
    old = ["-m", "pytest", *([] if bare else ["tests/test_a.py"]), "-q", "-p", "no:cacheprovider"]
    p0, why0, _, ids0 = reported(tmp_path, root, "undeclared", old)
    assert p0.returncode == 0 and why0 and "does not declare" in why0, (p0.stdout, why0)
    p, why, rows, ids = reported(tmp_path, root, "declared", [str(KIT / "run_suite_parallel.py")])
    assert p.returncode == 0 and why is None and ids == ids0 and len(ids) == 1, (p.stdout, why, ids, ids0)
    starts = [r for r in rows if r.get("rec") == "start"]
    assert len(starts) == 1  # the probe must neither consume the child environment nor write a phantom invocation
    for name in RUNNER.COLLECTION_SETTINGS:
        assert any(a.startswith(name + "=") for a in starts[0]["args"])
    assert any(r.get("rec") == "runner" and r["complete"] for r in rows)


@requires_monitoring
def test_receiver_addopts_effective_override_is_preserved(tmp_path):
    root = receiver(tmp_path, "python_functions = test_*\n", "def check_yes():\n    pass\ndef test_no():\n    assert False\n")
    base = {**os.environ, "PYTEST_ADDOPTS": "-o python_functions=check_*"}
    p, why, _, ids = reported(tmp_path, root, "env_override", [str(KIT / "run_suite_parallel.py")], base)
    assert p.returncode == 0 and why is None and ids == {"tests/test_a.py::check_yes"}, (p.stdout, why, ids)


@requires_monitoring
def test_hidden_ignore_is_still_refused(tmp_path):
    root = receiver(tmp_path, "addopts = --ignore=tests/test_hidden.py\n", "def test_yes():\n    pass\n")
    (root / "tests/test_hidden.py").write_text("def test_hidden():\n    pass\n")
    _, why, _, _ = reported(tmp_path, root, "hidden_ignore", [str(KIT / "run_suite_parallel.py")])
    assert why and "--ignore tests/test_hidden.py" in why, why


def test_settings_probe_failure_never_falls_back_to_defaults(tmp_path):
    root = receiver(tmp_path, 'python_files = "unterminated\n', "def test_yes():\n    pass\n")
    p = subprocess.run([sys.executable, str(KIT / "run_suite_parallel.py")], cwd=root,
                       capture_output=True, text=True)
    assert p.returncode != 0 and "cannot declare collection settings" in p.stderr
    assert "passed" not in p.stdout and "run_suite_parallel:" not in p.stdout


def test_quoted_testpaths_survive_the_declaration(tmp_path):
    root = receiver(tmp_path, 'testpaths = "tests/nested space"\n', "def test_yes():\n    pass\n")
    (root / "tests/nested space").mkdir()
    (root / "tests/nested space/test_space.py").write_text("def test_space():\n    pass\n")
    args = RUNNER.collection_args(root)
    populations = []
    for extra in ([], args):
        p = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", *extra],
                           cwd=root, capture_output=True, text=True, check=True)
        populations.append({line for line in p.stdout.splitlines() if "::" in line})
    assert populations == [{"tests/nested space/test_space.py::test_space"}] * 2
