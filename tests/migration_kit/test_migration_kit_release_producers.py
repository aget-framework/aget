"""I158 (impact's decision log, 2026-10-25; F-G22-10, FWK-R031): a merge session's selection that differs from its
approved baseline selection only by test producer files the release itself placed (digest-verified) counts as the
approved selection. A member-added conftest, an edited placed conftest, or any other key's difference still refuses.

Round 8 (SOCIAL) and the FWK-R030 rehearsal (ITCONSULT r1, r2): the release places `tests/conftest.py`, so the run's
witness lists it as a producer the pre-merge baseline did not have, and F read INCONCLUSIVE "selection differs from the
baseline's standing policy (producers)"."""
import hashlib
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

from _kit_report import SELECTION

HERE = Path(__file__).resolve().parents[2] / "scripts/migration_kit"
sys.path.insert(0, str(HERE))
import result_binding as RBND  # noqa: E402

_s = importlib.util.spec_from_file_location("after_run_check_i158", HERE / "after_run_check.py")
ARC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ARC)

PLACED = "tests/conftest.py"


def rows(selection, narrowed=()):
    inv = "a" * 32
    return inv, [
        {"rec": "start", "token": "t", "inv": inv, "pid": 1, "args": [], "dir": ".", "lf": False},
        {"rec": "event", "token": "t", "inv": inv, "nodeid": "tests/test_x.py::test_a", "when": "setup",
         "outcome": "passed"},
        {"rec": "finish", "token": "t", "inv": inv, "exit": 0, "events": 1, "collected": 1, "ran": 1,
         "deselected": [], "narrowed": list(narrowed), "dropped": 0, "suppressed": [], "selection": selection,
         "census": []}]


def with_producers(*extra, drop=()):
    return {**SELECTION, "producers": sorted((set(SELECTION["producers"]) - set(drop)) | set(extra))}


def judge(selection, release_producers, narrowed=(), approved=()):
    inv, rs = rows(selection, narrowed)
    return RBND._invocation(rs, inv, policy=dict(SELECTION), approved=approved, release_producers=release_producers)


def test_a_release_placed_producer_counts_as_the_approved_selection():
    events, why = judge(with_producers(PLACED), {PLACED})
    assert why is None and events


def test_without_the_ruling_input_the_refusal_stands():
    _, why = judge(with_producers(PLACED), set())
    assert "selection differs from the baseline's standing policy (producers)" in why


@pytest.mark.parametrize("selection,placed,label", [
    (with_producers("tests/member_conftest.py"), {PLACED}, "member-added producer"),
    (with_producers(PLACED, "tests/member_conftest.py"), {PLACED}, "placed plus a member producer"),
    (with_producers(PLACED, drop=["fixture"]), {PLACED}, "a baseline producer removed"),
    ({**with_producers(PLACED), "plugins": ["pytest-xdist"]}, {PLACED}, "another key differs"),
])
def test_anything_else_still_refuses(selection, placed, label):
    _, why = judge(selection, placed)
    assert why and "selection differs" in why, label


def test_the_r17_approval_is_still_the_baselines_own_digest():
    narrowed = ["tests/test_y.py: excluded by the CI list"]
    _, why = judge(with_producers(PLACED), {PLACED}, narrowed=narrowed)
    assert why and RBND.selection_digest(SELECTION)[:12] in why
    events, why = judge(with_producers(PLACED), {PLACED}, narrowed=narrowed,
                        approved={RBND.selection_digest(SELECTION)})
    assert why is None and events
    _, why = judge(with_producers(PLACED), {PLACED}, narrowed=narrowed,
                   approved={RBND.selection_digest(with_producers(PLACED))})
    assert why, "an approval of the adjusted selection is not an approval of the baseline's"


def _repo(tmp_path, committed, working=None):
    root = tmp_path / "m"
    (root / "tests").mkdir(parents=True)
    (root / PLACED).write_text(committed)
    g = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(g + ["init", "-q"], check=True)
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-qm", "c"], check=True)
    if working is not None:
        (root / PLACED).write_text(working)
    return root


RELEASE = "import pytest\n"
ITEM = {"path": PLACED, "op": "write", "sha256": hashlib.sha256(RELEASE.encode()).hexdigest()}


def test_placed_producers_are_digest_verified(tmp_path):
    assert ARC.release_placed_producers(_repo(tmp_path, RELEASE), {"items": [ITEM]}) == {PLACED}


@pytest.mark.parametrize("committed,working,item", [
    ("edited\n", None, ITEM),                                   # an edited placed conftest, committed
    (RELEASE, "edited\n", ITEM),                                # edited in the working tree only
    (RELEASE, None, {**ITEM, "receiver_authored": True}),       # the member's own bytes, placed by the write list
    (RELEASE, None, {**ITEM, "op": "hold"}),                    # a merge, not a placement
])
def test_anything_but_placed_release_bytes_is_not_a_release_producer(tmp_path, committed, working, item):
    assert ARC.release_placed_producers(_repo(tmp_path, committed, working), {"items": [item]}) == set()
