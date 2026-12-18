"""A harness event's stable ID is read once, defensively, and de-duplication across
prompts is shown on disk (gh#3386, V340-08 half (b)).

A delivery that carries an event or message ID is recorded once per (session, ID); a
delivery with no usable ID is recorded every time. A client ID of an unexpected type must
never turn a marked friction prompt into a dropped capture (CAP-FRIC-001-02: a dropped
capture is the worst failure, an over-capture is cheap).
"""
import importlib.util
import json
import sys
import uuid

import pytest

from tests._friction_capture_fixture import REPO, HOOK, capture_ids, stage, state, submit

spec = importlib.util.spec_from_file_location("capture_friction_under_test", REPO / HOOK)
hook = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(REPO / "scripts"))
try:
    spec.loader.exec_module(hook)
finally:
    sys.path.remove(str(REPO / "scripts"))


def test_same_event_across_prompts_is_one_frame_and_other_session_is_another(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    assert [submit(root, "evt-1") for _ in range(3)] == ["logged"] * 3
    assert state(root) == dict(frames=1, marked=1, exact=True)
    assert submit(root, "evt-1", session="other") == "logged"     # same ID, different session
    assert submit(root, "evt-2") == "logged"                      # same session, different ID
    assert state(root) == dict(frames=3, marked=3, exact=True)


def test_string_id_keys_are_unchanged_so_existing_marks_still_dedupe(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    assert submit(root, "evt-1", session="test") == "logged"
    expected = uuid.uuid5(uuid.NAMESPACE_URL, json.dumps(["aget-friction", "test", "evt-1"])).hex
    assert capture_ids(root) == {expected}


def test_event_id_wins_over_message_id_and_message_id_is_the_fallback(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    assert hook.event_id_of({"event_id": "e", "message_id": "m"}) == "e"
    assert hook.event_id_of({"message_id": "m"}) == "m"
    assert hook.event_id_of({"event_id": "  ", "message_id": "m"}) == "m"
    root = stage(tmp_path)
    assert submit(root, "m", field="message_id") == "logged"
    assert submit(root, "m", field="message_id") == "logged"
    assert state(root) == dict(frames=1, marked=1, exact=True)


@pytest.mark.parametrize("value,expected", [
    (12345, "12345"), (0, "0"), (True, None), (False, None), ("", None), ("  ", None),
    (None, None), (["a"], None), ({"a": 1}, None), (1.5, None)])
def test_event_id_of_accepts_text_and_integers_and_ignores_the_rest(value, expected):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    assert hook.event_id_of({"event_id": value}) == expected


@pytest.mark.parametrize("field,value", [
    ("event_id", 12345), ("message_id", 12345), ("event_id", True), ("event_id", "  "),
    ("event_id", ["a"])])
def test_an_unexpected_id_type_never_drops_the_capture(tmp_path, field, value):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    assert submit(root, value, field=field) == "logged"
    assert state(root)["frames"] == 1 and state(root)["exact"]


def test_a_numeric_id_is_stable_across_deliveries(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    assert [submit(root, 7) for _ in range(3)] == ["logged"] * 3
    assert state(root) == dict(frames=1, marked=1, exact=True)


def test_deliveries_with_no_usable_id_stay_distinct_by_design(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    assert submit(root, None) == submit(root, None) == "logged"
    assert state(root) == dict(frames=2, marked=2, exact=True)
