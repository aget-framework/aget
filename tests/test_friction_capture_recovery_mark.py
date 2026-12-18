"""In a git repository, a retried friction capture never reports success while its event is
absent from the recovery record (gh#3386, V340-08 half (a)).

The writer appends a frame, then replaces the recovery mark in the git directory. If the
replacement fails, the frame is on disk but the mark does not cover it. Before the fix a
second delivery of the same event returned success without repairing the mark, and every
later delivery did the same, so the capture file could be rolled back with no refusal.
"""
import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from tests._friction_capture_fixture import (
    CAPTURE, MARK, OBSTRUCTION, capture_ids, sha, stage, state, submit)


def blocked_retry(root, prior, field):
    """First delivery fails to save the mark; a retry runs while still blocked, then unblocked."""
    if prior:
        assert submit(root, "seed") == "logged"
    obstruction = root / OBSTRUCTION
    obstruction.mkdir()
    first = submit(root, field=field)
    data = (root / CAPTURE).read_bytes()
    rows = [dict(reply=first, **state(root))]
    for attempt in range(2):
        if attempt == 1:
            obstruction.rmdir()
        rows.append(dict(reply=submit(root, field=field), **state(root)))
        assert (root / CAPTURE).read_bytes() == data, "a retry must never add a frame"
    return rows, data


@pytest.mark.parametrize("case,prior,field", [
    ("no recovery record yet", False, "event_id"),
    ("older recovery record", True, "event_id"),
    ("message ID fallback", False, "message_id"),
])
def test_retry_does_not_report_success_until_the_recovery_record_covers_it(tmp_path, case, prior, field):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    rows, data = blocked_retry(root, prior, field)
    n = int(prior)
    # First delivery: frame written, mark not saved, and the writer says so.
    assert rows[0] == dict(reply="unavailable", frames=n + 1, marked=n, exact=False)
    # Retry while the mark still cannot be saved: not acknowledged, still no coverage.
    assert rows[1]["reply"] == "unavailable", "success was reported with the event absent from the mark"
    assert rows[1]["marked"] == n and not rows[1]["exact"]
    # Retry once writable: acknowledged, and the mark now covers the file exactly.
    assert rows[2]["reply"] == "logged" and rows[2]["exact"]
    ids = json.loads((root / MARK).read_text())["ids"]
    assert set(ids) == capture_ids(root) and len(ids) == n + 1
    assert set(ids.values()) == {sha(b"fixture")}


def test_covered_retry_leaves_both_files_untouched_even_when_the_mark_cannot_be_replaced(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    mark, data = root / MARK, root / CAPTURE
    assert submit(root) == "logged"
    receipt = (mark.read_bytes(), data.read_bytes(), mark.stat().st_ino)
    obstruction = root / OBSTRUCTION
    obstruction.mkdir()
    assert submit(root) == "logged"          # already covered: nothing to repair, nothing written
    assert receipt == (mark.read_bytes(), data.read_bytes(), mark.stat().st_ino)
    obstruction.rmdir()
    assert submit(root) == "logged"
    assert receipt == (mark.read_bytes(), data.read_bytes(), mark.stat().st_ino)


def test_reused_event_with_other_content_and_a_rolled_back_file_are_still_refused(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    mark, data = root / MARK, root / CAPTURE
    assert submit(root) == "logged"
    before = (mark.read_bytes(), data.read_bytes())
    assert submit(root, text="conflict") == "unavailable"
    assert (mark.read_bytes(), data.read_bytes()) == before
    assert submit(root, event="second") == "logged"
    data.write_bytes(before[1])              # roll the capture file back past an acknowledged frame
    previous = mark.read_bytes()
    assert submit(root, event="second") == "unavailable"
    assert mark.read_bytes() == previous and data.read_bytes() == before[1]


def deliver_concurrently(root, count, event):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(lambda _: submit(root, event), range(count)))


def test_eight_concurrent_deliveries_of_one_id_add_one_frame(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    assert deliver_concurrently(root, 8, "parallel") == ["logged"] * 8
    assert state(root) == dict(frames=1, marked=1, exact=True)


def test_eight_concurrent_retries_repair_the_mark_once_and_add_no_frame(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    obstruction = root / OBSTRUCTION
    obstruction.mkdir()
    assert submit(root, "parallel") == "unavailable"
    assert state(root) == dict(frames=1, marked=0, exact=False)
    assert deliver_concurrently(root, 8, "parallel") == ["unavailable"] * 8
    assert state(root) == dict(frames=1, marked=0, exact=False)
    obstruction.rmdir()
    assert deliver_concurrently(root, 8, "parallel") == ["logged"] * 8
    assert state(root) == dict(frames=1, marked=1, exact=True)
    assert set(json.loads((root / MARK).read_text())["ids"]) == capture_ids(root)


def test_distinct_events_in_one_session_each_add_a_frame_under_concurrency(tmp_path):
    'requirement-pending: V340-08 capture integrity (gh#3386) has no registered requirement binding yet'
    root = stage(tmp_path)
    with ThreadPoolExecutor(max_workers=4) as pool:
        replies = list(pool.map(lambda n: submit(root, f"event-{n}", text="fixture"), range(8)))
    assert replies == ["logged"] * 8
    assert state(root) == dict(frames=8, marked=8, exact=True)
