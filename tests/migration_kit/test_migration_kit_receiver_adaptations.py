"""A3 form (b): exact receiver edits, sealed evidence, permissions and committed results.

All receiver examples are small synthetic fixtures authored for these tests. Expected post-images are
synthetic too; line-ending copies are generated in memory. No live members or copied planner are needed.
"""
import importlib.util
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest
from _kit_report import requires_monitoring

from test_migration_kit_after_run_check import run, resnapshot_baseline

KIT = Path(__file__).resolve().parents[2] / "scripts/migration_kit"
DATA = Path(__file__).parent / "fixtures/receiver_adaptations"
sys.path.insert(0, str(KIT))


def load(name, folder=KIT):
    spec = importlib.util.spec_from_file_location(name, folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RA = load("receiver_adaptations")
PL = load("prepare_launch")
LB = load("launch_batch")
RB = load("rehearse_batch2")
RR = load("rehearse_repair")
C = load("after_run_check")
RULE = RA.load_rules("v3.38.0")[0]
TARGET = RULE["path"]
OLD, NEW = RULE["old"].encode(), RULE["new"].encode()
MEMBER_A = "member_a_test_wave_repairs.py"
MEMBER_B = "member_b_test_wave_repairs.py"
SMALL = (DATA / MEMBER_A).read_bytes()
RETARGETED = (DATA / "member_a_retargeted.py").read_bytes()


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), "-c", "user.name=a3", "-c", "user.email=a3@test", *args],
                          capture_output=True, check=True).stdout


def commit(root, *paths):
    git(root, "add", "--", *paths)
    git(root, "commit", "-qm", "fixture")


def member(tmp_path, data=SMALL):
    root = tmp_path / "member"
    (root / "tests").mkdir(parents=True)
    (root / ".aget").mkdir()
    (root / ".aget/version.json").write_text('{"aget_version":"3.37.0"}\n')
    if data is not None:
        (root / TARGET).write_bytes(data)
    git(root, "init", "-q")
    commit(root, ".aget", "tests")
    return root


def item(tmp_path, root, **kwargs):
    stage = tmp_path / "stage"
    stage.mkdir(exist_ok=True)
    return RA.plan("member", root, RULE, stage, **kwargs)


@pytest.mark.parametrize("fixture", [MEMBER_A, MEMBER_B])
def test_synthetic_receivers_equal_expected_postimage(tmp_path, fixture):
    before = (DATA / fixture).read_bytes()
    expected = RETARGETED
    if fixture == MEMBER_B:
        expected = expected.replace(b'LABEL = "base"', b'LABEL = "local"')
        expected = expected.replace(b"return LABEL\n", b"return LABEL.upper()\n")
    root = member(tmp_path, before)
    assert RA.classify(root, RULE)["state"] == "apply"
    assert before.splitlines().count(OLD) == expected.splitlines().count(NEW) == 1
    assert RA.transform(before, RULE) == expected
    assert RA.classify_bytes(expected, RULE)[0] == "already"
    extra = b"# receiver's unrelated change\n" + before + b"\n# local notes\n"
    assert RA.classify_bytes(extra, RULE)[0] == "apply"
    assert RA.transform(extra, RULE) == b"# receiver's unrelated change\n" + expected + b"\n# local notes\n"


@pytest.mark.parametrize("before,state", [
    (None, "absent"), (b"def test_other():\n    pass\n", "absent"),
    (RETARGETED, "already"),
    ((DATA / "two_old_lines.py").read_bytes(), "variant"),
    (SMALL + SMALL.replace(RULE["function"].encode(), b"test_other"), "variant"),
    (SMALL + SMALL.replace(OLD, NEW).replace(RULE["function"].encode(), b"test_other"), "variant"),
    ((DATA / "variant_quoting.py").read_bytes(), "variant"),
    ((DATA / "variant_callable.py").read_bytes(), "variant"),
    (SMALL.replace(b"setattr(wd.subprocess,", b"setattr(\n        wd.subprocess,"), "variant"),
    (SMALL.replace(RULE["function"].encode(), b"test_other"), "variant"),
    ((DATA / "variant_multiple_stubs.py").read_bytes(), "variant"),
])
def test_classification_is_conservative(before, state):
    assert RA.classify_bytes(before, RULE)[0] == state
    if state != "apply":
        with pytest.raises(ValueError):
            RA.transform(before, RULE)


def test_exact_text_in_a_string_does_not_authorize_edit():
    assert RA.classify_bytes(b"x = '''\n" + SMALL + b"'''\n", RULE)[0] == "variant"


@pytest.mark.parametrize("ending", [b"\n", b"\r\n", b"\r"])
def test_transform_preserves_every_terminator_and_eof(ending):
    before = SMALL.replace(b"\n", ending).rstrip(b"\r\n")
    expected = RETARGETED.replace(b"\n", ending).rstrip(b"\r\n")
    assert RA.transform(before, RULE) == expected


@pytest.mark.parametrize("kind", ["link", "directory", "parent-link", "hard-link", "unreadable"])
def test_unsafe_paths(tmp_path, monkeypatch, kind):
    root = member(tmp_path)
    target = root / TARGET
    if kind == "parent-link":
        target.parent.rename(root / "real-tests")
        target.parent.symlink_to(root / "real-tests", target_is_directory=True)
    elif kind == "hard-link":
        os.link(target, root / "second-name")
    elif kind == "unreadable":
        def denied(*args):
            raise PermissionError("unreadable fixture")
        monkeypatch.setattr(RA.PF, "read_entry", denied)
    else:
        target.unlink()
        target.symlink_to(root / ".aget/version.json") if kind == "link" else target.mkdir()
    assert RA.classify(root, RULE)["state"] == "unsafe"


@pytest.fixture
def planner(tmp_path, monkeypatch):
    root = member(tmp_path)
    stage = tmp_path / "stage"
    stage.mkdir()
    monkeypatch.setattr(PL.R, "TO_TAG", "v3.38.0")
    monkeypatch.setattr(PL, "STAGE", stage)
    monkeypatch.setattr(PL.L, "usable_template", lambda *args: ("template-test", "fixture"))
    monkeypatch.setattr(PL.L.W.V, "framework_root", lambda: str(tmp_path))
    monkeypatch.setattr(PL.L, "payload_expectations", lambda tpl: {})
    monkeypatch.setattr(PL, "closure", lambda *args: {})
    monkeypatch.setattr(PL, "pin", lambda repo: "c" * 40)
    return root


@pytest.mark.parametrize("state", ["apply", "absent", "already", "variant"])
@pytest.mark.parametrize("repair", [False, True])
def test_planner_permissions_and_exact_prompt(planner, state, repair):
    target = planner / TARGET
    if state == "absent":
        target.unlink()
    elif state == "already":
        target.write_bytes(SMALL.replace(OLD, NEW))
    elif state == "variant":
        target.write_bytes(SMALL.replace(b"'run'", b'"run"'))
    if state != "apply":
        git(planner, "add", "-A")
        git(planner, "commit", "-qm", "state")
    r = PL.plan_receiver("member", str(planner), repair=repair)
    i, = r["items"]
    assert i["op"] == "adaptation-" + state
    assert (TARGET in PL.write_set(r, repair)) == (state == "apply")
    assert (f"Edit({TARGET})" in PL.allowlist(r, repair)) == (state == "apply")
    r["extra_write"] = [TARGET, "tests/*"]
    assert (TARGET in PL.write_set(r, repair)) == (state == "apply")
    assert (f"Edit({TARGET})" in PL.allowlist(r, repair)) == (state == "apply")
    if state != "apply":
        assert "tests/*" not in PL.write_set(r, repair)
        assert "Edit(tests/*)" not in PL.allowlist(r, repair)
    text = PL.repair_prompt(r, "att", "old") if repair else PL.prompt(r, "att", [])
    assert TARGET in text and RULE["id"] in text
    if state == "apply":
        assert repr(RULE["old"]) in text and repr(RULE["new"]) in text
        assert "every other byte" in text and "stage and commit" in text


@pytest.mark.parametrize("reason", ["dirty", "scope", "scope-unverifiable", "payload-conflict"])
def test_planner_holds_with_member_path_and_reason(planner, monkeypatch, reason):
    if reason == "dirty":
        (planner / TARGET).write_bytes(SMALL + b"# uncommitted\n")
    elif reason.startswith("scope"):
        scope = {"allowed_paths": ["scripts/"], "enforcement": "strict"} if reason == "scope" else "unknown"
        (planner / ".aget/version.json").write_text(json.dumps({"write_scope": scope}))
        commit(planner, ".aget/version.json")
    else:
        monkeypatch.setattr(PL.L, "payload_expectations", lambda tpl: {TARGET: "present"})
        monkeypatch.setattr(PL, "source_repo", lambda *args: planner)
        monkeypatch.setattr(PL, "classify_path", lambda *args: {"path": TARGET, "op": "write"})
    r = PL.plan_receiver("member", str(planner))
    i, = r["items"]
    assert i["op"] == "adaptation-held"
    assert TARGET not in PL.write_set(r) and f"Edit({TARGET})" not in PL.allowlist(r)
    text = PL.prompt(r, "att", [])
    assert "member" in text and TARGET in text and i["why"] in text


@pytest.mark.parametrize("rule_file", ["missing", "empty"])
@pytest.mark.parametrize("repair", [False, True])
def test_rule_removed_matches_adaptations_disabled(planner, tmp_path, monkeypatch, rule_file, repair):
    # Keep an ordinary payload item so the comparison covers a nonempty plan and permissions.
    payload = "scripts/example.py"
    monkeypatch.setattr(PL.L, "payload_expectations", lambda tpl: {payload: "present"})
    monkeypatch.setattr(PL, "source_repo", lambda *args: planner)
    monkeypatch.setattr(PL, "classify_path", lambda *args: dict(
        path=payload, op="noop", sha256="d" * 64, pre="d" * 64, why="synthetic payload"))
    enabled = PL.plan_receiver("member", str(planner), repair=repair)
    assert any(i["op"] == "adaptation-apply" for i in enabled["items"])
    path = tmp_path / "rules.json"
    if rule_file == "empty":
        path.write_text('{}\n')
    monkeypatch.setattr(PL.RA, "RULE_FILE", path)
    assert PL.RA.load_rules("v3.38.0") == []
    current = PL.plan_receiver("member", str(planner), repair=repair)
    with monkeypatch.context() as disabled:
        disabled.setattr(PL.RA, "load_rules", lambda release: [])
        baseline = PL.plan_receiver("member", str(planner), repair=repair)
    assert current == baseline
    assert [i["path"] for i in current["items"]] == [payload]
    assert PL.prompt(current, "att", []) == PL.prompt(baseline, "att", [])
    assert PL.repair_prompt(current, "att", "old") == PL.repair_prompt(baseline, "att", "old")
    assert PL.write_set(current, repair) == PL.write_set(baseline, repair)
    assert PL.allowlist(current, repair) == PL.allowlist(baseline, repair)
    assert TARGET not in PL.write_set(current, repair)
    assert f"Edit({TARGET})" not in PL.allowlist(current, repair)


@pytest.mark.parametrize("change", ["bytes", "mode", "scope", "sealed-pre", "sealed-rule"])
def test_launch_rechecks_preimage_and_scope(tmp_path, change):
    root = member(tmp_path)
    i = item(tmp_path, root)
    r = dict(aget="member", location=str(root), items=[i], write_set=[TARGET])
    assert not LB.launch_refusals(r)
    if change == "bytes":
        (root / TARGET).write_bytes(SMALL + b"# stale\n")
    elif change == "mode":
        (root / TARGET).chmod(0o755)
    elif change == "scope":
        (root / ".aget/version.json").write_text('{"write_scope":{"allowed_paths":["scripts/"]}}')
    else:
        key = "adaptation_preimage" if change == "sealed-pre" else "adaptation_rulefile"
        (Path(i["adaptation_stage"]) / i[key]).write_bytes(b"corrupt")
    assert any("adaptation" in why for why in LB.launch_refusals(r))


@pytest.mark.parametrize("case,want", [("correct", "PASS"), ("uncommitted", "FAIL"), ("extra-byte", "FAIL"),
                                      ("held-variant", "INCONCLUSIVE"), ("noop-change", "FAIL"),
                                      ("noop-already", "PASS"), ("absent-created", "FAIL"),
                                      ("mode", "FAIL"), ("uncommitted-noop", "FAIL"),
                                      ("noop-absent", "PASS"), ("absent-file", "PASS")])
def test_after_run_requires_working_and_committed_exact_postimage(run, case, want):
    go, root, tmp_path = run
    before = SMALL
    if case == "held-variant":
        before = SMALL.replace(b"'run'", b'"run"')
    elif case in ("noop-change", "noop-already", "uncommitted-noop"):
        before = SMALL.replace(OLD, NEW)
    elif case == "noop-absent":
        before = b"def test_other():\n    pass\n"
    (root / "tests").mkdir()
    (root / ".aget").mkdir()
    (root / ".aget/version.json").write_text('{}')
    if case not in ("absent-created", "absent-file"):
        (root / TARGET).write_bytes(before)
    commit(root, ".aget", "tests")
    C.main(["--aget", "a", "--root", str(root), "--snapshot", str(tmp_path / "snap.json")])
    resnapshot_baseline(tmp_path, root)
    i = item(tmp_path, root)
    if i["op"] == "adaptation-apply":
        (root / TARGET).write_bytes(RA.transform(before, RULE) + (b"# extra byte\n" if case == "extra-byte" else b""))
    elif case in ("noop-change", "uncommitted-noop", "absent-created"):
        (root / TARGET).write_bytes(before + b"# changed\n")
    if case == "mode":
        (root / TARGET).chmod(0o755)
    if case not in ("uncommitted", "held-variant", "noop-already", "uncommitted-noop", "noop-absent", "absent-file"):
        commit(root, TARGET)
    code, out = go(packet_items=[i], extra_args=["--write-set", "scripts/*", TARGET])
    assert out["verdict"] == want, out
    assert code == {"PASS": 0, "FAIL": 1, "INCONCLUSIVE": 3}[want]
    if want == "FAIL":
        assert out["D"] and TARGET in " ".join(out["D"])
    if want == "INCONCLUSIVE":
        assert "variant" in " ".join(out["inconclusive"])


def test_emulation_preserves_mode_and_both_rehearsals_gate_stale_targets(tmp_path):
    root = member(tmp_path)
    (root / TARGET).chmod(0o751)
    commit(root, TARGET)
    i = item(tmp_path, root)
    r = dict(items=[i])
    assert TARGET in RB.copy_write_paths(root, r)
    assert not RB.copy_write_refusals(root, r)
    assert not RR.placement_refusals(root, r, [])
    assert RA.emulate(root, r) == [TARGET]
    assert (root / TARGET).read_bytes() == RA.transform(SMALL, RULE)
    assert stat.S_IMODE((root / TARGET).stat().st_mode) == 0o751
    assert RB.copy_write_refusals(root, r) and RR.placement_refusals(root, r, [])


@pytest.mark.parametrize("engine", ["batch", "repair"])
def test_rehearsal_mechanically_adapts_before_after_suite(tmp_path, monkeypatch, engine):
    root = member(tmp_path)
    i = item(tmp_path, root)
    r = dict(aget="member", location=str(root), head=git(root, "rev-parse", "HEAD").decode().strip(), items=[i])
    scratch, ev = tmp_path / "scratch", tmp_path / "evidence"
    scratch.mkdir()
    ev.mkdir()
    node = f"{TARGET}::{RULE['function']}"
    calls = []
    def suite(copy, label, evidence, *args):
        data = (copy / TARGET).read_bytes()
        calls.append(label)
        after = label.startswith("S2")
        assert data == (RA.transform(SMALL, RULE) if after else SMALL)
        fails = label.startswith("S1") or (engine == "batch" and not after)
        return dict(ran=True, failures=[node] if fails else [], passed=[] if fails else [node],
                    exit=1 if fails else 0, summary="fixture", seconds=0)
    if engine == "batch":
        monkeypatch.setattr(RB.RR, "suite", suite)
        monkeypatch.setattr(RB, "blind_spot_report", lambda *args: {})
        monkeypatch.setattr(RB, "apply_on_copy", lambda *args: (0, ""))
        result = RB.rehearse(r, dict(ops=[]), scratch, ev)
    else:
        monkeypatch.setattr(RR, "suite", suite)
        result = RR.rehearse(r, r["head"], scratch, ev)
    assert result["verdict"] == "PASS", result
    assert result["adaptations_emulated"] == [TARGET] and not result["adaptation_tests_missing"]
    assert any(label.startswith("S2") for label in calls)
    assert (root / TARGET).read_bytes() == SMALL


def test_adapted_test_must_run_and_pass_even_if_baseline_also_failed(tmp_path):
    root = member(tmp_path)
    r = dict(items=[item(tmp_path, root)])
    node = f"{TARGET}::{RULE['function']}"
    assert RA.execution_missing(r, dict(failures=[node])) == [node]
    assert RA.execution_missing(r, dict(passed=[])) == [node]
    assert not RA.execution_missing(r, dict(passed=[node]))


@requires_monitoring
def test_real_pytest_execution_witnesses_the_adapted_test(tmp_path):
    before = (b"from types import SimpleNamespace\n"
              b"wd = SimpleNamespace(subprocess=SimpleNamespace(run=None), run_health_process=lambda: 'live')\n\n"
              + f"def {RULE['function']}(monkeypatch):\n".encode() + OLD
              + b"\n        'stub')\n    assert wd.run_health_process() == 'stub'\n")
    root = member(tmp_path, before)
    i = item(tmp_path, root)
    r = dict(items=[i])
    ev = tmp_path / "evidence"
    ev.mkdir()
    assert not RA.CI.isolate(root, "remove", member=True)
    baseline = RR.suite(root, "before", ev)
    assert baseline["ran"] and baseline["failures"], baseline
    RA.emulate(root, r)
    after = RR.suite(root, "after", ev)
    assert after["ran"] and after["exit"] == 0, after
    assert not RA.execution_missing(r, after), after


@pytest.mark.parametrize("mutation", ["path", "old", "function", "duplicate", "type"])
def test_invalid_rule_data_refuses(tmp_path, mutation):
    rule = dict(RULE)
    if mutation == "path":
        rule["path"] = "../escape.py"
    elif mutation == "old":
        rule["old"] += "\n"
    elif mutation == "function":
        rule["function"] = "not an identifier"
    elif mutation == "type":
        rule["id"] = []
    path = tmp_path / "rules.json"
    path.write_text(json.dumps({"v3.38.0": [rule, rule] if mutation == "duplicate" else [rule]}))
    with pytest.raises((ValueError, TypeError)):
        RA.load_rules("v3.38.0", path)


def test_release_key_and_missing_rule_file(tmp_path):
    assert RA.load_rules("v3.35.0") == []
    assert RA.load_rules("v3.38.0", tmp_path / "missing.json") == []



@pytest.mark.parametrize("has_helper", [False, True], ids=["legacy-run", "helper"])
@pytest.mark.parametrize("prior_retarget", [False, True], ids=["old-line", "prior-retarget"])
def test_a3_runs_against_either_installed_interface(tmp_path, has_helper, prior_retarget):
    prior = "    monkeypatch.setattr(wd, 'run_health_process', lambda *args, **kwargs:"
    selector = prior.encode() if prior_retarget else OLD
    before = (b"from types import SimpleNamespace\n"
              b"wd = SimpleNamespace(subprocess=SimpleNamespace(run=lambda: 'real-run'))\n"
              + (b"wd.run_health_process = lambda: 'real-helper'\n" if has_helper else b"")
              + f"def {RULE['function']}(monkeypatch):\n".encode() + selector
              + b"\n        'controlled-report')\n"
              + b"    call = wd.run_health_process if hasattr(wd, 'run_health_process') else wd.subprocess.run\n"
              + b"    assert call() == 'controlled-report'\n")
    root = member(tmp_path, before)
    i = item(tmp_path, root)
    assert i["op"] == "adaptation-apply"
    if prior_retarget:
        assert i["adaptation_rule"]["old"] == prior
    RA.emulate(root, dict(items=[i]))
    namespace = {}
    exec(compile((root / TARGET).read_bytes(), TARGET, "exec"), namespace)
    with pytest.MonkeyPatch.context() as patch:
        namespace[RULE["function"]](patch)


def test_a3_compatibility_keeps_mixed_prior_selectors_held(tmp_path):
    prior = b"    monkeypatch.setattr(wd, 'run_health_process', lambda *args, **kwargs:"
    before = SMALL + SMALL.replace(OLD, prior).replace(RULE["function"].encode(), b"test_other")
    root = member(tmp_path, before)
    i = item(tmp_path, root)
    assert i["op"] == "adaptation-variant"
    with pytest.raises(ValueError):
        RA.emulate(root, dict(items=[i]))
    assert (root / TARGET).read_bytes() == before
