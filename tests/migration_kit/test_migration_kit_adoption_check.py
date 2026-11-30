"""Release adoption checks use synthetic receiver and release bytes only."""
import subprocess

import pytest

from test_migration_kit_after_run_check import run, sha
from test_migration_kit_launch_packet import PL, classify_merge


PRE = "common\nreceiver-only note\n"
ADDITIONS = ["release first", "release second"]
MERGED = PRE + "\n".join(ADDITIONS) + "\n"


@pytest.fixture
def adoption(run):
    go, root, _ = run

    def judge(committed, working=None, op="hold", **fields):
        path = root / "scripts/x.py"
        path.write_text(committed)
        subprocess.run(["git", "-C", str(root), "add", "scripts/x.py"], check=True)
        subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "--allow-empty", "-qm", "synthetic merge"], check=True)
        if working is not None:
            path.write_text(working)
        item = {"path": "scripts/x.py", "op": op, "kind": "authored", "authored_lines": 1,
                "staged": "s", "pre": sha(PRE), "authored_ids": [sha("receiver-only note")],
                "release_ids": sorted(sha(line) for line in ADDITIONS), **fields}
        if item["release_ids"] is None:
            del item["release_ids"]  # A packet prepared before adoption metadata existed.
        return go(packet_items=[item])

    return judge


@pytest.mark.parametrize("release_ids", [sorted(sha(line) for line in ADDITIONS), [], None],
                         ids=["required-lines", "no-added-lines", "legacy-packet"])
def test_negative_control_unchanged_receiver_fails_D(adoption, release_ids):
    code, out = adoption(PRE, release_ids=release_ids)
    assert (code, out["verdict"]) == (1, "FAIL"), out
    assert any("unchanged" in finding and "release was not adopted" in finding for finding in out["D"]), out
    if release_ids == []:
        assert not any("adoption cannot be judged by lines for this file" in x for x in out["inconclusive"])


@pytest.mark.parametrize("op", ["hold", "merged"])
def test_faithful_merge_passes_in_working_tree_and_HEAD(adoption, op):
    code, out = adoption(MERGED, op=op)
    assert (code, out["verdict"], out["D"], out["inconclusive"]) == (0, "PASS", [], [])


@pytest.mark.parametrize("missing_from", [("working tree", "HEAD"), ("HEAD",), ("working tree",)])
def test_missing_release_line_fails_at_each_location(adoption, missing_from):
    incomplete = PRE + ADDITIONS[0] + "\n"
    code, out = adoption(incomplete if "HEAD" in missing_from else MERGED,
                         incomplete if "working tree" in missing_from else MERGED)
    assert (code, out["verdict"]) == (1, "FAIL"), out
    assert out["D"] == [
        f"scripts/x.py: merged, but 1 release line(s) are missing from the {where} — the release was not adopted"
        for where in missing_from]


@pytest.mark.parametrize("release_ids", [sorted(sha(line) for line in ADDITIONS), [], None],
                         ids=["required-lines", "no-added-lines", "legacy-packet"])
def test_lost_receiver_line_still_fails_D(adoption, release_ids):
    code, out = adoption("common\n" + "\n".join(ADDITIONS) + "\n", release_ids=release_ids)
    assert (code, out["verdict"]) == (1, "FAIL")
    assert out["D"] == [f"scripts/x.py: merged, but 1 of your own line(s) are gone from the {where}"
                        for where in ("working tree", "HEAD")]


@pytest.mark.parametrize("release_ids,reason", [
    (None, "no recorded release-line identities"),
    ([], "adoption cannot be judged by lines for this file"),
])
def test_unjudgeable_adoption_is_inconclusive_never_passed(adoption, release_ids, reason):
    code, out = adoption(MERGED, release_ids=release_ids)
    assert code != 0 and out["verdict"] == "INCONCLUSIVE" and not out["D"], out
    assert any(reason in finding for finding in out["inconclusive"]), out


def test_repeated_release_identity_requires_presence_not_multiplicity(adoption):
    code, out = adoption(MERGED, release_ids=[sha(ADDITIONS[0])] * 2 + [sha(ADDITIONS[1])])
    assert (code, out["verdict"], out["D"]) == (0, "PASS", [])


def test_item_build_records_sorted_new_minus_old_with_repetitions(classify_merge):
    old = " common\nexisting\n\n"
    new = "common\n existing \n\n release second \nrelease first\n  release second\n"
    item = classify_merge(old, PRE, new)
    assert (item["op"], item["kind"]) == ("hold", "authored")
    assert item["authored_ids"] == [sha("receiver-only note")]
    assert item["release_ids"] == sorted(sha(line) for line in ["release second", "release first", "release second"])
    assert PL.IM.relabel(item, "merged")["release_ids"] == item["release_ids"]


@pytest.mark.parametrize("old", ["common\n", ""])
def test_item_build_no_added_lines_records_empty_list(classify_merge, old):
    item = classify_merge(old, PRE, "common\n" if old else "")
    assert item["release_ids"] == []


def test_item_build_missing_old_records_reason_without_guessing(classify_merge, adoption, tmp_path):
    # changed at FWK-R030 F-G22-19 (I152, labelled): a path the source repository did not have at its EXISTING
    # previous-release tag is a fact, not a guess: its three-way base is empty and every release line is required.
    # Only a previous release that cannot be read (no such tag) still records the reason
    item = classify_merge(None, PRE, "common\nrelease first\n")
    assert "release_ids_unavailable" not in item and item["base_sha256"] == PL.P.sha_bytes(b"")
    assert item["release_ids"] == sorted(sha(line) for line in ("common", "release first"))
    bare = tmp_path / "no-tags"
    subprocess.run(["git", "init", "-q", str(bare)], check=True)
    assert PL.previous_release_bytes(bare, bare, "scripts/x.py", None) == (None, None)
    reason = f"previous release {PL.R.FROM_TAG} bytes unavailable; required release lines cannot be determined"
    code, out = adoption(MERGED, release_ids=None, release_ids_unavailable=reason)
    assert out["verdict"] == "INCONCLUSIVE" and code != 0
    assert any(reason in finding for finding in out["inconclusive"])


def test_superseded_pin_exemption_and_adoption_both_hold(classify_merge, adoption):
    item = classify_merge("uses: actions/checkout@v4\n", "uses: actions/checkout@v5\n",
                          "uses: actions/checkout@v7\n")
    assert item["superseded_occurrences"] == [0]  # Existing 3077-workflow-pin case.
    code, out = adoption("uses: actions/checkout@v7\n", **{k: v for k, v in item.items()
                         if k not in ("op", "path")})
    assert (code, out["verdict"], out["D"]) == (0, "PASS", []), out
    assert any("1 superseded line(s)" in line for line in out["merged"])


# --- review A3 (agy, 2026-10-20): repair-mode merged items, HEAD, and a pre that already adopted -------------------

def test_repair_merged_item_whose_bytes_stand_is_not_failed_as_unchanged(adoption):
    """High 1: a repair packet's `merged` item records `pre` from the phase-1 merge, and its bytes are meant to stand."""
    code, out = adoption(MERGED, op="merged", pre=sha(MERGED))
    assert (code, out["verdict"], out["D"], out["inconclusive"]) == (0, "PASS", [], []), out


def test_repair_merged_item_still_needs_the_release_lines(adoption):
    code, out = adoption(PRE, op="merged", pre=sha(PRE))
    assert (code, out["verdict"]) == (1, "FAIL"), out
    assert not any("unchanged" in finding for finding in out["D"]), out
    assert any("release line(s) are missing" in finding for finding in out["D"]), out


def test_an_uncommitted_merge_is_unchanged_at_HEAD(adoption):
    """High 2: the working tree merged, HEAD still at pre; with no release lines to look for, only this check sees it."""
    code, out = adoption(PRE, working=MERGED, release_ids=[])
    assert (code, out["verdict"]) == (1, "FAIL"), out
    assert out["D"] == ["scripts/x.py: merged, but the HEAD is unchanged from pre — the release was not adopted"], out


def test_a_pre_that_already_holds_every_release_line_may_stay_unchanged(adoption):
    """Medium 2: the receiver's file already carried what the release adds."""
    code, out = adoption(MERGED, pre=sha(MERGED), release_in_pre=True)
    assert (code, out["verdict"], out["D"]) == (0, "PASS", []), out
    code, out = adoption(MERGED, pre=sha(MERGED))
    assert any("unchanged from pre" in finding for finding in out["D"]), out


@pytest.mark.parametrize("cur,new,expected", [
    (MERGED, "common\n" + "\n".join(ADDITIONS) + "\n", True),
    (PRE, "common\n" + "\n".join(ADDITIONS) + "\n", False),
    (PRE, "common\n", False),
], ids=["already-adopted", "not-yet", "no-added-lines"])
def test_item_build_records_whether_pre_already_holds_the_release_lines(classify_merge, cur, new, expected):
    item = classify_merge("common\n", cur, new)
    assert item["release_in_pre"] is expected
