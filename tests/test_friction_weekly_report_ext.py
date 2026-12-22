"""Tests for the weekly friction decision report (V340-27), on the SG-05 fixtures.

The reviews come from the shipped `scripts/friction_review_ext.py` run on two disposable git
members (alpha, beta) with the shipped S1 hook installed: first owner baseline, a complete
week, the 2-to-1 order, a tie, the 2-to-3 order with B leading, a member whose ledger is gone,
and lost custody.
"""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"


def _load(name):
    sys.path.insert(0, str(SCRIPTS))
    try:
        spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(SCRIPTS))


rev = _load("friction_review_ext")
rep = _load("friction_weekly_report_ext")


def _git(root, *args):
    subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-c", "user.name=Fixture",
                    "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false", *args],
                   cwd=root, check=True, capture_output=True)


def _member(folder, name):
    root = folder / name
    (root / "scripts").mkdir(parents=True)
    for script in ("capture_friction.py", "friction_review_ext.py"):
        shutil.copy(SCRIPTS / script, root / "scripts" / script)
    (root / ".gitignore").write_text("sessions/\n.aget/logs/\n")
    _git(root, "init", "-q")
    _git(root, "add", "--", "scripts", ".gitignore")
    _git(root, "commit", "-qm", "Isolated test input")
    return root


def _report(root, note, event, cause=None):
    key = rev.write_capture(root, note, root.name, "2026-12-16T00:00:00Z", event)
    if cause:
        rev.triage(root, {"capture_id": key, "value_class": "avoidable", "cause": cause,
                          "mitigated": False, "within_reach": True})
    return key


@pytest.fixture(scope="module")
def reviews(tmp_path_factory):
    """The SG-05 sequence: label -> the review's own JSON, as `review` prints it."""
    folder = tmp_path_factory.mktemp("sg05")
    mp = pytest.MonkeyPatch()
    mp.setenv("AGET_FRICTION_STATE", str(folder / "state"))
    mp.delenv("AGET_FRICTION_CUSTODY", raising=False)
    alpha, beta, store = _member(folder, "alpha"), _member(folder, "beta"), folder / "custody"
    inventory = folder / "fleet.json"
    document = {"members": [{"name": "alpha", "location": "alpha"}, {"name": "beta", "location": "beta"}],
                "record": str(store), "fleet": "sg05"}
    out = {}

    def read(label, baseline=False):
        inventory.write_text(json.dumps(document))
        try:
            out[label] = json.loads(json.dumps(rev.harvest(inventory, None, baseline)))
        except (OSError, ValueError) as error:  # what main() prints when a review cannot be read
            out[label] = {"status": "UNAVAILABLE", "reason": str(error)}

    _report(alpha, "record friction: a one", "a0", "a")
    _report(alpha, "record friction: a two", "a1", "a")
    _report(beta, "record friction: b one", "b1", "b")
    pending = _report(beta, "record friction: b two", "b2")
    read("baseline", baseline=True)
    read("week1")
    read("week2")
    rev.triage(beta, {"capture_id": pending, "value_class": "avoidable", "cause": "b",
                      "mitigated": False, "within_reach": True})
    read("tied")
    _report(beta, "record friction: b three", "b3", "b")
    read("b_leads")
    ledger = beta / rev.TRIAGE
    saved = folder / "saved_ledger"
    ledger.rename(saved)
    read("missing_ledger")
    saved.rename(ledger)
    record = store / rev.RECORD_FILE
    record.rename(folder / "saved_record")
    read("custody_lost")
    (folder / "saved_record").rename(record)
    out["pending_id"] = pending
    yield out
    mp.undo()


# ---- the SG-05 ranking and coverage, as the review produced it


def test_fixture_reviews_are_the_sg05_sequence(reviews):
    """CAP-FRIC-007-02 (V340-27): fixture reviews match SG-05 (baseline INCOMPLETE, then 2 to 1, tie, 2 to 3)."""
    assert reviews["baseline"]["status"] == "INCOMPLETE"
    assert [(r["cause"], r["leverage"]) for r in reviews["week1"]["ranked"]] == [("a", 2), ("b", 1)]
    assert reviews["week1"]["status"] == "COMPLETE"
    assert [(r["cause"], r["leverage"]) for r in reviews["tied"]["ranked"]] == [("a", 2), ("b", 2)]
    assert [(r["cause"], r["leverage"]) for r in reviews["b_leads"]["ranked"]] == [("b", 3), ("a", 2)]
    assert reviews["custody_lost"]["status"] == "UNAVAILABLE"


def test_complete_review_renders_a_cause_order_with_leverage_inputs(reviews):
    """CAP-FRIC-007-03 (V340-27): complete review renders cause order, leverage inputs and pending IDs."""
    report = rep.build(reviews["week1"], "2026-12-10")
    text = rep.render(report)
    assert report["state"] == "COMPLETE"
    assert "\n## Cause order\n" in text and "provisional" not in text.lower()
    assert [(r["rank"], r["cause"]) for r in report["order"]] == [(1, "a"), (2, "b")]
    for field in ("frequency", "reach", "unmitigated_share", "within_reach", "leverage"):
        assert all(field in r for r in report["order"])
    assert "Leverage = frequency" in text
    assert "| 1 | a | 2 | 2 | 1 | 100% | 100% | avoidable 2 | alpha |" in text  # the values a reader sees
    assert "| 2 | b | 1 | 1 | 1 | 100% | 100% | avoidable 1 | beta |" in text
    assert [p["capture_id"] for p in report["pending"]] == [reviews["pending_id"]]
    assert reviews["pending_id"] in text
    assert "Members read cleanly: 2 of 2." in text


def test_tie_is_named_not_broken(reviews):
    """CAP-FRIC-007-03 (V340-27): equal leverage renders as a named tie, never a strict order."""
    report = rep.build(reviews["tied"], "2026-12-17")
    assert [(r["rank"], r["tied"]) for r in report["order"]] == [(1, True), (1, True)]
    assert "1 (tie)" in rep.render(report)


def test_leader_change_since_previous_week(reviews):
    """CAP-FRIC-007-03 (V340-27): change section names the rank, leverage, leader and pending changes."""
    first = rep.build(reviews["week1"], "2026-12-10")
    second = rep.build(reviews["b_leads"], "2026-12-17", previous=json.loads(json.dumps(first)))
    text = "\n".join(second["change"]["lines"])
    assert "Leading cause: a -> b." in text
    assert "b: rank 2 -> 1, leverage 1 -> 3." in text
    assert f"Sorted pending capture: beta {reviews['pending_id']}." in text
    assert "a: rank 1 -> 2, leverage 2 -> 2." in text  # a held its leverage; its rank moved
    assert second["change"]["previous"]["date"] == "2026-12-10"


# ---- an INCOMPLETE review never renders as a complete ranking


def _no_complete_ranking(text):
    return "\n## Cause order\n" not in text and "**INCOMPLETE REVIEW" in text \
        and "Provisional cause order (INCOMPLETE; not a complete ranking)" in text \
        and "NOT a complete ranking" in text


def test_baseline_incomplete_review_is_not_a_complete_ranking(reviews):
    """CAP-FRIC-007-07 (V340-27): the first owner baseline (INCOMPLETE by design) never renders as a complete ranking."""
    report = rep.build(reviews["baseline"], "2026-12-03")
    text = rep.render(report)
    assert report["state"] == "INCOMPLETE" and _no_complete_ranking(text)
    assert "first_review" in text  # the review's own notice is shown
    assert "provisional" in text


def test_missing_member_is_named_unavailable_and_never_a_zero(reviews):
    """CAP-FRIC-007-02 (V340-27): every UNAVAILABLE member is named; the order is provisional."""
    review = reviews["missing_ledger"]
    assert review["members"][1]["status"] == "UNAVAILABLE"
    report = rep.build(review, "2026-12-24")
    text = rep.render(report)
    assert report["state"] == "INCOMPLETE" and _no_complete_ranking(text)
    assert report["coverage"]["unavailable"] == ["beta"]
    assert "UNAVAILABLE (not read, not counted as zero): beta." in text
    assert "| beta | UNAVAILABLE |" in text
    assert "Members read cleanly: 1 of 2." in text


def test_lost_custody_renders_no_order_at_all(reviews):
    """CAP-FRIC-007-07 (V340-27): an UNAVAILABLE review (lost custody) renders no cause order."""
    report = rep.build(reviews["custody_lost"], "2026-12-31")
    text = rep.render(report)
    assert report["state"] == "UNAVAILABLE" and report["order"] == []
    assert "REVIEW UNAVAILABLE" in text and "none (review UNAVAILABLE)" in text
    assert "| Rank |" not in text and "\n## Cause order\n" not in text


@pytest.mark.parametrize("damage", [
    lambda r: r.update(status="COMPLETE", complete_members=1),                 # counts disagree
    lambda r: r.update(status="COMPLETE", issues=[{"custody_gap": "x"}]),      # a notice survives
    lambda r: r["members"][1].update(status="UNAVAILABLE"),                    # a member unread
    lambda r: r["members"][0].update(status="INCOMPLETE"),
    lambda r: r.pop("issues"),                                                 # a field is missing
    lambda r: r.pop("expected_members"),
    lambda r: r.update(expected_members=0, complete_members=0, members=[]),
    lambda r: r.update(status="SOMETHING_ELSE"),
])
def test_a_review_labelled_complete_but_not_whole_renders_incomplete(reviews, damage):
    """CAP-FRIC-007-02 (V340-27): fail closed: a COMPLETE label alone never earns a complete ranking."""
    review = json.loads(json.dumps(reviews["week1"]))
    damage(review)
    report = rep.build(review, "2026-12-10")
    assert report["state"] == "INCOMPLETE"
    assert _no_complete_ranking(rep.render(report))


def test_the_guard_is_load_bearing(reviews, monkeypatch):
    """CAP-FRIC-007-02 (V340-27): without the completeness guard the INCOMPLETE checks above fail."""
    review = reviews["missing_ledger"]
    assert _no_complete_ranking(rep.render(rep.build(review, "2026-12-24")))
    monkeypatch.setattr(rep, "classify", lambda r: rep.COMPLETE)  # remove the guard
    unguarded = rep.render(rep.build(review, "2026-12-24"))
    assert not _no_complete_ranking(unguarded)
    assert "\n## Cause order\n" in unguarded


def test_unreadable_ranked_row_is_refused_not_guessed(reviews):
    """CAP-FRIC-007-03 (V340-27): a ranked row missing a leverage input is refused."""
    review = json.loads(json.dumps(reviews["week1"]))
    del review["ranked"][0]["reach"]
    with pytest.raises(ValueError):
        rep.build(review, "2026-12-10")


# ---- change since the previous week; the first run has no previous report


def test_first_run_reads_no_previous_report(reviews):
    """CAP-FRIC-007-03 (V340-27): the change section reads 'no previous report' on a first run."""
    report = rep.build(reviews["week1"], "2026-12-10")
    assert report["change"] == {"previous": None, "lines": ["no previous report"]}
    text = rep.render(report)
    assert "## Change since the previous report\n\n- no previous report\n" in text


def test_unchanged_week_says_so(reviews):
    """CAP-FRIC-007-03 (V340-27): an unchanged week reports no change, not an empty section."""
    first = rep.build(reviews["week1"], "2026-12-10")
    second = rep.build(reviews["week2"], "2026-12-17", previous=json.loads(json.dumps(first)))
    assert second["change"]["lines"] == ["No change in the cause order, pending IDs, historical rows or coverage since the previous report."]


def test_comparison_with_an_incomplete_week_carries_a_caution(reviews):
    """CAP-FRIC-007-03 (V340-27): a change read against an INCOMPLETE week is cautioned."""
    first = rep.build(reviews["baseline"], "2026-12-03")
    second = rep.build(reviews["week1"], "2026-12-10", previous=json.loads(json.dumps(first)))
    text = "\n".join(second["change"]["lines"])
    assert "Review state: INCOMPLETE -> COMPLETE." in text and "Caution:" in text


def test_previous_report_must_be_a_sidecar_and_earlier(reviews):
    """CAP-FRIC-007-03 (V340-27): a foreign file or a same-day previous report is refused."""
    first = rep.build(reviews["week1"], "2026-12-10")
    with pytest.raises(ValueError):
        rep.build(reviews["week1"], "2026-12-17", previous={"format": "other"})
    with pytest.raises(ValueError):
        rep.build(reviews["week1"], "2026-12-10", previous=json.loads(json.dumps(first)))
    with pytest.raises(ValueError):
        rep.build(reviews["week1"], "10 December 2026")


# ---- the dated choice line, the draft label and the command line


def test_choice_line_is_dated_and_bound_to_the_report(reviews):
    """CAP-FRIC-007-03 (V340-27): a dated choice line for the Principal to type beside each report."""
    for label, state in (("week1", "COMPLETE"), ("missing_ledger", "INCOMPLETE"), ("custody_lost", "UNAVAILABLE")):
        report = rep.build(reviews[label], "2026-12-10")
        line = [x for x in rep.render(report).splitlines() if x.startswith("`Choice")][0]
        assert f"report 2026-12-10 · id {report['report_id']} · state {state}" in line
        assert "date: ________" in line and "cause acted on: ________" in line


def test_draft_flag_reaches_the_report(reviews, tmp_path):
    """CAP-FRIC-007-03 (V340-27): the command's own --draft labels the written report."""
    review = tmp_path / "review.json"
    review.write_text(json.dumps(reviews["week1"]))
    assert rep.main(["render", str(review), "--date", "2026-12-10", "--draft", "--out-dir", str(tmp_path)]) == 0
    assert (tmp_path / "weekly_friction_report_2026-12-10.md").read_text().startswith("# DRAFT · Weekly")


def test_draft_label(reviews):
    """CAP-FRIC-007-03 (V340-27): --draft labels the report DRAFT in the title."""
    assert rep.render(rep.build(reviews["week1"], "2026-12-10", draft=True)).startswith("# DRAFT · Weekly")
    assert rep.render(rep.build(reviews["week1"], "2026-12-10")).startswith("# Weekly")
    noted = rep.render(rep.build(reviews["week1"], "2026-12-10", draft=True, note="fixture input"))
    assert "> Note: fixture input" in noted


def test_cli_writes_report_and_sidecar_and_chains_weeks(reviews, tmp_path):
    """CAP-FRIC-007-03 (V340-27): render writes the .md and .json; the sidecar feeds next week."""
    one, two = tmp_path / "w1.json", tmp_path / "w2.json"
    one.write_text(json.dumps(reviews["week1"]))
    two.write_text(json.dumps(reviews["b_leads"]))
    out = tmp_path / "out"
    assert rep.main(["render", str(one), "--date", "2026-12-10", "--out-dir", str(out)]) == 0
    assert rep.main(["render", str(two), "--date", "2026-12-17", "--out-dir", str(out), "--previous",
                     str(out / "weekly_friction_report_2026-12-10.json")]) == 0
    assert "Leading cause: a -> b." in (out / "weekly_friction_report_2026-12-17.md").read_text()
    bad = tmp_path / "bad.json"
    bad.write_text("not json")
    assert rep.main(["render", str(bad), "--date", "2026-12-17", "--out-dir", str(out)]) == 2
    incomplete = tmp_path / "inc.json"
    incomplete.write_text(json.dumps(reviews["missing_ledger"]))
    assert rep.main(["render", str(incomplete), "--date", "2026-12-24", "--out-dir", str(out)]) == 1


# ---- what an owner's own file or an odd review must not do


def _run(tmp_path, review, *extra, date="2026-12-10"):
    source = tmp_path / "review.json"
    source.write_text(json.dumps(review))
    return rep.main(["render", str(source), "--date", date, "--out-dir", str(tmp_path / "out"), *extra])


def test_pending_captures_stay_listed_until_sorted(reviews):
    """CAP-FRIC-007-08 (V340-27): the unsorted capture is listed by ID in each week, and leaves once it is sorted."""
    for label, listed in (("baseline", True), ("week1", True), ("week2", True), ("tied", False)):
        text = rep.render(rep.build(reviews[label], "2026-12-10"))
        section = text.split("## Pending capture IDs", 1)[1].split("\n## ", 1)[0]
        assert (reviews["pending_id"] in section) is listed, label


def test_unresolved_historical_rows_are_listed_by_member(reviews):
    """CAP-FRIC-007-03 (V340-27): rows from before the capture file are named, counted in the change, never ranked."""
    first = rep.build(reviews["week1"], "2026-12-10")
    review = json.loads(json.dumps(reviews["week2"]))
    review["members"][1]["issues"] = [{"source": "ledger", "unlinked": "row-3-abc"}, {"hook": "not_wired"}]
    review["members"][1]["status"], review["status"], review["complete_members"] = "INCOMPLETE", "INCOMPLETE", 1
    report = rep.build(review, "2026-12-17", previous=json.loads(json.dumps(first)))
    text = rep.render(report)
    assert report["history"] == [{"member": "beta", "row": "row-3-abc"}]
    section = text.split("## Unresolved historical rows", 1)[1].split("\n## ", 1)[0]
    assert "- beta: `row-3-abc`" in section
    assert "1 unresolved historical row(s), listed below" in text and "not_wired" in text
    assert "New historical row: beta row-3-abc." in report["change"]["lines"]
    assert [r["cause"] for r in report["order"]] == [r["cause"] for r in first["order"]]


def test_a_report_with_a_typed_choice_is_not_overwritten(reviews, tmp_path, capsys):
    """CAP-FRIC-007-03 (V340-27): the same input twice is fine; an edited report of that date is kept and refused."""
    assert _run(tmp_path, reviews["week1"]) == 0
    assert _run(tmp_path, reviews["week1"]) == 0
    report = tmp_path / "out" / "weekly_friction_report_2026-12-10.md"
    typed = report.read_text().replace("cause acted on: ________", "cause acted on: a")
    report.write_text(typed)
    assert _run(tmp_path, reviews["week1"]) == 2  # the same input: only the typed choice differs
    assert report.read_text() == typed
    sidecar = (tmp_path / "out" / "weekly_friction_report_2026-12-10.json").read_text()
    assert _run(tmp_path, reviews["b_leads"]) == 2
    assert "may hold a typed choice" in capsys.readouterr().err
    assert report.read_text() == typed
    assert (tmp_path / "out" / "weekly_friction_report_2026-12-10.json").read_text() == sidecar


@pytest.mark.parametrize("damage", [
    lambda r: r["ranked"][0].update(leverage="high"),
    lambda r: r["ranked"][0].update(reach=None),
    lambda r: r["ranked"].append("a"),
    lambda r: r["members"][0].update(events=["not an event"]),
    lambda r: r["members"][0].update(issues=3),
])
def test_an_oddly_shaped_review_is_unavailable_not_a_crash(reviews, tmp_path, capsys, damage):
    """CAP-FRIC-007-02 (V340-27): exit code 1 means an INCOMPLETE report was written, so a shape error returns 2."""
    review = json.loads(json.dumps(reviews["week1"]))
    damage(review)
    assert _run(tmp_path, review) == 2
    assert capsys.readouterr().err.startswith("UNAVAILABLE: ") and not (tmp_path / "out").exists()


def test_an_incomplete_sidecar_is_refused(reviews, tmp_path, capsys):
    """CAP-FRIC-007-03 (V340-27): a previous report that lacks a section is named, not compared as empty."""
    previous = rep.build(reviews["week1"], "2026-12-10")
    del previous["pending"]
    path = tmp_path / "previous.json"
    path.write_text(json.dumps(previous))
    assert _run(tmp_path, reviews["week2"], "--previous", str(path), date="2026-12-17") == 2
    assert "previous report lacks pending" in capsys.readouterr().err


def test_a_cause_cannot_break_the_table(reviews):
    """CAP-FRIC-007-03 (V340-27): a cause with a column mark or a line break stays in its own cell."""
    review = json.loads(json.dumps(reviews["week1"]))
    review["ranked"][0]["cause"] = "a | b\n## Cause order"
    row = next(ln for ln in rep.render(rep.build(review, "2026-12-10")).splitlines() if ln.startswith("| 1 |"))
    assert row.count("|") == 10 and "a / b ## Cause order" in row


# ---- what a report may say about evidence it does not have


def _again(report):
    return json.loads(json.dumps(report))


def test_an_open_item_of_an_unread_member_is_status_unknown_not_sorted(reviews):
    """CAP-FRIC-007-03 (V340-27): losing a member's ledger never reads as its pending capture being sorted."""
    first = rep.build(reviews["week1"], "2026-12-10")
    second = rep.build(reviews["missing_ledger"], "2026-12-17", previous=_again(first))
    text = rep.render(second)
    assert second["unknown"] == [{"member": "beta", "id": reviews["pending_id"], "kind": "pending capture"}]
    assert f"`{reviews['pending_id']}` (listed earlier; not seen in this review, status unknown)" in text
    assert "Status unknown: 1 earlier open item(s) of beta, not seen in this review and not shown as sorted." in text
    assert "Sorted" not in text
    third = rep.build(reviews["missing_ledger"], "2026-12-24", previous=_again(second))
    assert third["unknown"] == second["unknown"]  # it stays listed for as long as the member stays unread
    assert not any(line.startswith("Status unknown") for line in third["change"]["lines"])
    fourth = rep.build(reviews["b_leads"], "2026-12-31", previous=_again(third))
    assert f"Sorted pending capture: beta {reviews['pending_id']}." in fourth["change"]["lines"]
    assert fourth["unknown"] == []


def test_an_unavailable_review_keeps_every_open_item_as_unknown(reviews):
    """CAP-FRIC-007-08 (V340-27): with no readable review, earlier items stay listed and no order is compared."""
    first = rep.build(reviews["week1"], "2026-12-10")
    second = rep.build(reviews["custody_lost"], "2026-12-17", previous=_again(first))
    assert [u["id"] for u in second["unknown"]] == [reviews["pending_id"]]
    lines = second["change"]["lines"]
    assert "Cause order not compared: this review UNAVAILABLE." in lines
    assert not any("no longer in the order" in line or "Sorted" in line for line in lines)


def _with_rows(review, *rows):
    changed = _again(review)
    changed["status"] = "INCOMPLETE" if rows else changed["status"]
    changed["complete_members"] = 1 if rows else changed["complete_members"]
    member = next(m for m in changed["members"] if m["member"] == "beta")
    member.update(status="INCOMPLETE", issues=[{"source": "ledger", "unlinked": r} for r in rows])
    return changed


def test_a_different_historical_row_at_the_same_count_is_a_change(reviews):
    """CAP-FRIC-007-03 (V340-27): the change section compares row identities, not how many there are."""
    first = rep.build(_with_rows(reviews["week1"], "row-1"), "2026-12-10")
    second = rep.build(_with_rows(reviews["week1"], "row-2"), "2026-12-17", previous=_again(first))
    lines = second["change"]["lines"]
    assert "New historical row: beta row-2." in lines
    assert [u["id"] for u in second["unknown"]] == ["row-1"]  # beta did not read COMPLETE: nothing shows it was settled
    third = rep.build(reviews["b_leads"], "2026-12-24", previous=_again(second))
    assert "Sorted historical row: beta row-1." in third["change"]["lines"] and third["unknown"] == []
    assert not any(line.startswith("No change") for line in lines)


def test_worse_coverage_under_the_same_state_is_a_change(reviews):
    """CAP-FRIC-007-08 (V340-27): a second member losing its clean read is named while the state stays INCOMPLETE."""
    first = rep.build(_with_rows(reviews["week1"], "row-1"), "2026-12-10")
    worse = _with_rows(reviews["week1"], "row-1")
    worse["complete_members"] = 0
    alpha = next(m for m in worse["members"] if m["member"] == "alpha")
    alpha.update(status="INCOMPLETE", issues=["capture hook not wired"])
    second = rep.build(worse, "2026-12-17", previous=_again(first))
    assert "Coverage: alpha COMPLETE -> INCOMPLETE." in second["change"]["lines"]
    assert not any(line.startswith("No change") for line in second["change"]["lines"])
    assert "capture hook not wired" in rep.render(second)


def test_a_missing_event_list_is_never_no_pending_captures(reviews):
    """CAP-FRIC-007-08 (V340-27): a member without its event list makes the report INCOMPLETE and says so."""
    review = _again(reviews["week1"])
    del next(m for m in review["members"] if m["member"] == "beta")["events"]
    report = rep.build(review, "2026-12-10")
    assert report["state"] == "INCOMPLETE" and report["coverage"]["unavailable"] == ["beta"]
    assert "the review gives no event list for this member" in rep.render(report)
    later = rep.build(review, "2026-12-17", previous=_again(rep.build(reviews["week1"], "2026-12-10")))
    assert [u["id"] for u in later["unknown"]] == [reviews["pending_id"]]  # still open, not sorted
    assert not any(line.startswith("Sorted") for line in later["change"]["lines"])


@pytest.mark.parametrize("field, value", [("leverage", float("inf")), ("frequency", float("nan")), ("leverage", 9)])
def test_a_leverage_that_does_not_follow_from_its_inputs_is_refused(reviews, field, value):
    """CAP-FRIC-007-02 (V340-27): a ranking value must be finite, and leverage must be the product it claims."""
    review = _again(reviews["week1"])
    review["ranked"][0][field] = value
    with pytest.raises(ValueError):
        rep.build(review, "2026-12-10")


def test_true_is_not_a_member_count(reviews):
    """CAP-FRIC-007-08 (V340-27): counts that are not integers never earn COMPLETE."""
    review = _again(reviews["week1"])
    review.update(complete_members=True, expected_members=True)
    assert rep.build(review, "2026-12-10")["state"] == "INCOMPLETE"


def test_a_previous_report_that_holds_null_is_refused(reviews, tmp_path):
    """CAP-FRIC-007-03 (V340-27): a named previous report that is not one is an error, not `no previous report`."""
    review, previous = tmp_path / "review.json", tmp_path / "previous.json"
    review.write_text(json.dumps(reviews["week1"]))
    previous.write_text("null")
    out = tmp_path / "out"
    assert rep.main(["render", str(review), "--date", "2026-12-10", "--previous", str(previous),
                     "--out-dir", str(out)]) == 2
    assert not out.exists()


def test_a_failed_write_leaves_nothing_behind(reviews, tmp_path):
    """CAP-FRIC-007-03 (V340-27): exit 2 means nothing written, also when only the second file cannot be made."""
    out = tmp_path / "out"
    out.mkdir()
    (out / "weekly_friction_report_2026-12-10.json").symlink_to(tmp_path / "nowhere" / "x.json")
    assert _run(tmp_path, reviews["week1"]) == 2
    assert not (out / "weekly_friction_report_2026-12-10.md").exists()


def test_a_report_that_appears_during_the_run_is_kept(reviews, tmp_path, monkeypatch):
    """CAP-FRIC-007-03 (V340-27): a file made between the check and the write is never overwritten."""
    report = tmp_path / "out" / "weekly_friction_report_2026-12-10.md"
    real = Path.exists

    def exists(self, **kw):
        if self == report and not real(self):
            self.write_text("a choice typed just now")
            return False
        return real(self, **kw)

    monkeypatch.setattr(Path, "exists", exists)
    assert _run(tmp_path, reviews["week1"]) == 2
    assert report.read_text() == "a choice typed just now"


def test_a_small_share_is_not_shown_as_zero(reviews):
    """CAP-FRIC-007-02 (V340-27): 1 in 201 reads as less than one percent, not as none."""
    assert (rep._pct(1 / 201), rep._pct(0), rep._pct(0.5), rep._pct(1)) == ("<1%", "0%", "50%", "100%")


def test_a_historical_row_that_is_also_pending_keeps_both_entries(reviews):
    """CAP-FRIC-007-03 (V340-27): when its member is lost, an unsorted old row stays in both sections."""
    review = _with_rows(reviews["week1"], reviews["pending_id"])
    first = rep.build(review, "2026-12-10")
    second = rep.build(reviews["missing_ledger"], "2026-12-17", previous=_again(first))
    assert [u["kind"] for u in second["unknown"]] == ["historical row", "pending capture"]
    assert rep.render(second).count("(listed earlier; not seen in this review, status unknown)") == 2


def test_a_choice_typed_into_a_page_made_by_another_run_survives_a_failure(reviews, tmp_path, monkeypatch):
    """CAP-FRIC-007-03 (V340-27): the page is created last, so no failure of this run can remove a typed page."""
    out = tmp_path / "out"
    page = out / "weekly_friction_report_2026-12-10.md"
    real, seen = open, []

    def opened(path, mode="r", *a, **kw):
        if mode == "x":
            seen.append(Path(path).suffix)
            if Path(path) == page:
                page.write_text("cause acted on: a")  # another run got there first
        return real(path, mode, *a, **kw)

    monkeypatch.setattr(rep, "open", opened, raising=False)
    assert _run(tmp_path, reviews["week1"]) == 2
    assert seen == [".json", ".md"] and page.read_text() == "cause acted on: a"
    assert [p.name for p in out.iterdir()] == [page.name]


def test_an_item_that_a_partly_read_member_no_longer_shows_stays_listed(reviews):
    """CAP-FRIC-007-08 (V340-27): an INCOMPLETE member settles only the items whose own event says `sorted`."""
    first = rep.build(reviews["week1"], "2026-12-10")
    gone = _with_rows(reviews["week1"], "row-9")
    beta = next(m for m in gone["members"] if m["member"] == "beta")
    kept = [e for e in beta["events"] if e["capture_id"] != reviews["pending_id"]]
    settled = [{**e, "status": "sorted"} if e["capture_id"] == reviews["pending_id"] else e for e in beta["events"]]
    beta["events"] = kept
    lost = rep.build(gone, "2026-12-17", previous=_again(first))
    assert [u["id"] for u in lost["unknown"]] == [reviews["pending_id"]]
    beta["events"] = settled
    done = rep.build(gone, "2026-12-24", previous=_again(lost))
    assert done["unknown"] == [] and f"Sorted pending capture: beta {reviews['pending_id']}." in done["change"]["lines"]


def test_a_failure_after_the_page_was_edited_keeps_the_page(reviews, tmp_path, monkeypatch):
    """CAP-FRIC-007-03 (V340-27): cleaning up removes only what this run wrote."""
    page = tmp_path / "out" / "weekly_friction_report_2026-12-10.md"

    class Failing:
        def __init__(self, handle):
            self.handle = handle

        def __enter__(self):
            return self.handle

        def __exit__(self, *a):
            self.handle.close()
            if Path(self.handle.name) == page:
                page.write_text(page.read_text() + "cause acted on: a\n")
                raise OSError("disk error")

    real = open
    monkeypatch.setattr(rep, "open", lambda *a, **kw: Failing(real(*a, **kw)), raising=False)
    assert _run(tmp_path, reviews["week1"]) == 2
    assert page.read_text().endswith("cause acted on: a\n")
    assert not page.with_suffix(".json").exists()
