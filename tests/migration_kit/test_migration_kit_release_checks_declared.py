"""Static declaration evidence for V340-04."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess

import pytest

MODULE = Path(__file__).resolve().parents[2] / "scripts/migration_kit/release_checks_declared.py"
SPEC = importlib.util.spec_from_file_location("release_checks_declared", MODULE)
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)

ROW = {
    "id": "M1", "blocking": False, "paths": ["scripts/a.py", "scripts/b.py"],
    "source_tests": ["tests/test_a.py", "tests/test_b.py"],
    "detection": "python3 scripts/a.py --verify", "payload_sha256": {"scripts/a.py": "a" * 64},
}


def write(tmp_path, *rows):
    path = tmp_path / "deployment.yaml"
    path.write_text(json.dumps({"mandatory_changes": list(rows)}))
    return path


def selection(tmp_path, *commands):
    return reader.release_checks(write(tmp_path, ROW), commands)["mandatory_changes"][0]["explicitly_selected"]


def test_empty_release(tmp_path):
    """CAP-MIG-021-01: no mandatory changes."""
    assert reader.release_checks(write(tmp_path), []) == {
        "status": "no release check declared", "mandatory_changes": []}


def test_absent_key(tmp_path):
    """CAP-MIG-021-01: legacy release."""
    path = tmp_path / "old.yaml"
    path.write_text("version: old\n")
    assert reader.release_checks(path, [])["status"] == reader.NO_CHECK


def test_detection_only(tmp_path):
    """CAP-MIG-021-01: a detection does not imply a test."""
    result = reader.release_checks(write(tmp_path, {"id": "D", "detection": "test -f a"}), ["test -f a"])
    assert result["status"] == "no release check declared"
    row, = result["mandatory_changes"]
    assert row["blocking"] is None and row["explicitly_selected"]["detection"] is True


def test_fields(tmp_path):
    """CAP-MIG-021-01: keep the release declarations."""
    result = reader.release_checks(write(tmp_path, ROW), [])
    assert result["status"] == "release check declared"
    row, = result["mandatory_changes"]
    assert {key: row[key] for key in ROW} == ROW


def test_independent_rows(tmp_path):
    """CAP-MIG-021-01: distinguish mixed declarations."""
    path = write(tmp_path, {"id": "zero", "blocking": True, "source_tests": []}, ROW)
    result = reader.release_checks(path, ["pytest tests/test_a.py"])
    a, b = result["mandatory_changes"]
    assert a["status"] == reader.NO_CHECK and a["blocking"] is True
    assert b["status"] == result["status"] == reader.DECLARED
    assert not a["explicitly_selected"]["source_tests"]


def test_exact_detection(tmp_path):
    """CAP-MIG-021-01: credit exact detection separately."""
    assert selection(tmp_path, ROW["detection"]) == {
        "paths": ["scripts/a.py"], "source_tests": [], "detection": True}


def test_different_arguments(tmp_path):
    """CAP-MIG-021-01: help is not detection."""
    assert selection(tmp_path, "python3 ./scripts/a.py --help") == {
        "paths": ["scripts/a.py"], "source_tests": [], "detection": False}


def test_pytest_file_selection(tmp_path):
    """CAP-MIG-021-01: explicit test targets."""
    result = selection(tmp_path, "python3 -m pytest -p no:cacheprovider -q tests/test_b.py::test_one",
                       "pytest './tests/test_a.py'")
    assert result["source_tests"] == ROW["source_tests"]


def test_incidental_mentions(tmp_path):
    """CAP-MIG-021-01: no inference from arbitrary text."""
    result = selection(tmp_path, "git hash-object scripts/a.py", "echo tests/test_a.py",
                       "python3 scripts/b.py.bak scripts/a.py", "pytest -k tests/test_a.py",
                       "pytest tests/test_a.py --collect-only", "pytest # tests/test_b.py",
                       "python3 scripts/a.py && true", "pytest 'tests/test_a.py", "pytest -q")
    assert result == {"paths": [], "source_tests": [], "detection": False}


def test_no_process_or_write(tmp_path, monkeypatch):
    """CAP-MIG-021-06: read-only even for shell text."""
    def fail(*args, **kwargs):
        pytest.fail("attempted to run a command")
    path = write(tmp_path, dict(ROW, detection="echo hi | cat"))
    before = path.read_bytes()
    for obj, key in ((subprocess, "Popen"), (subprocess, "run"), (os, "system")):
        monkeypatch.setattr(obj, key, fail)
    reader.release_checks(path, ["echo hi | cat"])
    assert path.read_bytes() == before and list(tmp_path.iterdir()) == [path]


def test_invalid_shape(tmp_path):
    """CAP-MIG-021-05: malformed data is not absence."""
    for row in (dict(ROW, source_tests="a.py"), dict(ROW, blocking="false"), {}, dict(ROW, paths=[1])):
        with pytest.raises(ValueError):
            reader.release_checks(write(tmp_path, row), [])


def test_cli_json(tmp_path, capsys):
    """CAP-MIG-021-01: repeatable validation argument."""
    path = write(tmp_path, ROW)
    assert reader.main([str(path), "--validation", ROW["detection"], "--validation", "pytest tests/test_b.py"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["mandatory_changes"][0]["explicitly_selected"]["source_tests"] == ["tests/test_b.py"]


def test_cli_unreadable(tmp_path):
    """CAP-MIG-021-05: missing spec is an error."""
    with pytest.raises(SystemExit) as error:
        reader.main([str(tmp_path / "missing")])
    assert error.value.code == 2
