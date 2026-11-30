"""Accepted-loss pass-to-proceed route for push_batch.py and record_authority.py (REQ-V338-003, REQ-V338-035).

Verifies that:
- `result_binding.SUCCESS["after_run_verdict"]` remains `frozenset({"PASS"})` and `after_run_check.json["verdict"]`
  remains `"FAIL"` (rawKit is never rewritten to `"PASS"`).
- `record_authority.py --accept-loss AGET --loss-line ...` records per-line `G2.2 ACCEPT-LOSS <report_sha256> <line_id>`
  receipts into `<evidence>/<aget>/accepted_loss_receipts.jsonl` only when `after_run_check.json` is current, loss-only
  eligible, and each line is found strictly `typed` as a standalone whole prompt in `--session`.
- `push_batch.gate()` re-verifies every receipt at push time (K1), checks canonical `report_sha256` recomputation,
  100% coverage of all reported lost lines, zero non-loss D items, zero A/B/C/E/F/G/inconclusive items, and keeps
  every downstream push gate check (receiver receipt terminal, clean tree, fast-forward, untracked writes, B8a).
"""
import copy
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "scripts" / "migration_kit"
sys.path.insert(0, str(KIT))


def load(name):
    spec = importlib.util.spec_from_file_location(name, KIT / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RBND = load("result_binding")
BA = load("batch_authority")
RA = load("record_authority")
PB = load("push_batch")
LLR = load("lost_line_review")

AGET = "sample-member-aget"
SID = "ab12cd34"
ATTEMPT = "3.38-r1"
SESSION_START = {
    "type": "user",
    "timestamp": "2026-11-11T10:00:00+00:00",
    "promptSource": "typed",
    "message": {"content": "session start"},
}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _git(cwd: Path, *args: str) -> str:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
    }
    p = subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True, env=env)
    return p.stdout.strip()


def _write_current(step: str, path: Path, doc: dict, *, aget: str = AGET, binding: dict | None = None) -> dict:
    rid = RBND.start_run(step, path, aget=aget, recorded_by="invoker")
    raw = RBND.write_result(step, path, doc, rid, binding=binding)
    return json.loads(raw)


def _write_transcript(tmp_path: Path, entries: list[dict], *, sid: str = SID) -> Path:
    proj = tmp_path / "projects"
    proj.mkdir(exist_ok=True)
    (proj / f"{sid}-session.jsonl").write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")
    return proj


def _typed_entries(*lines: str) -> list[dict]:
    out = [SESSION_START]
    for i, ln in enumerate(lines, 1):
        out.append({
            "type": "user",
            "timestamp": f"2026-11-11T10:0{i}:00+00:00",
            "promptSource": "typed",
            "message": {"content": ln},
        })
    return out


def _build_world(tmp_path: Path, *, terminal: str = "ACCEPTED", loss_mode: bool = True, sac_verdict: str = "PASS"):
    tmp_path.mkdir(parents=True, exist_ok=True)
    bare = tmp_path / "origin.git"
    bare.mkdir()
    _git(bare, "init", "--bare", "-b", "main")

    repo = tmp_path / AGET
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    _git(repo, "remote", "add", "origin", str(bare))

    base_bytes = b"# Agent Config\nalpha\n"
    before_bytes = b"# Agent Config\n# member note 1\n# member note 2\nalpha\n"
    release_bytes = b"# Agent Config\nrelease_v338\nalpha\nbeta\n"
    merged_clean = b"# Agent Config\nrelease_v338\n# keep clean\nalpha\nbeta\n"
    merged_lossy = release_bytes  # drops only `# member note 1` and `# member note 2`

    (repo / "AGENTS.md").write_bytes(before_bytes)
    (repo / "CLEAN.md").write_bytes(b"# Agent Config\n# keep clean\nalpha\n")
    _git(repo, "add", "AGENTS.md", "CLEAN.md")
    _git(repo, "commit", "-m", "pre-migration")
    pre_head = _git(repo, "rev-parse", "HEAD")
    _git(repo, "push", "origin", "main")

    # Receiver migration commit
    post_agents = merged_lossy if loss_mode else (b"# Agent Config\nrelease_v338\n# member note 1\n# member note 2\nalpha\nbeta\n")
    (repo / "AGENTS.md").write_bytes(post_agents)
    (repo / "CLEAN.md").write_bytes(merged_clean)
    receipt_rel = f"docs/V335_RECEIVER_RECEIPT_{AGET}.md"
    (repo / "docs").mkdir()
    (repo / receipt_rel).write_text(
        f"# Receipt\n\n## Attempt {ATTEMPT}\nChecked migration.\nTerminal: {terminal}\n",
        encoding="utf-8",
    )
    _git(repo, "add", "AGENTS.md", "CLEAN.md", receipt_rel)
    _git(repo, "commit", "-m", "migrate to v3.38.0")
    head_after = _git(repo, "rev-parse", "HEAD")

    item_lossy = {
        "path": "AGENTS.md",
        "op": "merge",
        "pre": _sha(before_bytes),
        "base_sha256": _sha(base_bytes),
        "sha256": _sha(release_bytes),
        "loss_review": LLR.capture(before_bytes, base_bytes, release_bytes),
    }
    item_clean = {
        "path": "CLEAN.md",
        "op": "merge",
        "pre": _sha(b"# Agent Config\n# keep clean\nalpha\n"),
        "base_sha256": _sha(base_bytes),
        "sha256": _sha(release_bytes),
        "loss_review": LLR.capture(b"# Agent Config\n# keep clean\nalpha\n", base_bytes, release_bytes),
    }

    settings_path = tmp_path / "settings.json"
    settings_path.write_text("{}", encoding="utf-8")
    recv = {
        "aget": AGET,
        "location": str(repo),
        "head": pre_head,
        "branch": "main",
        "attempt": ATTEMPT,
        "receipt_path": receipt_rel,
        "push_url": [str(bare)],
        "pre_dirty": [],
        "settings": {"path": str(settings_path)},
        "items": [
            {"path": "AGENTS.md", "op": "hold", "kind": "authored", "authored_lines": 2},
            {"path": "CLEAN.md", "op": "hold", "kind": "authored", "authored_lines": 1},
        ],
    }
    packet = {"batch": "4", "receivers": [recv]}
    packet_path = tmp_path / "packet.json"
    packet_bytes = (json.dumps(packet, indent=2) + "\n").encode("utf-8")
    packet_path.write_bytes(packet_bytes)
    packet_sha = _sha(packet_bytes)

    ev_root = tmp_path / "evidence"
    ev = ev_root / AGET
    ev.mkdir(parents=True)
    session_uuid = "11111111-2222-3333-4444-555555555555"
    (ev / "launch_record.json").write_text(
        json.dumps({"aget": AGET, "session_id": session_uuid, "head_after": head_after}, indent=2) + "\n",
        encoding="utf-8",
    )

    out = {"aget": AGET, "route": "restricted-hooks", "A": [], "B": [], "C": [], "D": [],
           "E": [], "F": [], "G": [], "inconclusive": [], "recorded": []}
    ctx = {"aget": AGET, "attempt": ATTEMPT, "packet_sha256": packet_sha}
    LLR.judge(repo, item_clean, merged_clean, "file", merged_clean, out, head_after, ctx)
    LLR.judge(repo, item_lossy, post_agents, "file", post_agents, out, head_after, ctx)
    loss_indices = {
        r["D_index"] for r in out.get("D_loss_review", [])
        if 0 <= r["D_index"] < len(out["D"]) and out["D"][r["D_index"]] == r["message"]
    }
    out["D_non_loss"] = [v for k, v in enumerate(out["D"]) if k not in loss_indices]
    failed = out["A"] or out["B"] or out["C"] or out["D"] or out["E"] or out["F"] or out["G"]
    out["verdict"] = "FAIL" if failed else ("INCONCLUSIVE" if out["inconclusive"] else "PASS")

    arc = _write_current(
        "after_run_check",
        ev / "after_run_check.json",
        out,
        binding={"aget": AGET, "session_id": session_uuid, "subject": head_after},
    )
    _write_current(
        "suite_at_commit",
        ev / "suite_at_commit.json",
        {"aget": AGET, "sha": head_after, "tree_check": "enforced", "verdict": sac_verdict,
         "failures": [] if sac_verdict == "PASS" else ["tests/test_x.py::test_fail"], "failures_complete": True},
    )
    apply_receipt = tmp_path / "apply_receipt.json"
    _write_current(
        "apply_protected",
        apply_receipt,
        {"batch": "4", "mode": "apply", "agets": [{"aget": AGET, "location": str(repo), "result": "APPLIED", "files": []}]},
        aget=None,
    )
    records = tmp_path / "records.json"
    records.write_text("{}", encoding="utf-8")

    principal_lines = []
    for rep in arc.get("lost_member_lines", []):
        principal_lines.extend(rep.get("principal_lines", []))

    return {
        "recv": recv,
        "packet_path": packet_path,
        "packet_sha": packet_sha,
        "ev_root": ev_root,
        "ev": ev,
        "arc": arc,
        "head_after": head_after,
        "session_uuid": session_uuid,
        "apply_receipt": apply_receipt,
        "records": records,
        "principal_lines": principal_lines,
    }


def test_clean_pass_proceeds_with_pass_mode_and_leaves_success_table_unchanged(tmp_path):
    assert RBND.SUCCESS["after_run_verdict"] == frozenset({"PASS"})
    w = _build_world(tmp_path, loss_mode=False)
    assert w["arc"]["verdict"] == "PASS"
    g, why = PB.gate(w["recv"], w["ev_root"], receipt_files=[], packet_sha256=w["packet_sha"])
    assert why == "" and g is not None
    assert g["after_run_verdict"] == "PASS"
    assert g["proceed_pass"] == "PASS"
    assert g["accepted_loss_count"] == 0


def test_loss_only_fail_without_receipts_refuses_with_exact_verdict_reason(tmp_path):
    w = _build_world(tmp_path, loss_mode=True)
    assert w["arc"]["verdict"] == "FAIL"
    assert len(w["principal_lines"]) == 2
    g, why = PB.gate(w["recv"], w["ev_root"], receipt_files=[], packet_sha256=w["packet_sha"])
    assert g is None and why == "after-run check FAIL"


def test_recorder_and_gate_allow_100_percent_typed_accepted_losses_while_raw_verdict_stays_fail(tmp_path, monkeypatch, capsys):
    w = _build_world(tmp_path, loss_mode=True)
    l1, l2 = w["principal_lines"]
    proj = _write_transcript(tmp_path, _typed_entries(l1, l2))

    # Record line 1 and line 2 across two separate invocations to verify locked JSONL append + duplicate guard
    assert RA.main(
        ["--session", SID, "--evidence", str(w["ev_root"]), "--accept-loss", AGET, "--loss-line", l1],
        records=w["records"],
        projects_dir=proj,
    ) == 0
    # Partial coverage (1 of 2 lines) MUST still refuse at push gate
    g_half, why_half = PB.gate(
        w["recv"], w["ev_root"], receipt_files=[], projects_dir=proj, packet_sha256=w["packet_sha"]
    )
    assert g_half is None and "1 of 2 lost line(s) lack an accept-loss receipt" in why_half

    # Duplicate recording of line 1 MUST refuse without modifying the ledger
    before_ledger = (w["ev"] / "accepted_loss_receipts.jsonl").read_text(encoding="utf-8")
    assert RA.main(
        ["--session", SID, "--evidence", str(w["ev_root"]), "--accept-loss", AGET, "--loss-line", l1],
        records=w["records"],
        projects_dir=proj,
    ) == 1
    assert (w["ev"] / "accepted_loss_receipts.jsonl").read_text(encoding="utf-8") == before_ledger

    # Record line 2 -> now 2 of 2 lines are accepted
    assert RA.main(
        ["--session", SID, "--evidence", str(w["ev_root"]), "--accept-loss", AGET, "--loss-line", l2],
        records=w["records"],
        projects_dir=proj,
    ) == 0
    assert w["records"].read_text(encoding="utf-8") == "{}"

    # Raw after_run_check.json MUST still say FAIL
    raw_after = json.loads((w["ev"] / "after_run_check.json").read_text(encoding="utf-8"))
    assert raw_after["verdict"] == "FAIL"

    g, why = PB.gate(
        w["recv"], w["ev_root"], receipt_files=[], projects_dir=proj, packet_sha256=w["packet_sha"]
    )
    assert why == "" and g is not None
    assert g["after_run_verdict"] == "FAIL"
    assert g["proceed_pass"] == "ACCEPTED_LOSS_PASS"
    assert g["accepted_loss_count"] == 2

    # Dry-run CLI (`push_batch.main` without --push) also passes through `WOULD PUSH` via AGET_MIGRATION_PROJECTS_DIR
    monkeypatch.setenv("AGET_MIGRATION_PROJECTS_DIR", str(proj))
    capsys.readouterr()
    rc = PB.main([
        "--packet", str(w["packet_path"]),
        "--evidence", str(w["ev_root"]),
        "--apply-receipt", str(w["apply_receipt"]),
    ])
    cli_out = capsys.readouterr().out
    assert rc == 0
    assert "WOULD PUSH" in cli_out and "NOT PUSHED" not in cli_out


def test_restore_prefix_wildcard_and_wrong_digest_lines_refuse(tmp_path):
    w = _build_world(tmp_path, loss_mode=True)
    l1, _ = w["principal_lines"]
    _, _, rep_sha, lid = l1.split()
    bad_candidates = [
        f"G2.2 RESTORE {rep_sha} {lid}",
        f"GO supervisor - {l1}",
        f"G2.2 ACCEPT-LOSS {rep_sha[:12]} {lid}",
        f"G2.2 ACCEPT-LOSS {rep_sha.upper()} {lid}",
        f"G2.2 ACCEPT-LOSS {rep_sha} all",
        f"G2.2 ACCEPT-LOSS {'0' * 64} {lid}",
    ]
    proj = _write_transcript(tmp_path, _typed_entries(*bad_candidates))
    for cand in bad_candidates:
        rc = RA.main(
            ["--session", SID, "--evidence", str(w["ev_root"]), "--accept-loss", AGET, "--loss-line", cand],
            records=w["records"],
            projects_dir=proj,
        )
        assert rc == 1, cand
    assert not (w["ev"] / "accepted_loss_receipts.jsonl").exists()


@pytest.mark.parametrize("bad_mode", [
    "suggestion_accepted",
    "launch_first_prompt",
    "queued_mid_turn",
    "surrounding_words",
    "equal_timestamp_tie",
    "revoked_in_newer_prompt",
    "hand_forged_without_transcript_match",
])
def test_transcript_provenance_controls_refuse_at_recorder_and_push_gate(tmp_path, bad_mode):
    w = _build_world(tmp_path, loss_mode=True)
    l1, l2 = w["principal_lines"]

    if bad_mode == "suggestion_accepted":
        entries = [
            SESSION_START,
            {"type": "user", "timestamp": "2026-11-11T10:01:00+00:00", "promptSource": "suggestion_accepted",
             "message": {"content": l1}},
            {"type": "user", "timestamp": "2026-11-11T10:02:00+00:00", "promptSource": "typed",
             "message": {"content": l2}},
        ]
    elif bad_mode == "launch_first_prompt":
        entries = [
            {"type": "user", "timestamp": "2026-11-11T10:01:00+00:00", "promptSource": "typed",
             "turnPosition": {"promptIndex": 1}, "message": {"content": l1}},
            {"type": "user", "timestamp": "2026-11-11T10:02:00+00:00", "promptSource": "typed",
             "turnPosition": {"promptIndex": 2}, "message": {"content": l2}},
        ]
    elif bad_mode == "queued_mid_turn":
        entries = [
            SESSION_START,
            {"type": "attachment", "timestamp": "2026-11-11T10:01:00+00:00",
             "attachment": {"type": "queued_command", "origin": {"kind": "human"}, "prompt": l1}},
            {"type": "user", "timestamp": "2026-11-11T10:02:00+00:00", "promptSource": "typed",
             "message": {"content": l2}},
        ]
    elif bad_mode == "surrounding_words":
        entries = _typed_entries(f"{l1} approved", l2)
    elif bad_mode == "equal_timestamp_tie":
        entries = [
            SESSION_START,
            {"type": "user", "timestamp": "2026-11-11T10:01:00+00:00", "promptSource": "typed",
             "message": {"content": l1}},
            {"type": "user", "timestamp": "2026-11-11T10:01:00+00:00", "promptSource": "suggestion_accepted",
             "message": {"content": l1}},
            {"type": "user", "timestamp": "2026-11-11T10:02:00+00:00", "promptSource": "typed",
             "message": {"content": l2}},
        ]
    elif bad_mode == "revoked_in_newer_prompt":
        entries = _typed_entries(l1, l2, f"do not apply {l1}")
    else:
        entries = _typed_entries(l2)

    proj = _write_transcript(tmp_path, entries)

    # Recorder refuses line 1
    assert RA.main(
        ["--session", SID, "--evidence", str(w["ev_root"]), "--accept-loss", AGET, "--loss-line", l1, "--loss-line", l2],
        records=w["records"],
        projects_dir=proj,
    ) == 1

    # Even if an operator hand-writes accepted_loss_receipts.jsonl, push_batch.gate() re-verifies (K1) and refuses!
    rows = []
    for ln in (l1, l2):
        _, _, rep_sha, lid = ln.split()
        rows.append({
            "aget": AGET,
            "report_sha256": rep_sha,
            "line_id": lid,
            "decision": "accept-loss",
            "line": ln,
            "session": SID,
            "source": "hand-forged",
        })
    (w["ev"] / "accepted_loss_receipts.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n",
        encoding="utf-8",
    )
    g, why = PB.gate(
        w["recv"], w["ev_root"], receipt_files=[], projects_dir=proj, packet_sha256=w["packet_sha"]
    )
    assert g is None and why.startswith("after-run check FAIL ("), why


@pytest.mark.parametrize("tamper", [
    "d_non_loss",
    "unindexed_d_item",
    "bucket_A",
    "bucket_B",
    "bucket_C",
    "bucket_E",
    "bucket_F",
    "bucket_G",
    "inconclusive",
    "verdict_inconclusive",
    "canonical_report_hash_tamper",
    "wrong_report_aget",
    "wrong_report_head",
    "wrong_report_packet_sha",
])
def test_non_loss_inconclusive_and_tampered_verdict_controls_refuse(tmp_path, tamper):
    w = _build_world(tmp_path, loss_mode=True)
    l1, l2 = w["principal_lines"]
    proj = _write_transcript(tmp_path, _typed_entries(l1, l2))
    assert RA.main(
        ["--session", SID, "--evidence", str(w["ev_root"]), "--accept-loss", AGET, "--loss-line", l1, "--loss-line", l2],
        records=w["records"],
        projects_dir=proj,
    ) == 0

    mutated = copy.deepcopy(w["arc"])
    binding = mutated.pop("binding")
    binding.pop("run_id", None)

    if tamper == "d_non_loss":
        mutated["D"].append("AGENTS.md: release bytes not adopted")
        mutated["D_non_loss"] = ["AGENTS.md: release bytes not adopted"]
    elif tamper == "unindexed_d_item":
        # Even if D_non_loss was forged empty, recomputing the D partition catches the extra D item!
        mutated["D"].append("AGENTS.md: release bytes not adopted")
        mutated["D_non_loss"] = []
    elif tamper.startswith("bucket_"):
        mutated[tamper.split("_")[1]] = ["unexpected finding"]
    elif tamper == "inconclusive":
        mutated["inconclusive"] = ["settings watch gap"]
    elif tamper == "verdict_inconclusive":
        mutated["verdict"] = "INCONCLUSIVE"
    elif tamper == "canonical_report_hash_tamper":
        mutated["lost_member_lines"][1]["limit"] = "tampered after report_sha256"
    elif tamper == "wrong_report_aget":
        mutated["lost_member_lines"][1]["binding"]["aget"] = "other-member-aget"
        mutated["lost_member_lines"][1]["report_sha256"] = RBND.canonical_loss_report_sha256(
            mutated["lost_member_lines"][1]
        )
        mutated["D_loss_review"][0]["report_sha256"] = mutated["lost_member_lines"][1]["report_sha256"]
    elif tamper == "wrong_report_head":
        mutated["lost_member_lines"][1]["head_commit"] = "f" * 40
        mutated["lost_member_lines"][1]["report_sha256"] = RBND.canonical_loss_report_sha256(
            mutated["lost_member_lines"][1]
        )
        mutated["D_loss_review"][0]["report_sha256"] = mutated["lost_member_lines"][1]["report_sha256"]
    elif tamper == "wrong_report_packet_sha":
        mutated["lost_member_lines"][1]["binding"]["packet_sha256"] = "e" * 64
        mutated["lost_member_lines"][1]["report_sha256"] = RBND.canonical_loss_report_sha256(
            mutated["lost_member_lines"][1]
        )
        mutated["D_loss_review"][0]["report_sha256"] = mutated["lost_member_lines"][1]["report_sha256"]

    _write_current("after_run_check", w["ev"] / "after_run_check.json", mutated, binding=binding)
    g, why = PB.gate(
        w["recv"], w["ev_root"], receipt_files=[], projects_dir=proj, packet_sha256=w["packet_sha"]
    )
    assert g is None, (tamper, why)


def test_downstream_receipt_terminal_and_b8a_checks_still_govern_accepted_loss_runs(tmp_path):
    w_rej = _build_world(tmp_path / "rej", terminal="REJECTED", loss_mode=True)
    proj_rej = _write_transcript(tmp_path / "rej", _typed_entries(*w_rej["principal_lines"]))
    assert RA.main(
        ["--session", SID, "--evidence", str(w_rej["ev_root"]), "--accept-loss", AGET,
         "--loss-line", w_rej["principal_lines"][0], "--loss-line", w_rej["principal_lines"][1]],
        records=w_rej["records"],
        projects_dir=proj_rej,
    ) == 0
    g_rej, why_rej = PB.gate(
        w_rej["recv"], w_rej["ev_root"], receipt_files=[], projects_dir=proj_rej, packet_sha256=w_rej["packet_sha"]
    )
    assert g_rej is None and "REJECTED" in why_rej

    w_b8 = _build_world(tmp_path / "b8", terminal="ACCEPTED", loss_mode=True, sac_verdict="FAIL")
    proj_b8 = _write_transcript(tmp_path / "b8", _typed_entries(*w_b8["principal_lines"]))
    assert RA.main(
        ["--session", SID, "--evidence", str(w_b8["ev_root"]), "--accept-loss", AGET,
         "--loss-line", w_b8["principal_lines"][0], "--loss-line", w_b8["principal_lines"][1]],
        records=w_b8["records"],
        projects_dir=proj_b8,
    ) == 0
    g_b8, why_b8 = PB.gate(
        w_b8["recv"], w_b8["ev_root"], receipt_files=[], projects_dir=proj_b8, packet_sha256=w_b8["packet_sha"]
    )
    assert g_b8 is None and why_b8.startswith("B8a FAIL")


def test_truncated_or_blank_ledger_refuses_fail_closed(tmp_path):
    w = _build_world(tmp_path, loss_mode=True)
    l1, l2 = w["principal_lines"]
    proj = _write_transcript(tmp_path, _typed_entries(l1, l2))
    assert RA.main(
        ["--session", SID, "--evidence", str(w["ev_root"]), "--accept-loss", AGET, "--loss-line", l1, "--loss-line", l2],
        records=w["records"],
        projects_dir=proj,
    ) == 0
    ledger = w["ev"] / "accepted_loss_receipts.jsonl"
    good = ledger.read_text(encoding="utf-8")

    ledger.write_text(good.rstrip("\n"), encoding="utf-8")
    g, why = PB.gate(w["recv"], w["ev_root"], receipt_files=[], projects_dir=proj, packet_sha256=w["packet_sha"])
    assert g is None and "missing trailing newline" in why

    ledger.write_text("\n" + good, encoding="utf-8")
    g2, why2 = PB.gate(w["recv"], w["ev_root"], receipt_files=[], projects_dir=proj, packet_sha256=w["packet_sha"])
    assert g2 is None and "blank row" in why2


def test_duplicate_identical_lost_lines_require_both_distinct_line_id_receipts(tmp_path):
    """Two identical physical pre-image lines lost in the same file produce distinct line_ids (pre_line 2 vs 3)
    and require two separate G2.2 ACCEPT-LOSS receipts."""
    dup_dir = tmp_path / "dup"
    w = _build_world(dup_dir, loss_mode=True)
    repo = Path(w["recv"]["location"])
    base_b = b"# Agent Config\nalpha\n"
    before_b = b"# Agent Config\n# identical member note\n# identical member note\nalpha\n"
    release_b = b"# Agent Config\nrelease_v338\nalpha\n"
    item_dup = {
        "path": "AGENTS.md",
        "op": "merge",
        "pre": _sha(before_b),
        "base_sha256": _sha(base_b),
        "sha256": _sha(release_b),
        "loss_review": LLR.capture(before_b, base_b, release_b),
    }
    out = {"aget": AGET, "route": "restricted-hooks", "A": [], "B": [], "C": [], "D": [],
           "E": [], "F": [], "G": [], "inconclusive": [], "recorded": []}
    ctx = {"aget": AGET, "attempt": ATTEMPT, "packet_sha256": w["packet_sha"]}
    LLR.judge(repo, item_dup, release_b, "file", release_b, out, w["head_after"], ctx)
    out["D_non_loss"] = []
    out["verdict"] = "FAIL"
    arc = _write_current(
        "after_run_check",
        w["ev"] / "after_run_check.json",
        out,
        binding={"aget": AGET, "session_id": w["session_uuid"], "subject": w["head_after"]},
    )
    plines = arc["lost_member_lines"][0]["principal_lines"]
    assert len(plines) == 2 and plines[0] != plines[1]
    proj = _write_transcript(dup_dir, _typed_entries(plines[0], plines[1]))
    assert RA.main(
        ["--session", SID, "--evidence", str(w["ev_root"]), "--accept-loss", AGET, "--loss-line", plines[0]],
        records=w["records"],
        projects_dir=proj,
    ) == 0
    g1, why1 = PB.gate(w["recv"], w["ev_root"], receipt_files=[], projects_dir=proj, packet_sha256=w["packet_sha"])
    assert g1 is None and "1 of 2 lost line(s) lack an accept-loss receipt" in why1
    assert RA.main(
        ["--session", SID, "--evidence", str(w["ev_root"]), "--accept-loss", AGET, "--loss-line", plines[1]],
        records=w["records"],
        projects_dir=proj,
    ) == 0
    g2, why2 = PB.gate(w["recv"], w["ev_root"], receipt_files=[], projects_dir=proj, packet_sha256=w["packet_sha"])
    assert why2 == "" and g2 is not None and g2["accepted_loss_count"] == 2
