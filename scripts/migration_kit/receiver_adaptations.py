"""Release-owned literal receiver edits. AST inspection detects variants; only an exact line authorizes a write.

No receiver code is imported. Reads and writes use the kit's no-follow primitives. Like the contained writer,
inspection assumes exclusive mutation of the receiver tree. Only the rule's named path is inspected.
"""
import ast
import hashlib
import json
import os
import re
import stat
from pathlib import Path

import copy_isolation as CI
import place_file as PF
import check_receiver_write_scope as WS

RULE_FILE = Path(__file__).with_suffix(".json")
STATES = ("apply", "already", "absent", "variant", "unsafe")
A3_PRIOR_NEW = "    monkeypatch.setattr(wd, 'run_health_process', lambda *args, **kwargs:"
A3_PRIOR_OLD = "    monkeypatch.setattr(wd.subprocess, 'run', lambda *args, **kwargs:"
A3_COMPATIBLE_NEW = "    monkeypatch.setattr(wd if hasattr(wd, 'run_health_process') else wd.subprocess, 'run_health_process' if hasattr(wd, 'run_health_process') else 'run', lambda *args, **kwargs:"


def digest(data):
    return "absent" if data is None else hashlib.sha256(data).hexdigest()


def _signature(line):
    # Complete the rule's lambda prefix solely to parse its setattr selector.
    call = ast.parse(line.strip() + " None)").body[0].value
    if not isinstance(call, ast.Call) or len(call.args) != 3 or not isinstance(call.args[2], ast.Lambda):
        raise ValueError("rule line must be a three-argument call ending in a lambda prefix")
    return tuple(ast.dump(n) for n in (call.func, *call.args[:2]))


def validate_rule(rule):
    if not isinstance(rule, dict) or set(rule) != {"id", "path", "function", "old", "new"}:
        raise ValueError("adaptation rule needs id, path, function, old and new")
    if not all(isinstance(v, str) and v and "\0" not in v for v in rule.values()):
        raise ValueError("adaptation rule fields must be nonempty strings without NUL")
    if not re.fullmatch(r"[\w-]+", rule["id"]) or not rule["function"].isidentifier():
        raise ValueError("invalid adaptation id or function")
    if rule["path"].startswith("/") or any(p in ("", ".", "..") for p in rule["path"].split("/")):
        raise ValueError("adaptation path must be plain and relative")
    if any("\n" in rule[k] or "\r" in rule[k] for k in ("old", "new")) or rule["old"] == rule["new"]:
        raise ValueError("adaptation must replace one distinct literal line")
    if _signature(rule["old"]) == _signature(rule["new"]):
        raise ValueError("adaptation selectors must differ")
    return rule


def load_rules(release, path=None):
    """A missing data file disables adaptations, preserving the pre-adaptation planner's behavior."""
    path = Path(path) if path is not None else RULE_FILE
    kind, raw = PF.read_entry(path.parent, path.name)
    if kind == "absent":
        return []
    if kind != "file":
        raise ValueError("adaptation rules are not a regular file")
    doc = json.loads(raw)
    if not isinstance(doc, dict):
        raise ValueError("adaptation rules must be keyed by release tag")
    for tag, rules in doc.items():
        if not re.fullmatch(r"v\d+\.\d+\.\d+", tag) or not isinstance(rules, list):
            raise ValueError("invalid adaptation release or rule list")
        for rule in rules:
            validate_rule(rule)
        if len({r["id"] for r in rules}) != len(rules) or len({r["path"] for r in rules}) != len(rules):
            raise ValueError("duplicate adaptation id or path")
    return doc.get(release, [])


def classify_bytes(data, rule):
    """Return (state, reason). Exact lines must be the sole selector candidate, in the named top-level function."""
    validate_rule(rule)
    if data is None:
        return "absent", "file absent"
    lines = data.splitlines(keepends=True)
    old, new = rule["old"].encode(), rule["new"].encode()
    olds = [i + 1 for i, line in enumerate(lines) if line.rstrip(b"\r\n") == old]
    news = [i + 1 for i, line in enumerate(lines) if line.rstrip(b"\r\n") == new]
    try:
        tree = ast.parse(data)
    except (SyntaxError, ValueError, UnicodeError):
        return "variant", "source cannot be structurally inspected"
    selectors = {_signature(rule[k]) for k in ("old", "new")}
    # Prior A3 selectors remain candidates: mixed forms must never become an absent/noop edit.
    if rule["id"] == "A3-health-stub-retarget" and rule["new"] == A3_COMPATIBLE_NEW:
        selectors.update(_signature(line) for line in (A3_PRIOR_OLD, A3_PRIOR_NEW))
    candidates = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and len(n.args) >= 2
                  and tuple(ast.dump(x) for x in (n.func, *n.args[:2])) in selectors]
    targets = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
               and n.name == rule["function"]]
    if not (olds or news or candidates):
        return "absent", "no relevant stub at the rule's named path"
    if len(candidates) != 1 or len(targets) != 1 or len(olds) + len(news) != 1:
        return "variant", "several, mixed or nonliteral stub candidates"
    line = (olds or news)[0]
    if not (targets[0].lineno < line <= targets[0].end_lineno) or candidates[0].lineno != line:
        return "variant", "stub is wrapped or outside the named function"
    return ("apply", "one exact legacy stub") if olds else ("already", "already adapted")


def transform(data, rule):
    """Pure bytes-to-bytes edit; retain the selected line's terminator and every other byte. Refuse variants."""
    if classify_bytes(data, rule)[0] != "apply":
        raise ValueError("adaptation requires exactly one old line in the named function")
    lines = data.splitlines(keepends=True)
    for i, line in enumerate(lines):
        body = line.rstrip(b"\r\n")
        if body == rule["old"].encode():
            lines[i] = rule["new"].encode() + line[len(body):]
    return b"".join(lines)


def classify(root, rule):
    """Contained read plus classification, original bytes and full permission mode (never follows links)."""
    validate_rule(rule)
    try:
        kind, data = PF.read_entry(root, rule["path"])
        if kind not in ("file", "absent"):
            raise ValueError(f"target is {kind}, not a regular file")
        mode = None
        if kind == "file":
            pfd = PF._walk(root, rule["path"].split("/")[:-1])
            try:
                info = os.stat(rule["path"].split("/")[-1], dir_fd=pfd, follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("target is not a regular file with one name")
                mode = stat.S_IMODE(info.st_mode)
            finally:
                os.close(pfd)
        state, why = classify_bytes(data, rule)
        return dict(state=state, why=why, data=data, mode=mode)
    except (PF.Refused, OSError, ValueError) as exc:
        return dict(state="unsafe", why=str(exc), data=None, mode=None)


def plan(name, root, rule, stage, dirty=(), conflict=False):
    """Seal fresh evidence and return an explicit item. Scope refusal never grants an adaptation write."""
    found = classify(root, rule)
    # Re-plan the previous exact A3 post-image with its actual old line in the sealed rule.
    # The ordinary transform, prompt, precondition and scope checks then keep one literal contract.
    if (found["state"] == "variant" and rule["id"] == "A3-health-stub-retarget"
            and rule["new"] == A3_COMPATIBLE_NEW):
        previous_rule = dict(rule, old=A3_PRIOR_NEW)
        previous = classify(root, previous_rule)
        if previous["state"] == "apply":
            rule, found = previous_rule, previous
    state, data = found["state"], found["data"]
    why = found["why"]
    if conflict or rule["path"] in dirty:
        why = "conflicting ordinary payload item" if conflict else "adaptation target was dirty at planning"
        op = "adaptation-held"
    else:
        op = "adaptation-" + state
    if state == "apply" and op != "adaptation-held":
        try:
            scope = WS.check(root, [rule["path"]])
            if scope["exit_code"]:
                op, why = "adaptation-held", f"write scope {scope['verdict']}: {scope['reason']}"
        except (OSError, ValueError) as exc:
            op, why = "adaptation-held", f"write scope unreadable: {exc}"
    item = dict(path=rule["path"], op=op, adaptation_state=state, adaptation_rule=rule,
                pre=digest(data) if state != "unsafe" else "unread", adaptation_mode=found["mode"],
                why=f"{name}: {rule['id']}: {state}: {why}")
    if state != "unsafe":
        base = f"adaptations/{name}/{rule['id']}"
        CI.contained_write(stage, base + ".pre", data if data is not None else b"")
        CI.contained_write(stage, base + ".json", json.dumps(rule, sort_keys=True).encode())
        item.update(adaptation_stage=str(stage), adaptation_preimage=base + ".pre", adaptation_rulefile=base + ".json",
                    post=digest(transform(data, rule)) if state == "apply" else digest(data))
    return item


def expected(item):
    """Recompute from sealed original bytes and the sealed rule; a supplied post digest alone proves nothing."""
    rule = validate_rule(item["adaptation_rule"])
    stage = item["adaptation_stage"]
    rk, raw = PF.read_entry(stage, item["adaptation_rulefile"])
    pk, pre = PF.read_entry(stage, item["adaptation_preimage"])
    if rk != "file" or pk != "file" or json.loads(raw) != rule or item["path"] != rule["path"]:
        raise ValueError("sealed adaptation evidence differs from the item")
    pre = None if item["pre"] == "absent" and pre == b"" else pre
    if digest(pre) != item["pre"] or classify_bytes(pre, rule)[0] != item["adaptation_state"]:
        raise ValueError("sealed adaptation pre-image digest or classification differs")
    return transform(pre, rule) if item["op"] == "adaptation-apply" else pre


def precondition(root, item):
    """Launch/rehearsal gate: held outcomes refuse; every readable target must still equal its sealed pre-image."""
    if item["op"] in ("adaptation-held", "adaptation-variant", "adaptation-unsafe"):
        return item["why"]
    try:
        expected(item)
        current = classify(root, item["adaptation_rule"])
        if current["state"] == "unsafe" or digest(current["data"]) != item["pre"] or current["mode"] != item["adaptation_mode"]:
            return f"{item['path']}: adaptation pre-image or mode changed since preparation"
        if item["op"] == "adaptation-apply" and WS.check(root, [item["path"]])["exit_code"]:
            return f"{item['path']}: adaptation write scope now refuses"
    except (KeyError, OSError, ValueError, PF.Refused) as exc:
        return f"{item['path']}: adaptation evidence cannot be verified: {exc}"
    return None


def emulate(root, receiver):
    """Mechanically apply the same transformation in a rehearsal copy, preserving full mode."""
    items = [i for i in receiver.get("items", []) if i["op"].startswith("adaptation-")]
    other_edits = ({x["path"] for key in ("renames", "amendments") for x in receiver.get(key, [])}
                   | set(receiver.get("extra_carriers", [])))
    for item in items:
        if item["path"] in other_edits:
            raise ValueError(f"{item['path']}: another rehearsal edit conflicts with the exact adaptation")
        why = precondition(root, item)
        if why:
            raise ValueError(why)
    for item in items:
        if item["op"] == "adaptation-apply":
            CI.contained_write(root, item["path"], expected(item), mode=item["adaptation_mode"])
    return [i["path"] for i in items if i["op"] == "adaptation-apply"]


def execution_missing(receiver, suite):
    """A passing regression comparison is insufficient: each adapted test must actually pass its call phase."""
    passed = set(suite.get("passed", []))
    return [f"{i['path']}::{i['adaptation_rule']['function']}" for i in receiver.get("items", [])
            if i["op"] == "adaptation-apply"
            and f"{i['path']}::{i['adaptation_rule']['function']}" not in passed]
