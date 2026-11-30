"""Cross-feature audit of form (b) on the integrated candidate; synthetic bytes only.

These are interaction controls, not evidence of a defect in the textual resolution.
The existing exact-version, merge and adaptation meanings remain distinct.
"""
import pytest

from test_migration_kit_after_run_check import run, resnapshot_baseline
from test_migration_kit_launch_packet import classify_merge
from test_migration_kit_receiver_adaptations import (
    C, LB, PL, RA, RR, RULE, SMALL, RETARGETED, TARGET, commit, git, item, member, planner,
)


DELIVERED_PATH = "scripts/example.py"
DELIVERED = b"# synthetic delivered version\n"
RELEASE = b"# synthetic release version\n"


def payload(monkeypatch, tmp_path, root, path, before, after=RELEASE):
    dest = root / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(before)
    git(root, "add", "--", path)
    git(root, "commit", "--allow-empty", "-qm", "synthetic payload")
    staged = tmp_path / "release.py"
    staged.write_bytes(after)
    monkeypatch.setattr(PL.L, "payload_expectations", lambda _: {path: "present"})
    monkeypatch.setattr(PL, "source_repo", lambda *args: tmp_path / "core")
    monkeypatch.setattr(PL.P, "tag_bytes", lambda *args: b"# synthetic previous release\n")
    monkeypatch.setattr(PL, "stage", lambda *args: (staged, RA.digest(after)))
    monkeypatch.setattr(PL.P, "DELIVERED_VERSIONS", {
        path: [{"sha256": RA.digest(before), "note": "synthetic delivery"}],
    })


@pytest.mark.parametrize("repair", [False, True])
@pytest.mark.parametrize("placed", [False, True])
def test_delivered_and_adaptation_have_separate_placing_and_edit_permissions(
        planner, tmp_path, monkeypatch, repair, placed):
    payload(monkeypatch, tmp_path, planner, DELIVERED_PATH, DELIVERED)
    receiver = PL.plan_receiver("member", str(planner), repair=repair)
    delivered, adaptation = receiver["items"]
    assert (delivered["op"], adaptation["op"]) == ("write-delivered", "adaptation-apply")
    if placed:
        receiver["placed_by_apply"] = True
        delivered.pop("command")
        delivered["placed_by"] = "principal apply_protected.py"
    writes = PL.write_set(receiver, repair)
    rules = PL.allowlist(receiver, repair)
    assert (DELIVERED_PATH in writes) == (not placed)
    assert TARGET in writes and f"Edit({TARGET})" in rules
    assert f"Edit({DELIVERED_PATH})" not in rules
    text = (PL.repair_prompt(receiver, "attempt", "previous") if repair else
            PL.prompt(receiver, "attempt", []))
    assert RULE["id"] in text and repr(RULE["old"]) in text and repr(RULE["new"]) in text
    assert delivered["hash_command" if placed else "command"] in text
    assert not LB.launch_refusals(receiver)
    receiver.update(write_set=writes, allowlist=rules)
    assert not LB.launch_rules_refusal(receiver, {"batch": "1-repair" if repair else "1"})
    ops = PL.apply_list({"batch": "1", "receivers": [receiver]})["agets"][0]["ops"]
    assert [op["path"] for op in ops] == ([DELIVERED_PATH] if placed else [])
    assert PL.IM.meaning(delivered).after_run == "release"
    assert PL.IM.meaning(adaptation).after_run == "adaptation"
    assert not PL.IM.meaning(adaptation).apply_writes
    assert all("release_ids" not in i and "superseded_occurrences" not in i
               for i in receiver["items"])


@pytest.mark.parametrize("repair", [False, True])
@pytest.mark.parametrize("before", [SMALL, RETARGETED, SMALL.replace(b"'run'", b'"run"')],
                         ids=["legacy", "already", "variant"])
def test_same_path_delivery_and_adaptation_is_one_held_item(
        planner, tmp_path, monkeypatch, repair, before):
    payload(monkeypatch, tmp_path, planner, TARGET, before)
    ordinary = PL.classify_path(planner, TARGET, tmp_path / "core", tmp_path / "template")
    assert ordinary["op"] == "write-delivered"
    receiver = PL.plan_receiver("member", str(planner), repair=repair,
                                merged=(TARGET,) if repair else ())
    held, = receiver["items"]
    assert held["op"] == "adaptation-held" and "conflicting ordinary payload item" in held["why"]
    assert held["pre"] == RA.digest(before) and "command" not in held
    receiver["extra_write"] = [TARGET, "tests/*"]
    assert TARGET not in PL.write_set(receiver, repair)
    assert f"Edit({TARGET})" not in PL.allowlist(receiver, repair)
    assert not PL.apply_list({"batch": "1", "receivers": [receiver]})["agets"][0]["ops"]
    assert any("conflicting ordinary payload" in reason for reason in LB.launch_refusals(receiver))
    with pytest.raises(ValueError, match="conflicting ordinary payload"):
        RA.emulate(planner, receiver)
    assert (planner / TARGET).read_bytes() == before


@pytest.mark.parametrize("defect", ["none", "delivery", "release-line", "receiver-line", "adaptation"],
                         ids=["faithful", "wrong-release-bytes", "missing-adoption", "lost-own-line", "extra-edit"])
def test_three_item_judgements_coexist_without_sharing_pin_exemptions(run, classify_merge, defect):
    go, root, tmp_path = run
    before = "uses: actions/checkout@v5\n# common anchor\n# receiver note\n"
    release = "uses: actions/checkout@v7\n# common anchor\n"
    merge = classify_merge("uses: actions/checkout@v4\n# common anchor\n", before, release)
    merge["path"] = "scripts/pins.yml"
    assert merge["superseded_occurrences"] == [0]
    assert merge["release_ids"] and not merge["release_in_pre"]
    (root / merge["path"]).write_text(before)
    (root / "tests").mkdir()
    (root / ".aget").mkdir()
    (root / ".aget/version.json").write_text('{}')
    (root / TARGET).write_bytes(SMALL)
    commit(root, merge["path"], TARGET, ".aget/version.json")
    C.main(["--aget", "a", "--root", str(root), "--snapshot", str(tmp_path / "snap.json")])
    resnapshot_baseline(tmp_path, root)
    adaptation = item(tmp_path, root)
    merged = (before if defect == "release-line" else release +
              ("" if defect == "receiver-line" else "# receiver note\n"))
    (root / merge["path"]).write_text(merged)
    (root / TARGET).write_bytes(RA.transform(SMALL, RULE) +
                               (b"# unauthorized extra edit\n" if defect == "adaptation" else b""))
    if defect == "delivery":
        (root / "scripts/x.py").write_bytes(b"# incorrect release bytes\n")
    commit(root, "scripts/x.py", merge["path"], TARGET)
    delivered = {"path": "scripts/x.py", "op": "write-delivered", "sha256": RA.digest(b"release x\n")}
    code, out = go(packet_items=[delivered, merge, adaptation],
                   extra_args=["--write-set", "scripts/*", TARGET])
    assert (code, out["verdict"]) == ((0, "PASS") if defect == "none" else (1, "FAIL")), out
    assert not out["inconclusive"], out
    if defect == "none":
        assert not out["D"] and any("1 superseded line(s)" in s for s in out["merged"])
    else:
        reason = {"delivery": "release bytes", "release-line": "release was not adopted",
                  "receiver-line": "of your own line(s) are gone", "adaptation": "exact adaptation"}[defect]
        assert any(reason in s for s in out["D"]), out


@pytest.mark.parametrize("defect", ["none", "delivery", "test-not-passed"])
def test_repair_rehearsal_checks_both_delivery_digest_and_adapted_test(tmp_path, monkeypatch, defect):
    root = member(tmp_path)
    dest = root / DELIVERED_PATH
    dest.parent.mkdir()
    dest.write_bytes(DELIVERED)
    commit(root, DELIVERED_PATH)
    adaptation = item(tmp_path, root)
    staged = tmp_path / "release.py"
    staged.write_bytes(RELEASE)
    delivered = dict(path=DELIVERED_PATH, op="write-delivered", staged=str(staged),
                     pre=RA.digest(DELIVERED), sha256=RA.digest(RELEASE))
    receiver = dict(aget="member", location=str(root), items=[delivered, adaptation],
                    head=git(root, "rev-parse", "HEAD").decode().strip())
    scratch, evidence = tmp_path / "scratch", tmp_path / "evidence"
    scratch.mkdir()
    evidence.mkdir()
    node = f"{TARGET}::{RULE['function']}"

    def suite(copy, label, *args):
        after = label.startswith("S2")
        assert (copy / DELIVERED_PATH).read_bytes() == (RELEASE if after else DELIVERED)
        assert (copy / TARGET).read_bytes() == (RA.transform(SMALL, RULE) if after else SMALL)
        if after and defect == "delivery":
            (copy / DELIVERED_PATH).write_bytes(b"# a passing suite altered the delivery\n")
        failing = label.startswith("S1")
        return dict(ran=True, failures=[node] if failing else [],
                    passed=[node] if after and defect != "test-not-passed" else [],
                    exit=int(failing), summary="synthetic suite", seconds=0)

    monkeypatch.setattr(RR, "suite", suite)
    result = RR.rehearse(receiver, receiver["head"], scratch, evidence)
    assert result["verdict"] == ("PASS" if defect == "none" else "FAIL"), result
    assert result["digest_mismatches"] == ([DELIVERED_PATH] if defect == "delivery" else [])
    assert result["adaptation_tests_missing"] == ([node] if defect == "test-not-passed" else [])
    assert result["adaptations_emulated"] == [TARGET]
    assert dest.read_bytes() == DELIVERED and (root / TARGET).read_bytes() == SMALL
