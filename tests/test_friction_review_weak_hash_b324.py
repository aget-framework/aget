"""V340-01 (gh#3384): `friction_review_ext.py` must not trip bandit B324.

The file computes a git blob id with SHA-1. That is an identifier, not a security control, but
bandit B324 (High/High) flags any `hashlib.sha1`/`md5` call that does not pass
`usedforsecurity=False`, and v3.39.0 shipped the file into members whose security CI fails on it.

Two polarities, both asserted: the shipped file is clean, AND the detector used here flags an
unmarked call (a detector that flags nothing would pass the first assertion trivially).
`git_blob_id` must still equal `git hash-object` (the fix must not change the digest value).
"""

import ast
import pathlib
import subprocess
import sys

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / "scripts"
TARGET = SCRIPTS / "friction_review_ext.py"
WEAK = {"md5", "sha1"}


def unmarked_weak_hash_calls(source):
    """Line numbers of hashlib.md5/sha1 calls lacking a literal usedforsecurity=False."""
    bad = []
    for node in ast.walk(ast.parse(source)):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
            continue
        f = node.func
        if f.attr in WEAK and isinstance(f.value, ast.Name) and f.value.id == "hashlib":
            ok = any(
                k.arg == "usedforsecurity"
                and isinstance(k.value, ast.Constant)
                and k.value.value is False
                for k in node.keywords
            )
            if not ok:
                bad.append(node.lineno)
    return bad


def test_detector_flags_an_unmarked_call():
    """requirement-pending: no requirement ID exists yet for the member-scan weak-hash rule (V340-01)"""
    assert unmarked_weak_hash_calls("import hashlib\nhashlib.sha1(b'x')\n") == [2]
    assert unmarked_weak_hash_calls("import hashlib\nhashlib.md5(b'x', usedforsecurity=True)\n") == [2]
    assert unmarked_weak_hash_calls("import hashlib\nhashlib.sha1(b'x', usedforsecurity=False)\n") == []


def test_friction_review_ext_has_no_unmarked_weak_hash():
    """requirement-pending: no requirement ID exists yet for the member-scan weak-hash rule (V340-01)"""
    assert unmarked_weak_hash_calls(TARGET.read_text()) == []


def test_git_blob_id_still_matches_git_hash_object(tmp_path):
    """requirement-pending: no requirement ID exists yet for the member-scan weak-hash rule (V340-01)"""
    sys.path.insert(0, str(SCRIPTS))
    try:
        import friction_review_ext
    finally:
        sys.path.remove(str(SCRIPTS))
    data = b"hello\nblob id check\n"
    f = tmp_path / "x.txt"
    f.write_bytes(data)
    want = subprocess.run(
        ["git", "hash-object", str(f)], capture_output=True, text=True, check=True
    ).stdout.strip()
    assert friction_review_ext.git_blob_id(data) == want
