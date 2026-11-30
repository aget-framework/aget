"""Exact, path-bound recognition of delivered versions; receiver bytes are synthetic throughout."""
import json

import pytest

from test_migration_kit_batch_protected import A, BATCH, P, SKILL, make_list, world  # noqa: F401
from test_migration_kit_launch_packet import LB, PL, R
from test_migration_kit_after_run_check import run  # noqa: F401

BOUND = "scripts/delivered.py"
DELIVERED = b"line a\nframework repair\n"
OLD = b"line a\nline b\n"
NEW = b"line a\nrelease repair\n"
NOTE = "Synthetic framework delivery absorbed into the release"


def register(monkeypatch, module=P, path=BOUND):
    monkeypatch.setattr(module, "DELIVERED_VERSIONS", {
        path: [{"sha256": P.sha_bytes(DELIVERED), "note": NOTE}]}, raising=False)


@pytest.mark.parametrize("with_upstream", [False, True])
def test_registered_authored_bytes_are_recognized_before_line_checks(monkeypatch, with_upstream):
    register(monkeypatch)
    upstream = P.UpstreamLines({"line a", "line b"}, [P.sha_bytes(DELIVERED)]) if with_upstream else None
    assert P.classify_file(DELIVERED, OLD, NEW, upstream, path=BOUND) == ("write-delivered", 0)


def test_one_changed_byte_is_held_with_its_authored_count(monkeypatch):
    register(monkeypatch)
    edited = DELIVERED.replace(b"repair", b"repaiR")
    assert sum(a != b for a, b in zip(DELIVERED, edited)) == 1
    op, count = P.classify_file(edited, OLD, NEW, {"line a", "line b"}, path=BOUND)
    assert op == "hold" and count == 1


def test_registered_bytes_at_another_path_are_held(monkeypatch):
    register(monkeypatch)
    assert P.classify_file(DELIVERED, OLD, NEW, {"line a", "line b"},
                           path="scripts/other.py") == ("hold", 1)


@pytest.mark.parametrize("upstream,expected", [(None, ("hold", None)), ({"line a", "line b"}, ("hold", 1))])
def test_no_path_keeps_the_original_classification(monkeypatch, upstream, expected):
    register(monkeypatch)
    assert P.classify_file(DELIVERED, OLD, NEW, upstream, path=None) == expected
    assert P.classify_file(DELIVERED, OLD, NEW, upstream) == expected


@pytest.mark.parametrize("current,old,new,expected", [
    (DELIVERED, OLD, DELIVERED, "noop"),
    (DELIVERED, DELIVERED, NEW, "write"),
    (None, OLD, NEW, "write"),
])
def test_noop_and_write_have_precedence(monkeypatch, current, old, new, expected):
    register(monkeypatch)
    assert P.classify_file(current, old, new, path=BOUND) == (expected, 0)


@pytest.mark.parametrize("document,reason", [
    ({BOUND: [{"sha256": "1234", "note": NOTE}]}, "sha256"),
    ({BOUND: [{"sha256": "A" * 64, "note": NOTE}]}, "sha256"),
    ({"scripts/../delivered.py": [{"sha256": "a" * 64, "note": NOTE}]}, "path"),
    ({"/scripts/delivered.py": []}, "path"),
    ({"scripts\\delivered.py": []}, "path"),
    ({"scripts//delivered.py": []}, "path"),
    ({"./scripts/delivered.py": []}, "path"),
    ({BOUND: [{"sha256": "a" * 64, "note": NOTE, "extra": True}]}, "keys"),
    ({BOUND: [{"sha256": "a" * 64}]}, "keys"),
    ({BOUND: [{"sha256": "a" * 64, "note": "two\nlines"}]}, "note"),
    ({BOUND: [{"sha256": "a" * 64, "note": 3}]}, "note"),
    ({BOUND: {}}, "list"),
    ({BOUND: [None]}, "entry"),
    ([], "object"),
])
def test_invalid_registry_is_refused(tmp_path, document, reason):
    registry = tmp_path / "delivered.json"
    registry.write_text(json.dumps(document))
    with pytest.raises(ValueError, match=f"delivered.*{reason}"):
        P.load_delivered_versions(registry)


@pytest.mark.parametrize("contents", ['{"broken":', '{"scripts/x.py": [], "scripts/x.py": []}', '\ufffd'])
def test_malformed_registry_is_refused(tmp_path, contents):
    registry = tmp_path / "delivered.json"
    registry.write_text(contents)
    with pytest.raises(ValueError, match="delivered"):
        P.load_delivered_versions(registry)


def test_missing_registry_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="delivered"):
        P.load_delivered_versions(tmp_path / "missing.json")


def test_seeded_registry_has_exactly_the_declared_delivery():
    expected = {"scripts/wind_down.py": [
        {
            "sha256": "1953be4fcd7b317fc98c71a77c993f5c30d82416840a00fd8e03ca118299b6cb",
            "note": "framework-delivered v3.34 repair (verified denominator, skipped count, Markdown pending work); "
                    "absorbed into canon at v3.38",
        },
        {
            "sha256": "d333a55f122ba622cf30c80d13681076f0ec76d1b43ffc62697b8f3a1eaa371d",
            "note": "framework-delivered v3.37.1 resolved-file wind_down unblock bridge; "
                    "absorbed into canon at v3.38",
        },
    ]}
    loaded = P.load_delivered_versions()
    assert json.loads((BATCH / "delivered_versions.json").read_text()) == expected
    assert loaded == expected
    assert "scripts/health_check.py" not in loaded


def test_delivered_meaning_uses_the_release_digest_and_all_upstream_permissions():
    delivered = P.IM.meaning({"path": BOUND, "op": "write-delivered"})
    assert delivered.after_run == "release"
    assert delivered == P.IM.meaning({"path": BOUND, "op": "write-upstream"})
    kept = P.IM.relabel({"path": BOUND, "op": "write-delivered", "staged": "release",
                        "authored_lines": 0, "pre": "a" * 64}, "kept")
    assert P.IM.meaning(kept).after_run == "pre"


def test_prepare_plan_apply_and_receipt_use_release_bytes(world, tmp_path, monkeypatch):
    _, receiver = world
    register(monkeypatch, path=SKILL)
    dest = receiver / SKILL
    dest.parent.mkdir(parents=True)
    dest.write_bytes(DELIVERED)
    packet, entry = make_list(tmp_path, receiver)
    item = next(o for o in entry["ops"] if o["path"] == SKILL)
    assert (item["op"], item["authored_lines"]) == ("write-delivered", 0)
    release = b"line a\nline b\nline c\n"
    assert item["post"] == item["source_sha256"] == P.sha_bytes(release)
    ok, why, actions = A.plan_aget(entry)
    assert ok, why
    assert (SKILL, release, P.sha_bytes(release)) in actions
    assert A.main(["--list", str(packet), "--apply", "--receipt-dir", str(tmp_path)]) == 0
    assert dest.read_bytes() == release
    receipt = json.loads(next(tmp_path.glob("APPLY_RECEIPT*.json")).read_text())
    written = next(f for f in receipt["agets"][0]["files"] if f["path"] == SKILL)
    assert written["post"] == P.sha_bytes(release) and written["ok"]
    assert written["release_mode"] == item["release_mode"]


def test_launch_classifier_passes_the_bound_path(tmp_path, monkeypatch):
    register(monkeypatch, PL.P)
    receiver = tmp_path / "receiver"
    dest = receiver / BOUND
    dest.parent.mkdir(parents=True)
    dest.write_bytes(DELIVERED)
    staged = tmp_path / "release.py"
    staged.write_bytes(NEW)
    monkeypatch.setattr(PL.P, "tag_bytes", lambda *args: OLD)
    monkeypatch.setattr(PL, "stage", lambda *args: (staged, P.sha_bytes(NEW)))
    item = PL.classify_path(str(receiver), BOUND, tmp_path / "core", tmp_path / "template")
    assert (item["op"], item["authored_lines"]) == ("write-delivered", 0)
    assert item["sha256"] == P.sha_bytes(NEW)


@pytest.mark.parametrize("repair", [False, True])
def test_launch_consumers_place_delivered_items_and_refuse_unsafe_paths(tmp_path, repair):
    item = {"path": BOUND, "op": "write-delivered", "pre": "absent", "staged": "/stage/synthetic.py",
            "sha256": P.sha_bytes(NEW)}
    PL.placing_commands(item, str(tmp_path))
    receiver = {**R, "location": str(tmp_path), "items": [item]}
    assert item["command"] in PL.exact_commands(receiver)
    assert BOUND in PL.write_set(receiver, repair=repair)
    prompt = PL.repair_prompt(receiver, "attempt", "previous") if repair else PL.prompt(receiver, "attempt", [])
    assert item["command"] in prompt
    assert not LB.launch_refusals(receiver)
    dest = tmp_path / BOUND
    dest.parent.mkdir(parents=True)
    dest.symlink_to(tmp_path / "other.py")
    assert any("UNSAFE PATH" in reason for reason in LB.launch_refusals(receiver))


@pytest.mark.parametrize("edited", [False, True])
def test_after_run_judges_delivered_items_against_the_release_digest(run, edited):
    go, root, _ = run
    if edited:
        (root / "scripts/x.py").write_bytes(b"edited release x\n")
    _, out = go(packet_items=[{"path": "scripts/x.py", "op": "write-delivered",
                              "sha256": P.sha_bytes(b"release x\n")}])
    assert not any("no meaning" in reason for reason in out["inconclusive"])
    assert bool(out["D"]) == edited
    if edited:
        assert any("release bytes" in reason for reason in out["D"])
    else:
        assert out["verdict"] == "PASS"


def test_launch_classifier_holds_an_edited_neighbour_of_the_bound_bytes(tmp_path, monkeypatch):
    """Review A2-L2: the negative control on the route that classifies non-protected files such as wind_down.py."""
    register(monkeypatch, PL.P)
    receiver = tmp_path / "receiver"
    dest = receiver / BOUND
    dest.parent.mkdir(parents=True)
    dest.write_bytes(DELIVERED.replace(b"repair", b"repaiR"))
    staged = tmp_path / "release.py"
    staged.write_bytes(NEW)
    monkeypatch.setattr(PL.P, "tag_bytes", lambda *args: OLD)
    monkeypatch.setattr(PL, "stage", lambda *args: (staged, P.sha_bytes(NEW)))
    # FWK-R030 (I152): a MERGE item's base is staged beside its release bytes; stubbed as `stage` is
    monkeypatch.setattr(PL, "stage_base", lambda *args: (tmp_path / "base.py", P.sha_bytes(OLD)))
    monkeypatch.setattr(PL.P, "UPSTREAM", {})
    monkeypatch.setattr(PL.P, "upstream_line_set", lambda _: P.UpstreamLines({"line a", "line b"}, []))
    item = PL.classify_path(str(receiver), BOUND, tmp_path / "core", tmp_path / "template")
    assert item["op"] == "hold" and item["authored_lines"] >= 1, item
