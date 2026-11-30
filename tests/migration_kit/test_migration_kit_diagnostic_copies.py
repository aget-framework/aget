"""F-G22-9 (G2.2 round 8, FWK-R030): Claude Code 2.1.310 transcripts hold `api-request-blob` records, copies of each
API request's messages, so every tool call id appears twice: once in the record of the call the session made, once in
the copy. At 66cc6462 the one reader for F and the baseline producer (result_binding.last_call_output) counted both
and refused every merge-session transcript of round 8's wave 1 ("a tool call id is used by more than one call"), so
F read INCONCLUSIVE for all five positives.

Each test here builds the record shapes read from those five transcripts (assistant and user records with
`sessionId`; a blob with `type`, `sessionId`, `hash`, `message`). The copy tests fail at 66cc6462 and pass after the
change. The refusal tests refuse at both; at 66cc6462 every copy case refused for the wrong reason (a duplicate id),
and the genuine collision check is kept under its own reason."""
import importlib.util
import json
from pathlib import Path

import pytest

BATCH = Path(__file__).resolve().parents[2] / "scripts/migration_kit"


def load(name):
    spec = importlib.util.spec_from_file_location(name, BATCH / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RB = load("result_binding")
SUITE = "python3 -m pytest tests -q"


def use(i, cmd, name="Bash"):
    return {"type": "tool_use", "id": i, "name": name, "input": {"command": cmd} if cmd is not None else {}}


def res(i, text):
    return {"type": "tool_result", "tool_use_id": i, "content": text}


def rec(role, *blocks):
    """A record of what the session did (assistant call or user result)."""
    return json.dumps({"type": role, "sessionId": "S", "uuid": "u", "message": {"role": role, "content": list(blocks)}})


def blob(role, *blocks):
    """A diagnostic copy of a request's message, as 2.1.310 writes it."""
    return json.dumps({"type": "api-request-blob", "sessionId": "S", "hash": "h" * 64,
                       "message": {"role": role, "content": list(blocks)}})


def read(*lines):
    return RB.last_call_output("\n".join(lines) + "\n", lambda c: c == SUITE, bash_only=True, with_error=True)


def test_copies_of_executed_calls_are_not_calls():
    """The round-8 shape: calls and results, then the request's copy of both. The last suite call's own output is
    read (at 66cc6462: refused, every id counted twice)."""
    out, why, err = read(rec("assistant", use("t1", "git status")), rec("user", res("t1", "clean")),
                         rec("assistant", use("t2", SUITE)), rec("user", res("t2", "3 passed in 0.1s")),
                         blob("assistant", use("t1", "git status"), use("t2", SUITE)),
                         blob("user", res("t1", "clean"), res("t2", "3 passed in 0.1s")))
    assert (out, why, err) == ("3 passed in 0.1s", None, False)


def test_a_copy_does_not_hide_a_later_suite_call():
    """Copies of the first run followed by a second, executed run: the second is the last call (the copy neither
    adds a call nor takes the place of one)."""
    out, why, _ = read(rec("assistant", use("t1", SUITE)), rec("user", res("t1", "1 failed in 0.1s")),
                       blob("assistant", use("t1", SUITE)), blob("user", res("t1", "1 failed in 0.1s")),
                       rec("assistant", use("t2", SUITE)), rec("user", res("t2", "2 passed in 0.1s")),
                       blob("assistant", use("t2", SUITE)), blob("user", res("t2", "2 passed in 0.1s")))
    assert (out, why) == ("2 passed in 0.1s", None)


def test_a_genuine_collision_still_refuses():
    """Two EXECUTION records with one id stay refused, copies or not (Codex G2.3 item 2: keep the collision check)."""
    _, why, _ = read(rec("assistant", use("t1", "echo hi")), rec("user", res("t1", "hi")),
                     rec("assistant", use("t1", SUITE)), rec("user", res("t1", "3 passed in 0.1s")),
                     blob("assistant", use("t1", SUITE)))
    assert why and "more than one call" in why, why


@pytest.mark.parametrize("case", ["no-call", "other-command", "before-call", "result-no-call"])
def test_a_copy_must_copy_a_call_recorded_before_it(case):
    """A copy that names no executed call, copies a different command, comes before its call, or copies a result of
    no executed call is a transcript the kit cannot read: refused, never read past."""
    head = [rec("assistant", use("t1", SUITE)), rec("user", res("t1", "3 passed in 0.1s"))]
    lines = {"no-call": head + [blob("assistant", use("t9", SUITE))],
             "other-command": head + [blob("assistant", use("t1", SUITE + " -k fast"))],
             "before-call": [blob("assistant", use("t1", SUITE))] + head,
             "result-no-call": head + [blob("user", res("t9", "3 passed in 0.1s"))]}[case]
    _, why, _ = read(*lines)
    assert why and "diagnostic copy" in why, (case, why)


def test_a_copy_of_a_non_bash_call_with_a_normalized_input_is_a_copy():
    """Measured in round 8: the copy of an Edit call carries the harness's defaulted `replace_all`, which the call's
    record does not. Only a `command` is compared, so the copy is still a copy."""
    edit = {"type": "tool_use", "id": "t1", "name": "Edit", "input": {"file_path": "a", "old_string": "x",
                                                                         "new_string": "y"}}
    edit_copy = {**edit, "input": {**edit["input"], "replace_all": False}}
    out, why, _ = read(rec("assistant", edit), rec("user", res("t1", "ok")),
                       rec("assistant", use("t2", SUITE)), rec("user", res("t2", "3 passed in 0.1s")),
                       blob("assistant", edit_copy, use("t2", SUITE)), blob("user", res("t1", "ok"),
                                                                            res("t2", "3 passed in 0.1s")))
    assert (out, why) == ("3 passed in 0.1s", None)


def test_a_copy_from_another_session_is_still_two_sessions():
    """A copy carries its session id, and the one-session rule reads it."""
    other = json.dumps({"type": "api-request-blob", "sessionId": "T", "hash": "h",
                        "message": {"role": "assistant", "content": [use("t1", SUITE)]}})
    _, why, _ = read(rec("assistant", use("t1", SUITE)), rec("user", res("t1", "3 passed in 0.1s")), other)
    assert why and "2 sessions" in why, why
