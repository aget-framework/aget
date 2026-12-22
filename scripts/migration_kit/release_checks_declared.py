"""Describe a release's checks and their explicit selection in validation commands.

Read-only, no imports from launch tooling. Selection is syntactic evidence only.
It cannot establish test collection, transitive imports, digest verification or success.
release_test_plan() names, for one receiver, the pytest command of each release test it holds (CAP-MIG-021).
Use --validation once per command. Output is JSON even for an empty release.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shlex

import yaml

NO_CHECK = "no release check declared"
DECLARED = "release check declared"
# A test path the kit may put in an instruction: a .py file under tests/, plain name characters, no `..`, no leading `-`.
TEST_PATH = re.compile(r"tests/(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\.py")
TEST_COMMAND = "python3 -m pytest -p no:cacheprovider -q "
# The item operations after which the receiver holds the release's own bytes of the path.
DELIVERED = {"write", "write-upstream", "write-delivered", "noop", "verify"}


class _UniqueKeys(yaml.SafeLoader):
    """Safe loading that refuses a mapping with the same key twice: YAML would keep the last one and drop the first."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            if isinstance(key, yaml.ScalarNode):
                if key.value in seen:
                    raise ValueError(f"line {key.start_mark.line + 1}: the key {key.value!r} appears twice")
                seen.add(key.value)
        return super().construct_mapping(node, deep)


def _holds(item: dict) -> bool:
    """Whether the receiver holds the release's lines of this path when the tests run: its bytes were delivered, or
    its own copy is merged with them. A path the release removed (`noop`, already absent) is not held."""
    if item["op"] in ("hold", "merged"):
        return item.get("kind") == "authored"
    if item["op"] == "noop":
        return item.get("pre") != "absent"
    return item["op"] in DELIVERED


def _targets(command: str) -> set[str]:
    """Recognize direct Python scripts and explicit pytest files or node IDs.

    Decline complex shell text, broad suites and unfamiliar pytest option forms.
    Never infer execution from a filename appearing in an argument or comment.
    """
    if any(c in command for c in ";&|<>\n`$"):
        return set()
    try:
        words = shlex.split(command, comments=True)
    except ValueError:
        return set()
    if not words:
        return set()
    if words[0] in ("python", "python3"):
        if words[1:3] == ["-m", "pytest"]:
            words = words[2:]
        elif len(words) > 1 and words[1].endswith(".py") and not words[1].startswith("-"):
            return {words[1].removeprefix("./")}
        else:
            return set()
    if words[0] != "pytest":
        return set()
    targets = set()
    args = iter(words[1:])
    for word in args:
        if word == "-p":
            next(args, None)
        elif word in ("-q", "-v", "-x", "-vv", "--disable-warnings"):
            continue
        elif word.startswith("-"):
            return set()
        else:
            path = word.partition("::")[0].removeprefix("./")
            if path.endswith(".py"):
                targets.add(path)
    return targets


def _strings(row: dict, key: str) -> list[str]:
    values = row.get(key, [])
    if not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values):
        raise ValueError(f"{row['id']} expects a list of nonempty strings for {key}")
    return values


def release_checks(spec: Path, validation: list[str]) -> dict:
    """release_checks_text() of a specification file."""
    return release_checks_text(Path(spec).read_text(encoding="utf-8"), validation)


def release_checks_text(text: str, validation: list[str]) -> dict:
    """Read mandatory rows, retaining detection-only rows even without source tests."""
    loader = _UniqueKeys(text)
    try:
        data = loader.get_single_data()
    finally:
        loader.dispose()
    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise ValueError("expected a deployment mapping")
    rows = data.get("mandatory_changes", [])
    if not isinstance(rows, list):
        raise ValueError("expected a mandatory_changes list")
    selected = set().union(*(_targets(command) for command in validation))
    commands = {command.strip() for command in validation}
    changes = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip():
            raise ValueError("expected a mandatory change with an id")
        paths = _strings(row, "paths")
        tests = _strings(row, "source_tests")
        detection = row.get("detection", "")
        digests = row.get("payload_sha256", {})
        blocking = row.get("blocking")
        if blocking is not None and not isinstance(blocking, bool):
            raise ValueError(f"{row['id']} expects a boolean blocking flag")
        if not isinstance(detection, str) or not isinstance(digests, dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in digests.items()
        ):
            raise ValueError(f"{row['id']} invalid detection command or digest mapping")
        changes.append({
            "id": row["id"], "blocking": blocking, "paths": paths,
            "payload_sha256": digests, "source_tests": tests, "detection": detection,
            "status": DECLARED if tests else NO_CHECK,
            "explicitly_selected": {
                "paths": [p for p in paths if p in selected],
                "source_tests": [p for p in tests if p in selected],
                "detection": bool(detection.strip()) and detection.strip() in commands,
            },
        })
    status = DECLARED if any(c["source_tests"] for c in changes) else NO_CHECK
    return {"status": status, "mandatory_changes": changes}


def release_test_plan(report: dict, items: list[dict], outside=lambda path: "not part of this receiver's payload") -> dict:
    """Split the release's declared source tests, for one receiver, into `run` (path, change, command) and `not_run`
    (path, change, reason). `items` are the receiver's packet items; nothing is run or granted here. `outside(path)`
    answers for a test with no item: None when the receiver already holds the release's copy, else the reason."""
    by_path = {i["path"]: i for i in items}
    run, not_run, seen = [], [], set()
    for change in report["mandatory_changes"]:
        for path in change["source_tests"]:
            if path in seen:
                continue
            seen.add(path)
            row = {"path": path, "change": change["id"]}
            if not TEST_PATH.fullmatch(path):
                not_run.append({**row, "reason": "not a plain test file path under tests/"})
                continue
            item = by_path.get(path)
            if item is None:
                reason = outside(path)
            else:
                reason = None if _holds(item) else f"this receiver does not hold the release's copy ({item['op']})"
            if reason:
                not_run.append({**row, "reason": reason})
            else:
                run.append({**row, "command": TEST_COMMAND + path})
    return {"status": report["status"], "run": run, "not_run": not_run}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--validation", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        result = release_checks(args.spec, args.validation)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
