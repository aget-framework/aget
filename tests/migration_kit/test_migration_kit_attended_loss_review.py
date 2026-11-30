"""FWK-R034: independent loss oracles; class hints never authorize a loss."""
import base64
import hashlib
import subprocess

import pytest

from test_migration_kit_after_run_check import C, run  # noqa: F401
from test_migration_kit_i114_supersession import classify_at, PL  # noqa: F401


def digest(data):
    return hashlib.sha256(data).hexdigest()


def evidence(before, base=b"", release=b"release addition\n"):
    # Construct the wire shape independently of the producer under test.
    return {"schema": "attended-loss-review/v1", "preimage_b64": base64.b64encode(before).decode(),
            "base_b64": base64.b64encode(base).decode(), "release_b64": base64.b64encode(release).decode()}


def judge(tmp_path, before, head, working=None, path="scripts/x.py", base=b"", release=b"release addition\n",
          mutate=None):
    root = tmp_path / "member"
    root.mkdir()
    f = root / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(head)
    for args in (("init", "-q"), ("add", path),
                 ("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "synthetic merge")):
        subprocess.run(["git", "-C", str(root), *args], check=True)
    if working is not None:
        f.write_bytes(working)
    item = {"path": path, "op": "merged", "kind": "authored", "authored_lines": 1,
            "pre": digest(before), "sha256": digest(release), "base_sha256": digest(base),
            "authored_ids": [digest(before.splitlines()[0].strip())], "superseded_occurrences": [0],
            "release_ids": [digest(b"release addition")], "loss_review": evidence(before, base, release)}
    if mutate:
        mutate(item)
    out = {"D": [], "merged": [], "inconclusive": []}
    C.judge_kept_or_merged(root, item, "authored_ids", digest(f.read_bytes()), out, loss_context={
        "aget": "synthetic-member", "attempt": "FWK-R034-test", "packet_sha256": digest(b"synthetic packet")})
    return out


def lost_texts(out):
    return [r["text"] for report in out.get("lost_member_lines", []) for r in report["lines"]]


def test_prepare_hold_mode_keeps_pin_and_captures_preimage(classify_at, monkeypatch):
    monkeypatch.setattr(PL, "ATTENDED_LOSS_REVIEW", True, raising=False)
    before = "uses: actions/checkout@v5\n# own note\n"
    item = classify_at(".github/workflows/ci.yml", "uses: actions/checkout@v4\n", [before],
                       "uses: actions/checkout@v7\n")
    assert item["superseded_occurrences"] == []
    assert item.get("loss_review") == evidence(before.encode(), b"uses: actions/checkout@v4\n",
                                               b"uses: actions/checkout@v7\n")


def test_hold_mode_never_calls_the_three_waiver_routes(classify_at, monkeypatch):
    monkeypatch.setattr(PL, "ATTENDED_LOSS_REVIEW", True, raising=False)
    def forbidden(*args, **kwargs):
        pytest.fail("an automatic waiver was consulted")
    for name in ("superseded_occurrences", "release_superseded_occurrences", "delivered_positions"):
        monkeypatch.setattr(PL, name, forbidden)
    item = classify_at("scripts/wind_down.py", "def f():\n    emit(1)\n",
                       ["def f():\n    emit(7)\n    # own note\n"], "def f():\n    emit(2)\n",
                       delivered=["def f():\n    emit(7)\n"])
    assert digest(b"emit(7)") in item["authored_ids"]
    assert item["superseded_occurrences"] == [] and item["loss_review_required"] is True


@pytest.mark.parametrize("line,path,expected", [
    (b'  "version": "1.0.0",\n', ".aget/identity.json", "template-owned-stamp"),
    (b"      - uses: actions/checkout@v5\n", ".github/workflows/ci.yml", "template-owned-pin"),
    (b"        uses: actions/checkout@feature/topic\n", ".github/workflows/ci.yml", "template-owned-pin"),
    (b"timeout = 60\n", "scripts/x.py", "general-own-edit"),
    (b"# measured latency: 4.2 seconds\n", "scripts/x.py", "general-own-edit"),
    (b"# IP version 4 probe target: 10.20.31.40\n", "scripts/x.py", "general-own-edit"),
    (b'        "uses": actions/checkout@v5\n', ".github/workflows/ci.yml", "unknown"),
    (b"      - {uses: actions/checkout@v5}\n", ".github/workflows/ci.yml", "unknown"),
    (b"version = 9.0.0\n", "scripts/x.py", "unknown"),
    (b"**Version**: 9.0.0\n", "governance/CHARTER.md", "unknown"),
])
def test_every_class_is_reported_and_blocked(tmp_path, line, path, expected):
    # Classes are hints only: even a definite-looking pin is NEVER silently exempt.
    base = b'{\n  "version": "0.0.0",\n  "x": 1\n}\n' if path.endswith(".json") else b"base\n"
    release = b'{\n  "version": "2.0.0",\n  "x": 1\n}\n' if path.endswith(".json") else b"release addition\n"
    if path.startswith(".github/workflows/"):
        base, release = b"- uses: actions/checkout@v4\n", b"- uses: actions/checkout@v7\n"
    before = b'{\n' + line + b'  "x": 1\n}\n' if path.endswith(".json") else line
    after = release
    out = judge(tmp_path, before, after, path=path, base=base, release=release)
    rows = [r for report in out.get("lost_member_lines", []) for r in report["lines"]]
    assert line.decode().rstrip("\n") in lost_texts(out)
    row = next(r for r in rows if r["text"] == line.decode().rstrip("\n"))
    assert row["class"] == expected
    assert any("per-line accept required" in x for x in out["D"])
    assert row["decision"] == "pending"


def test_nested_json_version_is_unknown_and_not_lost_from_report(tmp_path):
    before = b'{\n  "addon": {\n    "version": "9.0.0"\n  }\n}\n'
    out = judge(tmp_path, before, b"release addition\n", path=".aget/identity.json")
    row = next(r for report in out.get("lost_member_lines", []) for r in report["lines"]
               if "version" in r["text"])
    assert row["class"] == "unknown"


@pytest.mark.parametrize("before,after,lost", [
    (b"timeout = 60\nlegacy_limit = 20\n", b"timeout = 90\nrelease addition\n", ["timeout = 60", "legacy_limit = 20"]),
    (b"def f():\n    emit(0)\n    emit(7)\n", b"def f():\n    emit(0)\nrelease addition\n", ["    emit(7)"]),
    (b"def f():\n    if enabled:\n        emit(0)\n    if enabled:\n        emit(7)\n        emit(8)\n",
     b"def f():\n    if enabled:\n        emit(0)\nrelease addition\n",
     ["    if enabled:", "        emit(7)", "        emit(8)"]),
    (b"same\nsame\n", b"same\nrelease addition\n", ["same"]),
    (b"# own note\n\nx = 1\n", b"x = 1\nrelease addition\n", ["# own note", ""]),
    (b"  own\r\n", b"  own\nrelease addition\n", ["  own\r"]),
])
def test_loss_occurrence_oracles(tmp_path, before, after, lost):
    out = judge(tmp_path, before, after)
    assert lost_texts(out) == lost
    assert len(out["lost_member_lines"][0]["lines"]) == len(lost)


def test_head_and_working_tree_losses_are_independent(tmp_path):
    out = judge(tmp_path, b"own A\nown B\n", b"own A\nrelease addition\n", b"own B\nrelease addition\n")
    rows = {r["text"]: r["missing_from"] for p in out.get("lost_member_lines", []) for r in p["lines"]}
    assert rows == {"own A": ["working tree"], "own B": ["HEAD"]}


def test_report_binds_all_bytes_and_head(tmp_path):
    out = judge(tmp_path, b"own\n", b"release addition\n")
    report = out.get("lost_member_lines", [None])[0]
    assert report and len(report["report_sha256"]) == 64 and len(report["head_commit"]) == 40
    assert report["pre_sha256"] == digest(b"own\n")
    assert report["working_sha256"] == report["head_blob_sha256"] == digest(b"release addition\n")
    assert report["lines"][0]["bytes_b64"] == base64.b64encode(b"own\n").decode()
    assert report["lines"][0]["pre_line"] == 1
    assert report["principal_lines"] == [
        f"G2.2 ACCEPT-LOSS {report['report_sha256']} {report['lines'][0]['line_id']}"]


@pytest.mark.parametrize("mutate", [
    lambda i: i["loss_review"].update(preimage_b64="!invalid!"),
    lambda i: i.update(pre="0" * 64),
    lambda i: i.update(sha256="0" * 64),
    lambda i: i["loss_review"].update(schema="future"),
    lambda i: i.update(loss_review=None),
    lambda i: (i.pop("loss_review"), i.update(loss_review_required=True)),
])
def test_invalid_evidence_cannot_pass(tmp_path, mutate):
    out = judge(tmp_path, b"own\n", b"release addition\n", mutate=mutate)
    assert any("loss review" in x for x in out["inconclusive"]), out


def test_no_loss_does_not_invent_review(tmp_path):
    out = judge(tmp_path, b"own\n", b"own\nrelease addition\n")
    assert lost_texts(out) == []
    assert not any("per-line accept required" in x for x in out["D"])


def test_known_absence_reports_every_preimage_line(tmp_path):
    out = judge(tmp_path, b"own A\nown B\n", b"")
    assert lost_texts(out) == ["own A", "own B"]


def test_unreadable_working_tree_is_not_treated_as_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(C.PF, "read_entry", lambda *a: ("unreachable", "read error"))
    out = judge(tmp_path, b"own A\n", b"release addition\n")
    assert any("loss review working tree unreadable" in x for x in out["inconclusive"])
    assert out.get("lost_member_lines", []) == []


def test_class_and_receiver_supplied_acceptance_cannot_suppress_a_loss(tmp_path):
    out = judge(tmp_path, b"own A\n", b"release addition\n", mutate=lambda i: i.update(
        accepted_losses=["*"], principal_accept=True, superseded_occurrences=[0]))
    assert lost_texts(out) == ["own A"]
    assert any("per-line accept required" in x for x in out["D"])


@pytest.mark.parametrize("label", ["template-owned-stamp", "template-owned-pin", "general-own-edit", "unknown"])
def test_changing_advisory_class_never_changes_gate(tmp_path, monkeypatch, label):
    monkeypatch.setattr(C.LLR, "_hint", lambda *a: (label, "synthetic advisory hint"))
    out = judge(tmp_path, b"own A\n", b"release addition\n")
    assert lost_texts(out) == ["own A"]
    assert any("per-line accept required" in x for x in out["D"])


def test_full_after_run_producer_keeps_report_and_fail_verdict(run):
    go, root, tmp = run
    before, release = b"own note\n", b"release x\n"
    item = {"path": "scripts/x.py", "op": "merged", "kind": "authored", "authored_lines": 1,
            "staged": "synthetic", "pre": digest(before), "sha256": digest(release),
            "base_sha256": digest(b""), "authored_ids": [digest(b"own note")],
            "superseded_occurrences": [0], "release_ids": [digest(b"release x")],
            "loss_review_required": True, "loss_review": evidence(before, b"", release)}
    code, out = go(packet_items=[item])
    assert code == 1 and out["verdict"] == "FAIL"
    assert lost_texts(out) == ["own note"]
    report = out["lost_member_lines"][0]
    assert report["binding"] == {"aget": "a", "attempt": "att-1", "packet_sha256": digest((tmp / "packet.json").read_bytes())}


def test_unattributed_keep_has_no_loss_review_marker(classify_at, monkeypatch):
    monkeypatch.setattr(PL, "ATTENDED_LOSS_REVIEW", True, raising=False)
    item = classify_at("scripts/x.py", "x = 1\n", ["  x = 1\n"], "x = 2\n")
    assert item["kind"] == "unattributed"
    assert "loss_review_required" not in item and "loss_review" not in item


def test_unavailable_base_refuses_attended_preparation(classify_at, monkeypatch):
    monkeypatch.setattr(PL, "ATTENDED_LOSS_REVIEW", True, raising=False)
    monkeypatch.setattr(PL, "previous_release_bytes", lambda *a: (None, None))
    with pytest.raises(PL.TemplateUnmet, match="attended loss review.*base"):
        classify_at("scripts/x.py", "x = 1\n", ["x = 9\n"], "x = 2\n")


def test_first_delivery_captures_verified_empty_base(classify_at, monkeypatch):
    monkeypatch.setattr(PL, "ATTENDED_LOSS_REVIEW", True, raising=False)
    item = classify_at("scripts/x.py", None, ["own\n"], "new\n")
    assert item["base_sha256"] == digest(b"")
    assert item["loss_review"] == evidence(b"own\n", b"", b"new\n")


def test_loss_diagnostic_has_structured_reference_without_legacy_duplicate(tmp_path):
    out = judge(tmp_path, b"own A\n", b"release addition\n", mutate=lambda i: i.update(superseded_occurrences=[]))
    refs = out.get("D_loss_review", [])
    assert len(refs) == 1
    ref = refs[0]
    assert out["D"][ref["D_index"]] == ref["message"]
    assert ref["line_ids"] == [out["lost_member_lines"][0]["lines"][0]["line_id"]]
    assert not any("of your own line(s) are gone" in x for x in out["D"])


def _attended_item():
    before, release = b"own note\n", b"release x\n"
    return {"path": "scripts/x.py", "op": "merged", "kind": "authored", "authored_lines": 1,
            "staged": "synthetic", "pre": digest(before), "sha256": digest(release),
            "base_sha256": digest(b""), "authored_ids": [digest(b"own note")],
            "superseded_occurrences": [], "release_ids": [digest(b"release x")],
            "loss_review_required": True, "loss_review": evidence(before, b"", release)}


def test_non_loss_release_failure_remains_separate(run):
    go, root, tmp = run
    item = _attended_item()
    item["release_ids"] = [digest(b"missing release line")]
    code, out = go(packet_items=[item])
    assert code == 1 and out["D_non_loss"]
    assert all("release line(s) are missing" in x for x in out["D_non_loss"])
    assert len(out["D_loss_review"]) == 1


@pytest.mark.parametrize("where", ["working tree", "HEAD", "both"])
def test_full_producer_actual_absence_is_a_reported_loss(run, where):
    go, root, tmp = run
    path = root / "scripts/x.py"
    if where in ("HEAD", "both"):
        path.unlink()
        subprocess.run(["git", "-C", str(root), "add", "scripts/x.py"], check=True)
        subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "-qm", "synthetic absence"], check=True)
        if where == "HEAD":
            path.write_bytes(b"release x\n")
    elif where == "working tree":
        path.unlink()
    code, out = go(packet_items=[_attended_item()])
    assert code == 1 and lost_texts(out) == ["own note"]
    report = out["lost_member_lines"][0]
    assert (report["working_sha256"] == "absent") == (where in ("working tree", "both"))
    assert (report["head_blob_sha256"] == "absent") == (where in ("HEAD", "both"))


def test_failed_head_inspection_is_not_absence(tmp_path, monkeypatch):
    def failed(*args, **kwargs):
        raise C.CI.InspectionFailed("synthetic unreadable HEAD")
    monkeypatch.setattr(C.CI, "git_blob_at", failed)
    out = judge(tmp_path, b"own\n", b"release addition\n")
    assert out["inconclusive"] and not out.get("lost_member_lines")


def test_report_rejects_invalid_head_before_creating_digest():
    before, release = b"own\n", b"release addition\n"
    item = {"path": "x", "pre": digest(before), "base_sha256": digest(b""), "sha256": digest(release),
            "loss_review": evidence(before, b"", release)}
    with pytest.raises(ValueError, match="HEAD"):
        C.LLR.report(item, release, release, root="synthetic", head_commit="bad",
                     context={"aget": "a", "attempt": "t", "packet_sha256": "1" * 64})


def test_context_and_snapshots_are_inspectable(tmp_path):
    out = judge(tmp_path, b"before\nown\nafter\n", b"before\nafter\nrelease addition\n")
    report = out["lost_member_lines"][0]
    row = report["lines"][0]
    assert [x["text"] for x in row["pre_context"]] == ["before", "own", "after"]
    assert base64.b64decode(report["inspection"]["preimage_b64"]) == b"before\nown\nafter\n"


@pytest.mark.parametrize("path,before,expected", [
    ("scripts/x.py", b"# collector version 4 review note\n", "general-own-edit"),
    (".github/workflows/ci.yml", b"- uses: member/added@v5\n", "general-own-edit"),
    (".aget/identity.json", b'{\n  "custom": 17\n}\n', "general-own-edit"),
])
def test_hints_use_general_evidence_not_review_literal_prefixes(tmp_path, path, before, expected):
    out = judge(tmp_path, before, b"release addition\n", path=path)
    row = next(r for p in out["lost_member_lines"] for r in p["lines"] if r["text"] not in ("{", "}"))
    assert row["class"] == expected
