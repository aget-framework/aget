"""FWK-R031 (re-freeze 8, G2.2_R8_REPAIR.md §5 items 2-4): the kit fixes existing rulings cover.

F-G22-14 (I114): lines of a delivered version registered in delivered_versions.json, found by digest in the member's
own history, are the framework's delivery, not the member's own (PROFCORE and ITCONSULT `checks_total` lines).
F-G22-15 (I114, I151, I152): a member line paired one-to-one with a base line the release replaced is superseded:
b2_i114's ratio pairing, action pins of the same action (tag or full SHA) and version stamps; comments only as stamps,
adjacent lines never, a release-deleted line never, a hunk already holding the release's replacement never.
F-G22-20 (I112): a .json item's release lines are compared with one trailing comma removed.
B2 suite timeout (I112): V3.6 takes a per-receiver suite limit.
"""
import hashlib
import os
import subprocess
import sys
import time

import pytest

from test_migration_kit_after_run_check import run, sha  # noqa: F401  (fixture)
from test_migration_kit_launch_packet import (PL, POSITIONAL_SUPERSESSION_CASES, THREE_WAY_CASES,  # noqa: F401
                                             classify_merge, _git_repo)
from test_migration_kit_after_run_check import judge_merge  # noqa: F401  (fixture)

RB = PL.importlib.util.module_from_spec(PL.importlib.util.spec_from_file_location(
    "rehearse_batch2_i114", PL.HERE / "rehearse_batch2.py"))
RB.__spec__.loader.exec_module(RB)


def h(line):
    return hashlib.sha256(line.strip().encode()).hexdigest()


@pytest.fixture
def classify_at(tmp_path, monkeypatch):
    """classify_path for `path`, with the receiver a git repository whose history is `history` (oldest first, the
    last entry its HEAD and working tree) and `delivered` registered for that path."""
    def classify(path, old, history, new, delivered=()):
        template = tmp_path / "template-x-aget"
        g = _git_repo(template, {path: old} if old is not None else {"README.txt": "base\n"})
        g("tag", PL.R.FROM_TAG)
        (template / path).parent.mkdir(parents=True, exist_ok=True)
        (template / path).write_text(new)
        g("add", path)
        g("commit", "-qm", "release")
        g("tag", PL.R.TO_TAG)
        receiver = tmp_path / "receiver"
        r = _git_repo(receiver, {path: history[0]})
        for text in history[1:]:
            (receiver / path).write_text(text)
            r("commit", "-qam", "next")
        upstream = {ln.strip() for text in (old or "", new) for ln in text.splitlines()}
        monkeypatch.setattr(PL.P, "UPSTREAM", {})
        monkeypatch.setattr(PL.P, "upstream_line_set", lambda _: PL.P.UpstreamLines(upstream))
        monkeypatch.setattr(PL.P, "DELIVERED_VERSIONS",
                            {path: [{"sha256": hashlib.sha256(d.encode()).hexdigest(), "note": "t"} for d in delivered]})
        monkeypatch.setattr(PL, "STAGE", tmp_path / "stage")
        PL.STAGE.mkdir()
        return PL.classify_path(receiver, path, template, template)
    return classify


def superseded_lines(item, current):
    lines = [ln.strip() for ln in current.splitlines() if ln.strip() and h(ln) in set(item["authored_ids"])]
    ids = item["authored_ids"]
    order = []                 # authored lines in authored_ids order (repeats kept)
    for ln in current.splitlines():
        if ln.strip() and len(order) < len(ids) and h(ln) == ids[len(order)]:
            order.append(ln.strip())
    assert len(order) == len(ids), (lines, ids)
    return [order[k] for k in item["superseded_occurrences"]]


# --- F-G22-15: the round-8 rehearsal cases (ITCONSULT r2, SUPERVISOR r2), as their bytes show them -----------------

CI_BASE = ("jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v3\n      - name: Py\n"
           "        uses: actions/setup-python@v4\n  b:\n    steps:\n      - uses: actions/checkout@v3\n")
CI_MEMBER = ("jobs:\n  a:\n    steps:\n      - uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6\n"
             "      - name: Py\n        uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6\n"
             "      # pinned by our security review\n"
             "  b:\n    steps:\n      - uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6\n")
CI_RELEASE = ("jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v7\n      - name: Py\n"
              "        uses: actions/setup-python@v7\n  b:\n    steps:\n      - uses: actions/checkout@v7\n")


def test_sha_pinned_actions_are_superseded_per_occurrence_and_their_comment_stays(classify_at):
    item = classify_at(".github/workflows/ci.yml", CI_BASE, [CI_MEMBER], CI_RELEASE)
    assert superseded_lines(item, CI_MEMBER) == [
        "- uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6",
        "uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6",
        "- uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6"]   # the member comment is not


def test_a_sha_pin_of_another_action_is_not_superseded(classify_at):
    member = CI_MEMBER.replace("actions/setup-python@ece7", "my-org/setup-python@ece7")
    item = classify_at(".github/workflows/ci.yml", CI_BASE, [member], CI_RELEASE)
    assert "uses: my-org/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6" not in superseded_lines(item, member)


@pytest.mark.parametrize("base,own,release", [
    ("**Version**: 3.1.0\n", "**Version**: 1.0.0\n", "**Version**: 3.38.0\n"),          # CHARTER/MISSION/SCOPE
    ("# Version: 3.37.0\nx = 1\n", "# Version: 1.2.0\nx = 1\n", "# Version: 3.38.0\nx = 1\n"),  # a comment stamp
])
def test_version_stamps_are_superseded(classify_at, base, own, release):
    item = classify_at("governance/CHARTER.md" if "**" in base else "scripts/x.py", base, [own], release)
    assert superseded_lines(item, own) == [own.splitlines()[0].strip()]


def test_a_member_comment_and_a_general_own_edit_stay(classify_at):
    """I151: the member's comment lines beside a replaced line are its own. A general own edit (not a template-owned
    field) stays required in the kit; the proof's I114 criterion (b2_i114) judges that case."""
    base = "# health battery\ntimeout = 30\n"
    own = "# health battery, 34s measured\ntimeout = 120\n"
    item = classify_at("scripts/x.py", base, [own], "# health battery\ntimeout = config.timeout\n")
    assert superseded_lines(item, own) == []


def test_identity_json_version_is_superseded_and_adopted_without_its_comma(classify_at):
    base = '{\n  "name": "t",\n  "version": "3.1.0",\n  "x": 1\n}\n'
    own = '{\n  "name": "t",\n  "version": "1.1.0",\n  "x": 1\n}\n'
    release = '{\n  "name": "t",\n  "version": "3.38.0",\n  "x": 1\n}\n'
    item = classify_at(".aget/identity.json", base, [own], release)
    assert superseded_lines(item, own) == ['"version": "1.1.0",']
    assert item["release_ids_form"] == PL.IM.JSON_COMMA_FORM
    assert item["release_ids"] == [h('"version": "3.38.0"')]


# --- F-G22-15: what is never swept in -----------------------------------------------------------------------------

@pytest.mark.parametrize("base,own,release,want", [
    pytest.param("old line\nanchor\n", "own line\nanchor\n", "anchor\n", [], id="release-deleted-line-stays"),
    pytest.param("timeout = 30\n", "default_timeout = 30\ntimeout = config.timeout\n", "timeout = config.timeout\n",
                 [], id="hunk-holds-the-release-replacement"),
    pytest.param("uses: actions/checkout@v4\n", "receiver-only note\nuses: actions/checkout@v5\n",
                 "uses: actions/checkout@v7\n", ["uses: actions/checkout@v5"], id="adjacent-own-line-stays"),
    pytest.param("uses: actions/checkout@v4\n", "uses: actions/checkout@v5\nuses: actions/checkout@v5\n",
                 "uses: actions/checkout@v7\n", [], id="a-second-same-key-occurrence-waives-none"),
    pytest.param("abcde\n", "zyxwv\n", "abcdX\n", [], id="unpaired-below-ratio"),
    pytest.param("uses: actions/checkout@v4\n\nuses: actions/setup-python@v4\n",
                 "uses: my-org/checkout@v4\n\nuses: actions/checkout@v5\nuses: actions/setup-python@v5\n",
                 "uses: actions/checkout@v7\n\nuses: actions/setup-python@v7\n",
                 [], id="review-2-ambiguous-block-waives-nothing"),   # fwkr031_so3: its checkout may be one the member added
])
def test_line_scoped_supersession(classify_at, base, own, release, want):
    item = classify_at("scripts/x.py", base, [own], release)
    assert superseded_lines(item, own) == want


# Codex fwkr031_so1 (FWK-R031 part 2) counterexamples: each must stay the member's own line
@pytest.mark.parametrize("base,own,release,want", [
    pytest.param("def template():\n    timeout = 30\n    return timeout\n",
                 "def template():\n    return 0\n\ndef member_only():\n    timeout = 60\n    return timeout\n",
                 "def template():\n    timeout = config.timeout\n    return timeout\n", [],
                 id="MAJOR1-a-member-added-function"),
    pytest.param("timeout = 30\nlegacy_limit = 10\n", "timeout = 60\nlegacy_limit = 20\n", "timeout = 90\n",
                 [], id="MAJOR2-replacement-and-deletion-in-one-hunk"),
    pytest.param("# measured latency: 3.1 seconds\ntimeout = 30\n", "# measured latency: 4.2 seconds\ntimeout = 60\n",
                 "# measured latency: release-probed\ntimeout = 90\n", [],
                 id="MAJOR3-a-numeric-comment-is-no-stamp"),
    pytest.param("first:\ntimeout = 30\nsecond:\ntimeout = 30\n", "first:\ntimeout = 60\nsecond:\ntimeout = 30\n",
                 "first:\ntimeout = 90\nsecond:\ntimeout = 30\n", [],
                 id="MINOR-duplicate-base-text-elsewhere"),
    # Codex fwkr031_so2
    pytest.param("jobs:\n  build:\n    steps:\n      - run: timeout 30\n        shell: bash\n",
                 "jobs:\n  build:\n    steps:\n      - run: echo disabled\n      - run: timeout 60\n        shell: bash\n",
                 "jobs:\n  build:\n    steps:\n      - run: timeout 90\n        shell: bash\n", [],
                 id="so2-MAJOR1-a-sibling-step-the-member-added"),
    pytest.param("timeout = 30\nlegacy_limit = 10\n", "timeout = 60\nlegacy_limit = 20\n",
                 "# Release note\ntimeout = 90\n", [], id="so2-MAJOR2-equal-size-hunk-deletion-and-insertion"),
    pytest.param("timeout = 30\nlegacy_timeout = 10\n", "legacy_timeout = 60\n", "timeout = 90\n", [],
                 id="so2-MAJOR2b-a-deleted-line-s-edit-is-not-stolen"),
    pytest.param("# IP version 4 probe target: 10.20.30.40\ntimeout = 30\n",
                 "# IP version 4 probe target: 10.20.31.40\ntimeout = 60\n",
                 "# IP version 4 probe target: 10.20.32.40\ntimeout = 90\n", [], id="so2-MAJOR3-an-ipv4-comment"),
    pytest.param("jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v3\n      - uses: actions/checkout@v3\n",
                 "jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v6\n      - uses: actions/checkout@v3\n",
                 "jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v7\n      - uses: actions/checkout@v7\n", [],
                 id="two-same-action-steps-in-one-job-are-ambiguous"),
    # Codex fwkr031_so3
    pytest.param("jobs:\n  build:\n    steps:\n      - uses: actions/checkout@1111111111111111111111111111111111111111\n",
                 "jobs:\n  build:\n    steps:\n      - uses:  actions/checkout@1111111111111111111111111111111111111111\n      - uses: actions/checkout@2222222222222222222222222222222222222222\n",
                 "jobs:\n  build:\n    steps:\n      - uses: actions/checkout@3333333333333333333333333333333333333333\n", [], id="so3-MAJOR1-whitespace-variant-hides-a-duplicate"),
    pytest.param("jobs:\n  build:\n    steps:\n      - uses: actions/checkout@1111111111111111111111111111111111111111\n",
                 "jobs:\n  build:\n    steps:\n      - {uses: actions/checkout@1111111111111111111111111111111111111111}\n      - uses: actions/checkout@2222222222222222222222222222222222222222\n",
                 "jobs:\n  build:\n    steps:\n      - uses: actions/checkout@3333333333333333333333333333333333333333\n", [], id="so3-MAJOR1-flow-style-hides-a-duplicate"),
    pytest.param("jobs:\n  build:\n    steps:\n      - uses: actions/checkout@1111111111111111111111111111111111111111\n",
                 "jobs:\n  build:\n    steps:\n      - run: echo disabled\n      - uses: actions/checkout@2222222222222222222222222222222222222222\n",
                 "jobs:\n  build:\n    steps:\n      - uses: actions/checkout@3333333333333333333333333333333333333333\n", [], id="so3-MAJOR2-step-replaced-and-another-added"),
    pytest.param("# Product\n**Version**: 1.0.0\n", "# Product\n**Version** : 1.0.0\n# Member Addon\n**Version**: 9.0.0\n",
                 "# Product\n**Version**: 2.0.0\n", [], id="so3-MAJOR3-a-member-added-section-stamp"),
    pytest.param('{\n  "version": "1.0.0",\n  "x": 1\n}\n', '{\n  "x": 1,\n  "addon": {\n    "version": "9.0.0"\n  }\n}\n',
                 '{\n  "version": "2.0.0",\n  "x": 1\n}\n', [], id="so3-MAJOR3-a-nested-json-version"),
    pytest.param("jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v3\n",
                 "jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v6\n  b:\n    steps:\n"
                 "      - uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6\n",
                 "jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v7\n",
                 ["- uses: actions/checkout@v6"], id="pin-in-a-job-the-member-added"),
])
def test_review_counterexamples_stay_own(classify_at, base, own, release, want):
    item = classify_at("scripts/x.py", base, [own], release)
    assert superseded_lines(item, own) == want


def test_a_delivered_line_copied_into_member_code_stays_own(classify_at):
    """Codex fwkr031_so1 MAJOR 4: delivered text is attributed where it was delivered, not file-wide."""
    delivered = "def framework():\n    return 7\n"
    base = "def framework():\n    return 1\n"
    member = "def framework():\n    return 0\n\ndef member_only():\n    return 7\n"
    release = "def framework():\n    return 0\n"
    item = classify_at("scripts/wind_down.py", base, [base, delivered, member], release, delivered=[delivered])
    assert h("return 7") in item["authored_ids"]


def test_a_delivered_line_deleted_then_readded_is_own(classify_at):
    """Codex fwkr031_so2 MAJOR 4: continuity through history, not an equal block against the delivered bytes."""
    delivered = "def f():\n    emit(7)\n"
    later = "def f():\n    emit(0)\n"
    member = "def f():\n    emit(0)\n    emit(7)\n"
    base = "def f():\n    emit(1)\n"
    item = classify_at("scripts/wind_down.py", base, [base, delivered, later, member], "def f():\n    emit(2)\n",
                       delivered=[delivered])
    assert h("emit(7)") in item["authored_ids"]


def test_a_member_restoration_of_the_delivered_bytes_is_not_a_delivery(classify_at):
    """Codex fwkr031_so3 MAJOR 4: the oldest registered version is the delivery; a later identical snapshot is the
    member's restoration, so its re-added lines are the member's."""
    delivered = "def f():\n    emit(7)\n"
    base = "def f():\n    emit(1)\n"
    member = "def f():\n    emit(7)\n    # own note\n"
    item = classify_at("scripts/wind_down.py", base, [base, delivered, "def f():\n    emit(0)\n", delivered, member],
                       "def f():\n    emit(2)\n", delivered=[delivered])
    assert h("emit(7)") in item["authored_ids"]


def test_a_delivered_line_does_not_move_into_a_repeated_block(classify_at):
    """Codex fwkr031_so3 MAJOR 5: the enclosing block occurrence must continue too."""
    delivered = "def f():\n    if enabled:\n        emit(7)\n"
    member = "def f():\n    if enabled:\n        emit(0)\n    if enabled:\n        emit(7)\n"
    base = "def f():\n    if enabled:\n        emit(1)\n"
    item = classify_at("scripts/wind_down.py", base, [base, delivered, member], "def f():\n    if enabled:\n        emit(2)\n",
                       delivered=[delivered])
    assert h("emit(7)") in item["authored_ids"]


def test_a_first_delivery_has_no_base_line_to_pair(classify_at):
    item = classify_at("scripts/x.py", None, ["timeout = 60\n"], "timeout = 120\n")
    assert item["superseded_occurrences"] == []


@pytest.mark.parametrize("old,current,new,_pins,required", POSITIONAL_SUPERSESSION_CASES)
def test_pin_rule_is_a_subset_of_the_combined_rule(classify_merge, old, current, new, _pins, required):
    """Every occurrence the earlier pin rule supersedes is still superseded; I114 only adds pairs."""
    item = classify_merge(old, current, new)
    pins = PL.superseded_occurrences(old.encode(), current.encode(), new.encode(),
                                     {ln.strip() for text in (old, new) for ln in text.splitlines()}
                                     | {"historical upstream line"})
    assert set(pins) <= set(item["superseded_occurrences"])


# --- F-G22-14: delivered lines are not the member's own -------------------------------------------------------------

DELIVERED = "def f():\n    data = {\n        'checks_total': t - s,\n        'checks_skipped': s,\n    }\n"
MEMBER = DELIVERED.replace("def f():\n", "def f():\n    # our own note\n")
BASE = "def f():\n    data = {\n        'checks_total': t,\n    }\n"
RELEASE = "def f():\n    data = {\n        'checks_total': t,\n        'checks_run': r,\n    }\n"


def test_registered_delivery_in_history_is_not_own(classify_at):
    item = classify_at("scripts/wind_down.py", BASE, [BASE, DELIVERED, MEMBER], RELEASE, delivered=[DELIVERED])
    assert item["authored_ids"] == [h("# our own note")]


def test_an_unregistered_version_in_history_stays_own(classify_at):
    item = classify_at("scripts/wind_down.py", BASE, [BASE, DELIVERED, MEMBER], RELEASE, delivered=["other\n"])
    assert set(item["authored_ids"]) >= {h("# our own note"), h("'checks_skipped': s,")}


def test_a_registered_digest_not_in_head_history_is_not_read(classify_at):
    item = classify_at("scripts/wind_down.py", BASE, [BASE, MEMBER], RELEASE, delivered=[DELIVERED])
    assert h("'checks_skipped': s,") in item["authored_ids"]


# --- F-G22-20: JSON release lines and their trailing comma ----------------------------------------------------------

@pytest.fixture
def judge_json(run):
    go, root, _ = run

    def judge(merged, form=PL.IM.JSON_COMMA_FORM, release=('"version": "3.38.0"',)):
        path = root / "scripts/x.py"
        path.write_text(merged)
        subprocess.run(["git", "-C", str(root), "add", "scripts/x.py"], check=True)
        subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "m"],
                       check=True)
        item = {"path": "scripts/x.py", "op": "hold", "kind": "authored", "authored_lines": 1, "staged": "s",
                "pre": sha("{\n}\n"), "authored_ids": [sha('"name": "t",')],
                "release_ids": sorted(sha(x) for x in release)}
        if form:
            item["release_ids_form"] = form
        return go(packet_items=[item])
    return judge


def test_a_json_value_adopted_as_the_last_key_counts(judge_json):
    code, out = judge_json('{\n  "name": "t",\n  "version": "3.38.0"\n}\n')
    assert not [x for x in out["D"] if "release line" in x], out


def test_a_json_release_value_genuinely_missing_still_fails(judge_json):
    code, out = judge_json('{\n  "name": "t",\n  "version": "1.1.0"\n}\n')
    assert code == 1 and any("1 release line(s) are missing" in x for x in out["D"]), out


def test_without_the_json_form_the_comma_still_counts(judge_json):
    code, out = judge_json('{\n  "name": "t",\n  "version": "3.38.0"\n}\n', form=None,
                           release=('"version": "3.38.0",',))
    assert code == 1 and any("1 release line(s) are missing" in x for x in out["D"]), out


# --- B2 suite timeout: V3.6 takes a per-receiver limit ----------------------------------------------------------------

def test_suite_uses_the_receivers_limit(tmp_path, monkeypatch):
    seen = {}

    def fake_run(argv, cwd, timeout, env):
        seen["timeout"] = timeout
        raise subprocess.TimeoutExpired(argv, timeout)
    monkeypatch.setattr(RB.RR.SAC, "run_bounded", fake_run)
    monkeypatch.setattr(RB.RR, "code_env", lambda root: {})
    monkeypatch.setattr(RB.RR.CI, "env_route_refusal", lambda *a: None)
    monkeypatch.setattr(RB.RR.CI, "ignore_state", lambda *a, **k: None)
    monkeypatch.setattr(RB.RR.CI, "ignore_refusal", lambda *a: None)
    monkeypatch.setattr(RB.RR.RBND, "new_report", lambda p: "t")
    monkeypatch.setattr(RB.RR.RBND, "report_env", lambda e, p, t: e)
    monkeypatch.setattr(RB.RR.RBND, "report_failures", lambda *a, **k: ([], None, []))
    res = RB.RR.suite(tmp_path, "S0", tmp_path, None, 5400)   # noqa: F841
    assert seen["timeout"] == 5400 and res["ran"] is False
    RB.RR.suite(tmp_path, "S0", tmp_path, None)
    assert seen["timeout"] == RB.RR.SUITE_TIMEOUT


def _stub_suite_plumbing(monkeypatch):
    monkeypatch.setattr(RB.RR, "code_env", lambda root: dict(os.environ))
    monkeypatch.setattr(RB.RR.CI, "env_route_refusal", lambda *a: None)
    monkeypatch.setattr(RB.RR.CI, "ignore_state", lambda *a, **k: None)
    monkeypatch.setattr(RB.RR.CI, "ignore_refusal", lambda *a: None)
    monkeypatch.setattr(RB.RR.RBND, "new_report", lambda p: "t")
    monkeypatch.setattr(RB.RR.RBND, "report_env", lambda e, p, t: e)
    monkeypatch.setattr(RB.RR.RBND, "report_failures", lambda *a, **k: ([], None, []))


def test_a_timed_out_suite_leaves_no_worker_behind(tmp_path, monkeypatch):
    """FWK-R028's G3.1 rehearsal: on timeout only the runner was killed; its pytest workers ran on as orphans. The
    suite's whole process group is killed now. The 'suite' here starts a worker that outlives it unless killed."""
    _stub_suite_plumbing(monkeypatch)
    pidfile = tmp_path / "worker.pid"
    script = tmp_path / "suite.py"
    script.write_text("import subprocess, sys, time\n"
                      f"w = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
                      f"open({str(pidfile)!r}, 'w').write(str(w.pid))\n"
                      "time.sleep(60)\n")
    res = RB.RR.suite(tmp_path, "S0", tmp_path, f"{sys.executable} {script}", 2)
    assert res["exit"] == "timeout" and res["ran"] is False
    pid = int(pidfile.read_text())
    for _ in range(50):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            break
        if subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.startswith("Z"):
            break
        time.sleep(0.1)
    else:
        os.kill(pid, 9)
        pytest.fail("the suite's worker outlived the timeout")


@pytest.mark.parametrize("value,ok", [(5400, True), (None, True), (0, False), (-1, False), ("5400", False),
                                      (True, False)])
def test_a_receivers_suite_timeout_is_a_positive_whole_number(value, ok):
    r = {"suite_timeout": value} if value is not None else {}
    why = RB.receiver_refusal({"aget": "m", "location": "/x", "head": "a" * 40, "items": [], **r})
    assert ("suite_timeout" not in (why or "")) == ok, why


# --- Codex fwkr031_so1 MAJOR 5: every row of the earlier pin-rule tables through the COMBINED classifier ------------
# Each row keeps its pin-rule expectation unless listed here. After fwkr031_so2 the kit waives only template-owned
# fields (I152) matched by identity, so the only changes are action pins the release changed, each the one occurrence
# of its action in its block at the same place: the adjacent note stays the member's, and review-2 waives nothing
# (three base-side pins against two: its checkout may be one the member added, fwkr031_so3 MAJOR 2). The
# downgrade row is a judgment recorded in G2.2_RF8_REHEARSAL.md: the release's pin text replaces a member's pin even
# where the member's pin was newer (the MERGE instruction says so for action pins).
I114_COMBINED = {
    'adjacent-insertion-before': [1],
    'adjacent-insertion-after': [0],
    'pin-version-downgrade': [0],
    # canonical pin parsing (fwkr031_so3 MAJOR 1): the same action's pin whatever the whitespace or the ref (a branch)
    'one-to-one-old-spacing-must-match': [0],
    'one-to-one-old-version-required': [0],
    'review-3-1-main-ref': [0],
    'review-3-3-pin-prefix-whitespace': [0],
}
OLD_ROWS = THREE_WAY_CASES + POSITIONAL_SUPERSESSION_CASES


@pytest.mark.parametrize("old,current,new,pins", [p.values[:4] for p in OLD_ROWS], ids=[p.id for p in OLD_ROWS])
def test_every_earlier_row_through_the_combined_classifier(classify_merge, request, old, current, new, pins):
    rid = request.node.callspec.id
    item = classify_merge(old, current, new)
    assert item["superseded_occurrences"] == I114_COMBINED.get(rid, pins)


@pytest.mark.parametrize("kept", [False, True])
@pytest.mark.parametrize("old,current,new,_pins,required", POSITIONAL_SUPERSESSION_CASES)
def test_positional_rows_judged_by_D_with_the_combined_classifier(classify_merge, judge_merge, request, old, current,
                                                                  new, _pins, required, kept):
    """The after-run check D on each review row: a member line the combined classifier does not supersede must survive
    the merge (dropping it FAILs), a superseded one may go (dropping it PASSes)."""
    item = classify_merge(old, current, new)
    sup = item["superseded_occurrences"]
    upstream = {line.strip() for text in (old, new) for line in text.splitlines()}
    authored = [line.strip() for line in current.splitlines() if line.strip() and line.strip() not in upstream]
    required_ids = {x for k, x in enumerate(item["authored_ids"]) if k not in sup}
    preserved = [line for line in authored if sha(line) in required_ids and (kept or line != required)]
    code, out = judge_merge(authored, sup, new + "\n".join(preserved) + "\n")
    dropped_required = not kept and sha(required) in required_ids
    assert (code, out["verdict"]) == ((1, "FAIL") if dropped_required else (0, "PASS")), out
