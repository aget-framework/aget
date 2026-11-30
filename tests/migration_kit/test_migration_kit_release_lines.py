"""refreeze9:R2 (principal): a held MERGE item names every release line the after-run check requires, not only the pins.

G2.2 round 9's GITHUB `ci.yml` lacked 7 release lines and only one was a pin (`uses: actions/cache@v6`); the other six
were the release's pip-cache step and its `bandit` line, which r9stop:R1's pin sentence does not name. The item now
carries `release_lines`, the lines whose identities are its `release_ids`, and the MERGE line names each of them.
Shapes are test_migration_kit_release_pins.py's (template lines the template's, member lines invented)."""
import hashlib
import importlib.util
import subprocess
from collections import defaultdict
from pathlib import Path

import pytest

from test_migration_kit_launch_packet import PL, THREE_WAY_CASES, classify_merge  # noqa: F401  (fixture)
from test_migration_kit_release_pins import (BASE, CONSULT_BASE, CONSULT_PINS, CONSULT_RELEASE, GITHUB_PINS,
                                             MEMBER_CONSULT, MEMBER_GITHUB, RELEASE, SHA)

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("after_run_check", ROOT / "scripts/migration_kit/after_run_check.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

GITHUB_REQUIRED = [
    "runs-on: ubuntu-24.04", "- uses: actions/checkout@v7", "uses: actions/setup-python@v7",
    "- name: Identify runner image for pip cache", "id: image",
    'run: echo "identity=$ImageOS-$ImageVersion" >> "$GITHUB_OUTPUT"', "uses: actions/cache@v6",
    "key: ${{ runner.os }}-${{ steps.image.outputs.identity }}-pip-${{ hashFiles('requirements.txt') }}",
    "python -m pip install bandit",
]
SENTENCE = "The after-run check requires every line the release changed or added relative to the base"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def instruction(item):
    return PL.IM.meaning(item).instruction(item)


@pytest.mark.parametrize("base,member,release,required,pins", [
    pytest.param(BASE, MEMBER_GITHUB, RELEASE, GITHUB_REQUIRED, GITHUB_PINS, id="github-shape"),
    pytest.param(CONSULT_BASE, MEMBER_CONSULT, CONSULT_RELEASE, CONSULT_PINS, CONSULT_PINS, id="itconsult-shape"),
])
def test_the_merge_item_names_every_required_release_line(classify_merge, base, member, release, required, pins):
    item = classify_merge(base, member, release)
    assert (item["op"], item["kind"]) == ("hold", "authored"), item
    assert item["release_lines"] == required, item["release_lines"]
    # what the session is told is what it is judged on: the named lines are exactly the required identities
    assert {sha(x) for x in item["release_lines"]} == set(item["release_ids"])
    text = instruction(item)
    assert SENTENCE in text and f"each of these {len(required)} release line(s)" in text
    for x in required:
        assert PL.IM._code(x) in text, x
    assert "must carry each one exactly as written: " + "; ".join(f"`{p}`" for p in pins) in text   # R1 stays
    assert "Every other line of yours stays" in text and "A job or step you added keeps its own pins" in text


def test_the_non_pin_release_lines_are_named_in_the_github_shape(classify_merge):
    """Round 9's real file lacked six non-pin lines (the pip-cache step, a restore-key line, `bandit`); this synthetic
    shape has five of them (no restore-key line). R1 named none of them."""
    item = classify_merge(BASE, MEMBER_GITHUB, RELEASE)
    non_pins = [x for x in item["release_lines"] if x not in item["release_pin_lines"]]
    assert non_pins == [x for x in GITHUB_REQUIRED if x not in GITHUB_PINS] and len(non_pins) == 5
    text = instruction(item)
    assert all(PL.IM._code(x) in text for x in non_pins)


@pytest.mark.parametrize("line", [
    "uses: actions/upload-artifact@v4",            # a line the release did not change
    "name: CI", "- name: Set up Python",           # base lines the release kept
    "runs-on: macos-14",                           # the member's own lines, also pin-shaped ones in a job it added
    "- uses: actions/checkout@v5",
    "- uses: actions/upload-pages-artifact@v3",
    "uses: actions/setup-python@v5",
    "timeout-minutes: 10",
    "# This Aget keeps its CI cheap: one interpreter on push.",
])
def test_no_unchanged_or_member_line_is_named_in_the_github_shape(classify_merge, line):
    item = classify_merge(BASE, MEMBER_GITHUB, RELEASE)
    assert line not in item["release_lines"]
    assert PL.IM._code(line) not in instruction(item)


@pytest.mark.parametrize("line", [f"uses: actions/cache@{SHA} # v5", f"- uses: actions/upload-artifact@{SHA} # v6",
                                  f"- uses: actions/checkout@{SHA} # v6", "runs-on: ubuntu-latest", "- name: Cache"])
def test_the_members_own_lines_are_not_named_in_the_itconsult_shape(classify_merge, line):
    item = classify_merge(CONSULT_BASE, MEMBER_CONSULT, CONSULT_RELEASE)
    assert line not in item["release_lines"] and PL.IM._code(line) not in instruction(item)


@pytest.mark.parametrize("old,current,new,_expected", THREE_WAY_CASES)
def test_the_named_lines_are_the_required_identities_in_every_three_way_case(classify_merge, old, current, new,
                                                                             _expected):
    item = classify_merge(old, current, new)
    if "release_ids" in item:
        assert {sha(x) for x in item["release_lines"]} == set(item["release_ids"])
        assert len(item["release_lines"]) == len(set(item["release_lines"]))


def test_release_required_lines_matches_json_line_ids_in_the_json_form():
    old = b'{\n  "a": 1,\n  "b": 2\n}\n'
    new = b'{\n  "a": 1,\n  "b": 2,\n  "c": [3,\n  4]\n}\n'
    before = {ln.strip().removesuffix(",").rstrip() for ln in old.decode().splitlines()}
    lines = PL.release_required_lines(new, before, json_form=True)
    assert lines == ['"c": [3', "4]"]                                        # "b": 2 moved its comma only
    assert {sha(x) for x in lines} == set(PL.json_line_ids(new, before))
    assert PL.release_required_lines(new, {ln.strip() for ln in old.decode().splitlines()}) == ['"b": 2,', '"c": [3,',
                                                                                                "4]"]


def test_the_json_form_sentence_sets_a_trailing_comma_aside():
    item = {"path": "x.json", "op": "hold", "kind": "authored", "authored_lines": 1, "staged": "/s/x.json",
            "base": "/b/x.json", "base_sha256": "0" * 64, "release_ids_form": PL.IM.JSON_COMMA_FORM,
            "release_lines": ['"c": 3']}
    assert "exactly as written apart from its indentation and a trailing comma: `\"c\": 3`." in instruction(item)


def test_a_release_that_adds_no_line_names_none(classify_merge):
    release = BASE.replace("    - name: Upload results\n      uses: actions/upload-artifact@v4\n", "")
    item = classify_merge(BASE, MEMBER_GITHUB, release)
    assert item["release_ids"] == [] and item["release_lines"] == []
    assert SENTENCE not in instruction(item)


def test_an_item_with_no_base_names_no_required_lines():
    item = {"path": ".github/workflows/ci.yml", "op": "hold", "kind": "authored", "authored_lines": 3,
            "staged": "/s/ci.yml", "release_lines": ["id: image"]}
    text = instruction(item)
    assert "No previous release text is available" in text and SENTENCE not in text


def test_a_receiver_authored_relabel_drops_the_required_lines():
    """A MERGE item turned into a write of the receiver's own resolution carries no required lines (R3 clause 4;
    prepare_launch's relabel exclusion list, as for release_pin_lines)."""
    assert '"release_lines", "release_ids",' in Path(PL.__file__).read_text()


@pytest.mark.parametrize("s,span", [
    ("id: image", "`id: image`"),
    ("echo `date` now", "``echo `date` now``"),
    ("`a`", "`` `a` ``"),
    ("x ``y`` z", "```x ``y`` z```"),
])
def test_a_named_line_is_one_code_span_whatever_backticks_it_holds(s, span):
    assert PL.IM._code(s) == span


def _judge(tmp_path, item, merged):
    root = tmp_path / "member"
    (root / "scripts").mkdir(parents=True)
    (root / "scripts/x.py").write_text(merged)
    for a in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "merge"]):
        subprocess.run(["git", "-C", str(root), *a], check=True)
    out = defaultdict(list)
    C.judge_kept_or_merged(root, item, "authored_ids", hashlib.sha256(merged.encode()).hexdigest(), out)
    return [d for d in out["D"] if "release line(s) are missing" in d]


def test_a_merge_holding_every_named_line_is_adopted_and_one_left_out_is_not(classify_merge, tmp_path):
    """The other polarity, through the unchanged after-run check: the member's file plus every named line (any
    indentation) adopts the release; the same merge without one non-pin line (`id: image`) does not."""
    item = classify_merge(BASE, MEMBER_GITHUB, RELEASE)
    full = MEMBER_GITHUB + "".join(f"      {x}\n" for x in item["release_lines"])
    assert _judge(tmp_path / "a", item, full) == []
    short = MEMBER_GITHUB + "".join(f"      {x}\n" for x in item["release_lines"] if x != "id: image")
    assert _judge(tmp_path / "b", item, short) == [
        "scripts/x.py: merged, but 1 release line(s) are missing from the working tree — the release was not adopted",
        "scripts/x.py: merged, but 1 release line(s) are missing from the HEAD — the release was not adopted"]
    pins_only = MEMBER_GITHUB + "".join(f"      {x}\n" for x in item["release_pin_lines"])   # round 9's gap
    assert len(_judge(tmp_path / "c", item, pins_only)) == 2
