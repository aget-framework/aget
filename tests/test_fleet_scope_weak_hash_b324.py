"""V340-10: `fleet_scope.py` must not trip bandit B324 on its MD5 file fingerprint.

`md5()` groups seats by file content (the `--diverge` shadow-channel detector). It protects nothing,
but bandit B324 (High/High) flags an `hashlib.md5` call without `usedforsecurity=False`, and a
whole-tree member scan stays red on it. The fix must not change the fingerprint value, so the
grouping output stays byte-stable.

Scope: this file covers `scripts/fleet_scope.py` of this tree only. `sync_checker.py` is not in core
(it ships in 5 templates) and is not changed by this release.
Both polarities: the detector flags an unmarked call; the shipped file has none.
"""

import ast
import hashlib
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "scripts" / "fleet_scope.py"
WEAK = {"md5", "sha1"}


def unmarked_weak_hash_calls(source):
    bad = []
    for node in ast.walk(ast.parse(source)):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
            continue
        f = node.func
        if f.attr in WEAK and isinstance(f.value, ast.Name) and f.value.id == "hashlib":
            ok = any(
                k.arg == "usedforsecurity" and isinstance(k.value, ast.Constant) and k.value.value is False
                for k in node.keywords
            )
            if not ok:
                bad.append(node.lineno)
    return bad


def test_detector_flags_an_unmarked_md5_call():
    """requirement-pending: no requirement ID exists yet for the member-scan weak-hash rule (V340-10)"""
    assert unmarked_weak_hash_calls("import hashlib\nhashlib.md5(b'x')\n") == [2]
    assert unmarked_weak_hash_calls("import hashlib\nhashlib.md5(b'x', usedforsecurity=False)\n") == []


def test_fleet_scope_has_no_unmarked_weak_hash():
    """requirement-pending: no requirement ID exists yet for the member-scan weak-hash rule (V340-10)"""
    assert unmarked_weak_hash_calls(TARGET.read_text()) == []


def test_md5_fingerprint_value_is_unchanged(tmp_path, monkeypatch):
    """requirement-pending: no requirement ID exists yet for the member-scan weak-hash rule (V340-10)"""
    # Importing core fleet_scope resolves a registry at import time (REGISTRY = _find_registry()), which
    # exits on 0 or 2+ FLEET_STATE.yaml under ~/github. Pin it so the test does not depend on the host.
    monkeypatch.setenv("AGET_FLEET_STATE", str(tmp_path / "FLEET_STATE.yaml"))
    spec = importlib.util.spec_from_file_location("fleet_scope_b324_test", str(TARGET))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    f = tmp_path / "a.txt"
    f.write_bytes(b"same bytes\n")
    g = tmp_path / "b.txt"
    g.write_bytes(b"other bytes\n")
    assert module.md5(f) == hashlib.md5(b"same bytes\n", usedforsecurity=False).hexdigest()
    assert module.md5(f) != module.md5(g)
