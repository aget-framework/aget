"""launch_batch.SESSION_TOOL_LIMITS (v3.38.0 pre-tag proof, F-G22-2): a batch session's Bash tool keeps the end of a
long suite output and does not move a suite run longer than 120 s to the background.

The v3.38.0 producer copy proof read two receiver baselines INCONCLUSIVE with "0 kit report line(s)": one suite's
output passed the harness's default 30000-character capture (its end, with the report line, was lost); the other ran
past the default 120 s timeout and was moved to the background. Both were reproduced on a synthetic suite with
Claude Code 2.1.310 and both cleared with these variables. The report checks themselves are unchanged: a result that
still lacks the report line refuses, as before."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


lb = load("launch_batch", "scripts/migration_kit/launch_batch.py")
RB = load("result_binding", "scripts/migration_kit/result_binding.py")
CI = load("copy_isolation", "scripts/migration_kit/copy_isolation.py")


def test_session_env_raises_the_bash_output_cap_and_timeouts(tmp_path, monkeypatch):
    monkeypatch.setenv("BASH_MAX_OUTPUT_LENGTH", "4000")          # an operator value never lowers the kit's
    monkeypatch.setenv("BASH_DEFAULT_TIMEOUT_MS", "1000")
    env = lb.session_env(tmp_path)
    assert env["BASH_MAX_OUTPUT_LENGTH"] == "150000"               # the harness clamps to at most 150000
    assert int(env["BASH_DEFAULT_TIMEOUT_MS"]) > 120000
    assert int(env["BASH_MAX_TIMEOUT_MS"]) >= int(env["BASH_DEFAULT_TIMEOUT_MS"])
    assert int(env["BASH_DEFAULT_TIMEOUT_MS"]) < lb.LIMIT_S * 1000   # the session's own limit still bounds a run


def test_the_copy_route_keeps_the_limits(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    env = CI.contained_env(run, None, lb.SESSION_ALLOW_PROTOCOL, hooks="copy", base=lb.session_env(run))
    for k, v in lb.SESSION_TOOL_LIMITS.items():
        assert env[k] == v


def test_a_result_cut_before_its_report_line_still_refuses(tmp_path):
    """The shape the proof saw: head, the harness's truncation marker, and an end inside a traceback."""
    text = ("Exit code 1\n...F....F [  5%]\n\n... [20012 characters truncated] ...\n\n"
            "    def test_x():\n>       assert False\nE       assert False\n")
    ids, why, _ = RB.report_failures(str(tmp_path / "report.jsonl"), "token", text)
    assert ids == [] and why == "0 kit report line(s) in the output, not exactly one well-formed line"
