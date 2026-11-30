"""I151 and I152 (impact's decision log, 2026-10-25; G2.2 round 8, FWK-R030).

I152: the merge packet gives each merge session the previous release's template bytes as the three-way base; template
lines (boilerplate, version stamps) take the release text, member-written lines stay. I151: the merge keeps a member's
comment lines, also beside a line the release replaces (I114 covers the replaced line only).
Round 8: PROFCORE's session committed the release's `scripts/wind_down.py` whole (its three comment lines lost); GITHUB
reported "I had no v3.36.0 base for a 3-way merge"; SOCIAL kept the template's own version stamp as if it were its own.
At 66cc6462 no MERGE item carries a base and the instruction names neither the base nor comments."""
import hashlib

import pytest

from test_migration_kit_launch_packet import PL, classify_merge  # noqa: F401  (fixture)

# PROFCORE's shape (scripts/wind_down.py): a template call the member edited (timeout literal) with its own comments
# beside it; the release replaces the call. Plus a template version stamp the member never touched.
OLD = "# template v3.37.0\nresult = run(\n    cmd,\n    capture_output=True, timeout=30,\n)\n"
CUR = ("# template v3.37.0\nresult = run(\n    cmd,\n    # The health battery includes the local test gate\n"
       "    # (34.37s measured); keep a bounded budget.\n    capture_output=True, timeout=120,\n)\nmine = 1\n")
NEW = "# template v3.38.0\nresult = run_health_process(\n    cmd, timeout,\n)\n"


def instruction(item):
    return PL.IM.meaning(item).instruction(item)


def test_a_merge_item_carries_the_previous_release_as_its_base(classify_merge):
    item = classify_merge(OLD, CUR, NEW)
    assert (item["op"], item["kind"]) == ("hold", "authored")
    base = item.get("base")
    assert base and base.endswith(f"base-{PL.R.FROM_TAG}/template-x-aget/scripts/x.py"), item
    data = open(base, "rb").read()
    assert data == OLD.encode() and item["base_sha256"] == hashlib.sha256(data).hexdigest()
    assert base.startswith(str(PL.STAGE)), "the base is staged in the packet stage, so the stage seal covers it"


def test_the_merge_instruction_names_the_base_and_keeps_comments(classify_merge):
    item = classify_merge(OLD, CUR, NEW)
    text = instruction(item)
    assert item["base"] in text and "three ways" in text
    assert "takes the release's text" in text and "version stamp" in text          # I152: template lines
    assert "also where your copy dropped or edited that line" in text              # rehearsal: dropped header
    assert "`# Version:` header" in text and "workflow action pin" in text         # the two rehearsal cases
    assert "your comment lines included" in text and "beside a line the release replaces" in text   # I151
    assert "Never replace the whole file" in text                                  # round 8 PROFCORE
    assert "the release's version replaces your edit" in text                      # I114 stays as worded
    assert "Every other line of yours stays" in text
    assert "a line with no counterpart in the base" in text and "a job you added" in text   # FWK-R031: I152


def test_an_absent_previous_file_is_an_empty_base(classify_merge):
    """F-G22-19: round 8's tests/conftest.py (members from 3.36.0) and the core-sourced
    tests/test_close_authorization_guard.py read "previous release bytes unavailable" (D INCONCLUSIVE, a stop). A file
    the source repository did not have at its existing previous-release tag gets an EMPTY base: the instruction names
    it, every release line is required, every own line kept. At 66cc6462: no base, release ids unavailable."""
    item = classify_merge(None, CUR, NEW)
    assert (item["op"], item["kind"]) == ("hold", "authored"), item
    assert open(item["base"], "rb").read() == b"" and "release_ids_unavailable" not in item
    text = instruction(item)
    assert item["base"] in text and "your comment lines included" in text
    assert "The base is empty" in text and "every line of the release's copy is new to you" in text
    assert "A base line the release removed goes too" in text


def test_a_path_the_template_never_delivered_is_a_first_delivery(tmp_path, adoption):
    """F-G22-19 with the Codex Second_Opinion's BLOCKER (fwkr030_so1b): the core holding the same bytes at the previous
    release does not show the member received the file, so the base is EMPTY (every release line required), never
    the source repository's history (an equal base would read "nothing to adopt" and waive the delivery)."""
    import subprocess
    core = tmp_path / "aget"
    subprocess.run(["git", "init", "-q", str(core)], check=True)
    (core / "t.py").write_text("x = 1\n")
    for a in (["add", "t.py"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c"],
              ["tag", PL.R.FROM_TAG]):
        subprocess.run(["git", "-C", str(core), *a], check=True)
    tpl = tmp_path / "template-x-aget"
    subprocess.run(["git", "init", "-q", str(tpl)], check=True)
    assert PL.previous_release_bytes(core, tpl, "t.py", None) == (b"", core)          # not the core's x = 1
    assert PL.previous_release_bytes(core, tpl, "t.py", b"tpl\n") == (b"tpl\n", tpl)   # the template's, unchanged
    # the negative the review asked for: a member that never took the release line, unchanged, is not adopted
    release_line = hashlib.sha256(b"release first").hexdigest()
    code, out = adoption(PRE, release_ids=[release_line], base_sha256=hashlib.sha256(b"").hexdigest(),
                         sha256=hashlib.sha256(b"release first\n").hexdigest())
    assert (code, out["verdict"]) == (1, "FAIL") and any("not adopted" in x for x in out["D"]), out


def test_a_receiver_authored_relabel_drops_the_base():
    """A MERGE item turned into a write of the receiver's own resolution carries no merge base (prepare_launch's
    relabel exclusion list)."""
    src = open(PL.__file__).read()
    assert '"release_in_pre", "base",' in src and '"base_sha256", "release_ids_form")}, "write",' in src


# --- F-G22-13: a MERGE path the release does not change (release bytes == the staged base) -------------------------
# Round-8 rehearsal (FWK-R030, ITCONSULT): scripts/health_check.py and specs/AGET_PROJECT_PLAN_SPEC.md are equal in the
# v3.36.0 and v3.38.0 templates; the session left them unchanged (the correct three-way merge) and D read "unchanged from
# pre, the release was not adopted". At 66cc6462 such an item reads FAIL unchanged and INCONCLUSIVE changed.

from test_migration_kit_after_run_check import run  # noqa: E402,F401  (fixture the next one uses)
from test_migration_kit_adoption_check import PRE, adoption  # noqa: E402,F401  (fixture)

SAME = "e" * 64


def test_nothing_to_adopt_when_the_release_equals_the_base(adoption):
    code, out = adoption(PRE, release_ids=[], base_sha256=SAME, sha256=SAME)
    assert (code, out["verdict"], out["D"], out["inconclusive"]) == (0, "PASS", [], []), out
    assert any("nothing to adopt" in x for x in out["merged"]), out


def test_nothing_to_adopt_still_requires_every_own_line(adoption):
    code, out = adoption("common\n", release_ids=[], base_sha256=SAME, sha256=SAME)
    assert (code, out["verdict"]) == (1, "FAIL") and any("of your own line(s) are gone" in x for x in out["D"]), out


@pytest.mark.parametrize("fields", [{"base_sha256": "a" * 64, "sha256": "b" * 64},     # the release changed the file
                                    {"base_sha256": "", "sha256": ""},                  # no digest is no proof
                                    {}],                                                # no base (66cc6462 packets)
                         ids=["release-differs", "empty-digests", "no-base"])
def test_an_unchanged_merge_is_still_not_adopted_otherwise(adoption, fields):
    code, out = adoption(PRE, release_ids=[], **fields)
    assert (code, out["verdict"]) == (1, "FAIL"), out
    assert any("unchanged from pre" in x for x in out["D"]), out


# --- F-G22-11 and F-G22-16: two prompt sentences (FWK-R030; round 8 GITHUB, scratch rehearsal ITCONSULT) -----------

def test_the_prompt_keeps_the_full_run_last_and_searches_with_the_grep_tool():
    """F-G22-11: GITHUB ran a narrower pytest after the full run, so F's last suite-shaped call was one it does not
    judge. F-G22-16: a session searched with `git grep "a\\|b"`, which C reads as a command that may write (a
    backslash). Neither sentence is in the prompt at 66cc6462."""
    r = {"aget": "f", "head": "abc", "template": "t", "pins": {"core": "c", "t": "p"}, "items": []}
    p = PL.prompt(r, "att", [])
    step5 = next(ln for ln in p.splitlines() if ln.startswith("5. Validate."))
    assert "this full run must be your last pytest run" in step5 and "before this full run, never after it" in step5
    step1 = next(ln for ln in p.splitlines() if ln.startswith("1. Read AGENTS.md."))
    assert "Grep and Read tools, not a shell grep" in step1
