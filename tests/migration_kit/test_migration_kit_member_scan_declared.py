"""The kit reads the security scan a member's own CI declares, and runs nothing (CAP-MIG-021).

Each behaviour has a failing-side case (a scan that must be reported, or its absence reported as such) and a passing
side. `no scan declared` is a result of its own, never a pass.
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("member_scan_declared", ROOT / "scripts/migration_kit/member_scan_declared.py")
MS = importlib.util.module_from_spec(spec)
sys.modules["member_scan_declared"] = MS
spec.loader.exec_module(MS)

# The step the shipped templates declare today (template-advisor-aget .github/workflows/ci.yml lines 104-106).
TEMPLATE_STEP = """\
jobs:
  security:
    steps:
    - name: Security scan
      run: |
        # Check for common security issues
        python -m pip install bandit
        bandit -r . -ll || true  # Non-blocking
"""

BLOCKING = """\
jobs:
  security:
    steps:
    - uses: actions/checkout@v4
    - name: Scan
      run: bandit -r scripts tests -lll -iii -x tests/fixtures,docs --skip B101,B404
"""


def _member(tmp_path, files):
    wf = tmp_path / ".github" / "workflows"
    wf.mkdir(parents=True)
    for name, text in files.items():
        (wf / name).write_text(text)
    return tmp_path


def test_blocking_scan_reports_thresholds_and_exclusions(tmp_path):
    """CAP-MIG-021-04: blocking scan reports thresholds and exclusions."""
    rep = MS.declared_scans(_member(tmp_path, {"ci.yml": BLOCKING}))
    assert rep["status"] == MS.DECLARED
    (scan,) = rep["scans"]
    assert scan["tool"] == "bandit" and scan["blocking"] is True
    assert scan["severity_floor"] == "high" and scan["confidence_floor"] == "high"
    assert scan["exclude"] == ["tests/fixtures", "docs"] and scan["skip"] == ["B101", "B404"]
    assert scan["file"] == "ci.yml" and scan["line"] == 6


def test_template_step_is_declared_but_not_blocking(tmp_path):
    """CAP-MIG-021-04: template step is declared but not blocking."""
    rep = MS.declared_scans(_member(tmp_path, {"ci.yml": TEMPLATE_STEP}))
    assert rep["status"] == MS.DECLARED
    (scan,) = rep["scans"]  # `pip install bandit` is not a scan; the bandit -r line is
    assert scan["blocking"] is False and scan["severity_floor"] == "medium" and scan["confidence_floor"] == "low"


def test_continue_on_error_makes_the_scan_non_blocking(tmp_path):
    """CAP-MIG-021-04: continue on error makes the scan non blocking."""
    text = "steps:\n- name: Scan\n  continue-on-error: true\n  run: bandit -r . -lll\n- name: Next\n  run: echo ok\n"
    (scan,) = MS.declared_scans(_member(tmp_path, {"ci.yml": text}))["scans"]
    assert scan["blocking"] is False


def test_a_later_step_does_not_inherit_a_soft_step(tmp_path):
    """CAP-MIG-021-04: a later step does not inherit a soft step."""
    text = ("steps:\n- name: Soft\n  continue-on-error: true\n  run: echo hi\n"
            "- name: Scan\n  run: bandit -r . -lll\n")
    (scan,) = MS.declared_scans(_member(tmp_path, {"ci.yml": text}))["scans"]
    assert scan["blocking"] is True


def test_no_workflows_folder_reads_no_scan_declared(tmp_path):
    """CAP-MIG-021-04: no workflows folder reads no scan declared."""
    rep = MS.declared_scans(tmp_path)
    assert rep["status"] == MS.NO_SCAN == "no scan declared"
    assert rep["scans"] == [] and rep["workflows_dir_present"] is False


def test_workflow_without_a_scanner_reads_no_scan_declared(tmp_path):
    """CAP-MIG-021-04: workflow without a scanner reads no scan declared."""
    text = "steps:\n- run: pytest -q\n- run: python -m pip install bandit  # installs, does not scan\n"
    rep = MS.declared_scans(_member(tmp_path, {"ci.yml": text}))
    assert rep["status"] == MS.NO_SCAN and rep["workflows_dir_present"] is True


def test_commented_scan_is_not_a_declaration(tmp_path):
    """CAP-MIG-021-04: commented scan is not a declaration."""
    rep = MS.declared_scans(_member(tmp_path, {"ci.yml": "steps:\n  # - run: bandit -r . -lll\n- run: pytest\n"}))
    assert rep["status"] == MS.NO_SCAN


def test_other_scanners_and_actions_are_found(tmp_path):
    """CAP-MIG-021-04: other scanners and actions are found."""
    text = ("steps:\n- uses: github/codeql-action/analyze@v3\n- run: pip-audit -r requirements.txt\n"
            "- uses: gitleaks/gitleaks-action@v2\n")
    tools = [s["tool"] for s in MS.declared_scans(_member(tmp_path, {"a.yaml": text}))["scans"]]
    assert tools == ["codeql", "pip-audit", "gitleaks"]


def test_it_runs_nothing(tmp_path, monkeypatch):
    """CAP-MIG-021-06: it runs nothing."""
    def boom(*a, **k):
        raise AssertionError("the detector must not start a process")
    for name in ("run", "Popen", "check_output", "check_call", "call"):
        monkeypatch.setattr(subprocess, name, boom)
    assert "subprocess" not in vars(MS) and "os" not in vars(MS)  # the module imports neither
    assert MS.declared_scans(_member(tmp_path, {"ci.yml": BLOCKING}))["status"] == MS.DECLARED


def test_cli_reports_json_and_exit_codes(tmp_path, capsys):
    """CAP-MIG-021-04: cli reports json and exit codes."""
    member = _member(tmp_path, {"ci.yml": BLOCKING})
    assert MS.main([str(member), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == MS.DECLARED
    assert MS.main([str(tmp_path / "absent")]) == 2
    assert "not a directory" in capsys.readouterr().err


def test_cli_text_names_a_non_blocking_scan(tmp_path, capsys):
    """CAP-MIG-021-04: cli text names a non blocking scan."""
    assert MS.main([str(_member(tmp_path, {"ci.yml": TEMPLATE_STEP}))]) == 0
    assert "NON-BLOCKING" in capsys.readouterr().out


def test_commented_continue_on_error_does_not_soften_bandit(tmp_path):
    """CAP-MIG-021-04: comments do not change scan enforcement."""
    text = "steps:\n- name: Scan\n  # continue-on-error: true\n  run: bandit -r . -lll\n"
    (scan,) = MS.declared_scans(_member(tmp_path, {"ci.yml": text}))["scans"]
    assert scan["blocking"] is True


def _one(run, **step):
    """The single scan of a job with one `run:` step, written as YAML by the library, not by hand."""
    text = yaml.safe_dump({"jobs": {"s": {"steps": [{"name": "Scan", "run": run, **step}]}}})
    (scan,) = MS.scan_workflow_text(text)
    return scan


@pytest.mark.parametrize("command", [
    "bandit -r .", "python -m bandit -r .", "python3.12 -m bandit -r .", "uvx bandit -r .", "pipx run bandit -r .",
    "uv run bandit -r .", ".venv/bin/bandit -r .", "PYTHONPATH=. bandit -r .", "pip install bandit && bandit -r .",
    "cd src; bandit -r .", "env -- bandit -r .", "command -- bandit -r .", "command -p bandit -r .",
    "command -v bandit && bandit -r .", "sudo -u ci bandit -r .",
    "uv run --offline --no-project bandit -r .", "uvx --from bandit==1.9.4 bandit -r .", "mask=$((1 << 3))\nbandit -r .",
    "if (( 1 << 3 )); then echo x; fi\nbandit -r ."])
def test_common_ways_to_start_bandit_are_found(command):
    """CAP-MIG-021-04: common ways to start the scanner are one blocking scan."""
    expected = MS.NOT_KNOWN if "fi\n" in command else True      # beside a condition the script is not plain
    assert (_one(command)["tool"], _one(command)["blocking"]) == ("bandit", expected)


@pytest.mark.parametrize("command", [
    "echo bandit -r .", "pip install bandit", "bandit --version", "python scripts/bandit_gate.py", "# bandit -r .",
    "cat > note.txt <<EOF\nbandit -r . -lll\nEOF", "cat <<-'END'\n\tbandit -r .\n\tEND\necho done",
    "command -v bandit", "command -V bandit || true", "git commit -m 'run\nbandit -r .'", 'printf "%s" "$(echo "\nbandit -r .\n")"', 'echo "$(echo \')\' "(\nbandit -r .")"'])
def test_text_that_only_mentions_a_scanner_is_not_a_scan(command):
    """CAP-MIG-021-04: an argument, a comment, a here-document or a quoted line is not a scan."""
    assert MS.scan_workflow_text(yaml.safe_dump({"jobs": {"s": {"steps": [{"run": command}]}}})) == []


@pytest.mark.parametrize("command, blocking", [
    ("bandit -r . || true", False), ("bandit -r . || :", False), ("bandit -r . || exit 0", False),
    ("bandit -r . \\\n  || true", False), ("bandit -r . ||\n  true", False), ("bandit -r . || echo found", False),
    ("bandit -r . --exit-zero", False), ("bandit -r . && echo ok || true", False), ("bandit -r . || exit 1", True),
    ("bandit -r .\t# example: || true", True), ("bandit -r .\ntrue", True), ("bandit -r . ; echo done", True),
    ("bandit -r . | tee out.txt", MS.NOT_KNOWN), ("bandit -r . || python report.py", MS.NOT_KNOWN),
    ("set +e\nbandit -r .", MS.NOT_KNOWN), ("if bandit -r .; then echo ok; fi", MS.NOT_KNOWN),
    ("if\n  bandit -r .\nthen\n  echo handled\nfi", MS.NOT_KNOWN), ("check() { bandit -r .; }\necho x", MS.NOT_KNOWN),
    ("exec bandit -r . || true", MS.NOT_KNOWN), ("(bandit -r .) || true", MS.NOT_KNOWN), ("bandit -r . &", MS.NOT_KNOWN),
    ('bandit -r . || exit "$STATUS"', MS.NOT_KNOWN), ("bandit -r . || exit", True), ("bandit -r . || exit 256", MS.NOT_KNOWN),
    ("bandit -r . $OPTS", MS.NOT_KNOWN), ("exit 0\nbandit -r .", MS.NOT_KNOWN), ("trivy fs . $OPTS", MS.NOT_KNOWN),
    ("trivy fs .", False), ("trivy fs --exit-code 1 .", True), ("bandit -r . -- --exit-zero", True),
    ("semgrep scan --config auto .", MS.NOT_KNOWN), ("gitleaks git --exit-code 0", MS.NOT_KNOWN),
    ("semgrep scan . || true", False), ("bandit -r . <<< --exit-zero", True),
    ("bandit -r . && exit 0 || echo failed && exit 1", MS.NOT_KNOWN),
    ("if grep -r key .; then\n  exit 1\nfi\nbandit -r . || true", False), ("f() { bandit -r . || true; }\nf", False)])
def test_whether_a_finding_can_fail_the_step(command, blocking):
    """CAP-MIG-021-04: blocking is read from the shell's own structure, and is not known where that does not settle it."""
    assert _one(command)["blocking"] == blocking


def test_options_on_a_continued_line_are_read():
    """CAP-MIG-021-04: a continued command keeps its options, and the line is where the command starts."""
    text = ("jobs:\n  s:\n    steps:\n    - run: |\n        echo start\n        bandit -r . \\\n"
            "          -lll -iii -x tests,docs \\\n          --skip B101 || true\n")
    (scan,) = MS.scan_workflow_text(text)
    assert (scan["severity_floor"], scan["confidence_floor"]) == ("high", "high")
    assert (scan["exclude"], scan["skip"], scan["blocking"], scan["line"]) == (["tests", "docs"], ["B101"], False, 6)


@pytest.mark.parametrize("options, severity, confidence", [
    ("--severity-level high --confidence-level=medium", "high", "medium"), ("-llii", "medium", "medium"),
    ("-l -l -l", "high", "low"), ("-f json -o out.json -ll", "medium", "low"), ("--severity-level all", "low", "low"),
    ("", "low", "low")])
def test_bandit_thresholds(options, severity, confidence):
    """CAP-MIG-021-04: long, combined and repeated threshold options are read."""
    scan = _one(f"bandit -r . {options}")
    assert (scan["severity_floor"], scan["confidence_floor"]) == (severity, confidence)


def test_bandit_lists_and_files():
    """CAP-MIG-021-04: attached and long forms of the lists, the configuration and the baseline are read."""
    scan = _one("bandit -r . -xtests,docs --skip=B101 -t B324 -c pyproject.toml -b base.json")
    assert (scan["exclude"], scan["skip"], scan["tests"]) == (["tests", "docs"], ["B101"], ["B324"])
    assert (scan["config"], scan["baseline"]) == ("pyproject.toml", "base.json")


@pytest.mark.parametrize("command", ["bandit -r . -${{ matrix.level }}", "bandit -r . ${{ env.OPTIONS }}",
                                     "bandit -r . --severity-level ${{ matrix.level }}", "bandit -r . $BANDIT_OPTS",
                                     "bandit -r . --severity-level=$LEVEL", "bandit -r . `cat options`",
                                     "bandit -r . ${{ format('{0} \"|| true', matrix.level) }}"])
def test_a_threshold_from_an_expression_is_not_known(command):
    """CAP-MIG-021-04: a matrix value never reads as the default threshold."""
    assert _one(command)["severity_floor"] == MS.NOT_KNOWN


def test_soft_settings_belong_to_their_own_job_and_step():
    """CAP-MIG-021-04: a soft job covers its steps; a soft step or a later job covers no other step."""
    text = ("jobs:\n  soft:\n    continue-on-error: true\n    steps:\n    - run: bandit -r a\n"
            "  hard:\n    steps:\n    -\n      continue-on-error: true\n      run: echo hi\n    -\n"
            "      run: bandit -r b\n    - run: bandit -r c\n"
            "  next:\n    continue-on-error: ${{ matrix.soft }}\n    steps:\n    - run: bandit -r d\n")
    assert [s["blocking"] for s in MS.scan_workflow_text(text)] == [False, True, True, MS.NOT_KNOWN]


def test_two_scans_on_one_line_are_two_entries():
    """CAP-MIG-021-04: each call is reported with its own options."""
    text = yaml.safe_dump({"jobs": {"s": {"steps": [{"run": "bandit -r a -l && bandit -r b -lll"}]}}})
    assert [s["severity_floor"] for s in MS.scan_workflow_text(text)] == ["low", "high"]


def test_quoted_and_folded_run_values_are_read():
    """CAP-MIG-021-04: the workflow is read as YAML, so the way a value is written does not hide a scan."""
    text = 'jobs:\n  s:\n    steps:\n    - run: "bandit -r . -lll"\n    - run: >-\n        bandit -r .\n        -ll\n'
    assert [s["severity_floor"] for s in MS.scan_workflow_text(text)] == ["high", "medium"]


@pytest.mark.parametrize("inputs, blocking", [
    ({"severity": "HIGH,CRITICAL", "exit-code": 0, "skip-dirs": "tests"}, False),
    ({"severity": "HIGH,CRITICAL", "exit-code": 1, "skip-dirs": "tests"}, True),
    ({"severity": "HIGH,CRITICAL", "skip-dirs": "tests"}, False)])
def test_the_trivy_action_reports_its_policy(inputs, blocking):
    """CAP-MIG-021-04: Trivy fails the job on a finding only when an exit code is set."""
    step = {"uses": "aquasecurity/trivy-action@v0", "with": inputs}
    (scan,) = MS.scan_workflow_text(yaml.safe_dump({"jobs": {"s": {"steps": [step]}}}))
    assert (scan["severities"], scan["exclude"], scan["blocking"]) == (["HIGH", "CRITICAL"], ["tests"], blocking)


def test_a_workflow_that_cannot_be_read_is_not_no_scan(tmp_path):
    """CAP-MIG-021-04: text that is not YAML gives `scan not known` and names the file, never `no scan declared`."""
    rep = MS.declared_scans(_member(tmp_path, {"ci.yml": "jobs:\n\ts: [\n"}))
    assert rep["status"] == MS.UNKNOWN and rep["unreadable"] == ["ci.yml: ScannerError"]


@pytest.mark.parametrize("text", ["", "a", "[]", "jobs: []", "jobs: {s: null}", "jobs: {s: {steps: {}}}",
                                  "jobs: {s: {steps: [a, null, {run: [bandit]}, {uses: {}}]}}",
                                  "steps: [{run: 'bandit \"-r'}]", "steps: [{run: \"cat <<EOF\\nbandit\"}]"])
def test_odd_workflow_shapes_do_not_crash(text):
    """CAP-MIG-021-04: an unusual shape is read as far as it goes."""
    assert isinstance(MS.scan_workflow_text(text), list)


@pytest.mark.parametrize("script", [
    "bandit -r .", "bandit -r . || true", "bandit -r . || exit 1", "bandit -r . || exit 0", "bandit -r . && echo ok || true",
    "echo a && bandit -r .", "bandit -r .\necho after", "bandit -r . || echo found\necho after", "bandit -r . || exit",
    "bandit -r . | cat", "if\nbandit -r .\nthen\necho x\nfi", "f() { bandit -r .; }\necho x", "exec bandit -r . || true",
    "set +e\nbandit -r .\necho after", "(bandit -r .) || true", "bandit -r . \\\n || true", "bandit -r . || exit 256",
    "! bandit -r .", "bandit -r . && echo ok\necho after", "STATUS=0\nbandit -r . || exit $STATUS",
    "for d in a b; do bandit -r $d; done", "bandit -r . # || true", "bandit -r . &\nwait",
    "if false; then\n exit 1\nfi\nbandit -r . || true", "f() { bandit -r . || true; }\nf", "(bandit -r . || true)",
    "bandit -r . && exit 3 || true", "bandit -r . || true && exit 0", "bandit -r . || exit 3 | cat",
    "bandit -r . && exit 0 || echo failed && exit 1", "mask=$((1 << 3))\nbandit -r .", "env -- bandit -r . || true"])
def test_a_definite_answer_agrees_with_bash(tmp_path, script):
    """CAP-MIG-021-04: with a scanner that finds something, `blocking` is what `bash -e` does, or it is not known."""
    fake = tmp_path / "bandit"
    fake.write_text("#!/bin/sh\nexit 1\n")
    fake.chmod(0o755)
    code = subprocess.run(["bash", "-e", "-c", script], env={"PATH": f"{tmp_path}:/usr/bin:/bin"},
                          capture_output=True, cwd=tmp_path).returncode
    assert _one(script)["blocking"] in (MS.NOT_KNOWN, code != 0)


@pytest.mark.parametrize("where", ["step", "job", "workflow"])
def test_another_shell_leaves_blocking_not_known(where):
    """CAP-MIG-021-04: exit rules are read only for bash and sh; `bash` named outright changes nothing."""
    def answer(shell):
        step = {"run": "bandit -r ."}
        job = {"steps": [step]}
        flow = {"jobs": {"s": job}}
        if where == "step":
            step["shell"] = shell
        else:
            (job if where == "job" else flow)["defaults"] = {"run": {"shell": shell}}
        (scan,) = MS.scan_workflow_text(yaml.safe_dump(flow))
        return scan["blocking"]
    assert (answer("pwsh"), answer("bash {0}"), answer("bash")) == (MS.NOT_KNOWN, MS.NOT_KNOWN, True)


def test_control_characters_in_a_command_do_not_crash():
    """CAP-MIG-021-04: any text the workflow can hold is only text."""
    (scan,) = MS.scan_workflow_text('steps:\n- run: "bandit \\x010\\x02 -ll"\n')
    assert scan["severity_floor"] == "medium"


def test_a_scan_inside_arithmetic_is_found():
    """CAP-MIG-021-04 (V340-04): a finding count added up in `$(( ))` still starts the scanner."""
    assert _one("total=$((total + $(trivy fs -q . | wc -l)))")["tool"] == "trivy"
