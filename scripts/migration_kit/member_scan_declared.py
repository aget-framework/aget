#!/usr/bin/env python3
"""Read what security scan a member's own CI declares. Read only: it runs nothing (CAP-MIG-021).

The migration kit's fixed `VALIDATION` commands run no member security scan, so a member can read as migrated and fail
its own CI on the next push (v3.39.0 did, on bandit B324). This reader does one part of the answer: it reads the jobs
and steps of a member's `.github/workflows/*.yml` and reports each scan they declare, with the thresholds, exclusions
and whether a finding can fail the job. A member that declares no scan reads `no scan declared`, which is a different
result from a scan that passed, and from `scan not known` (no scan was found and a workflow file could not be read).
It does not run the member's command, and it does not hold a migration on a scan.

That a finding cannot fail the job is said when the scan's own line settles it (`|| true`). That it can is said only
for bandit and trivy, whose exit rules are read here, and only in a plain script: commands one after another, joined
by `&&` or `||`. In a script with a condition, loop, function, group, substitution, `set` or `exec`, in another shell
than bash or sh, and for a value from a variable or a `${{ }}` expression, the answer is `not known`; it is never
guessed. Not recognised: a scan behind a script, a reusable workflow or a quoted command substitution, and the `if:`
condition of a step or job.

Usage:
    python3 scripts/migration_kit/member_scan_declared.py MEMBER_ROOT [--json]

Exit codes: 0 report printed (including `no scan declared`); 2 MEMBER_ROOT is not a directory.

Standalone on purpose: no import of prepare_launch.py, so `VALIDATION` and the allowed-commands list are untouched.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

NO_SCAN = "no scan declared"
DECLARED = "scan declared"
UNKNOWN = "scan not known"
NOT_KNOWN = "not known"

COMMANDS = ("bandit", "pip-audit", "safety", "semgrep", "gitleaks", "trivy")
ACTIONS = {"gitleaks/gitleaks-action": "gitleaks", "aquasecurity/trivy-action": "trivy",
           "github/codeql-action/analyze": "codeql", "pycqa/bandit-action": "bandit"}
_LEVELS = {1: "low", 2: "medium", 3: "high"}
_EXPRESSION = re.compile(r"\$\{\{.*?\}\}", re.S)
_VARIES = re.compile(r"[$`]")          # an expression, a shell variable or a substitution: the text does not hold the value
# a script that uses one of these as a command, or a parenthesis, is not plain: its exit status is not read
_NOT_PLAIN = {"if", "then", "elif", "else", "fi", "while", "until", "for", "select", "do", "done", "case", "esac",
              "function", "{", "}", "!", "coproc", "set", "shopt", "trap", "exec", "eval", "source", ".", "return", "exit"}
_HEREDOC = re.compile(r"<<-?[ \t]*(?:'([^'\n]+)'|\"([^\"\n]+)\"|\\?([A-Za-z0-9_.-]+))")
# options of a runner (uv, pipx, sudo, env) that take a value
_RUNNER_VALUES = {"--with", "--from", "--python", "-p", "--spec", "--group", "--extra", "--project", "--directory", "-u",
                  "--user", "-g"}
# bandit options that take a value: the report's name for the value (None: read over, so it is not taken for a flag)
_BANDIT_VALUES = {"-x": "exclude", "--exclude": "exclude", "-s": "skip", "--skip": "skip", "-t": "tests",
                  "--tests": "tests", "-c": "config", "--configfile": "config", "--ini": "config", "-b": "baseline",
                  "--baseline": "baseline", "--severity-level": "severity", "--confidence-level": "confidence",
                  "-f": None, "--format": None, "-o": None, "--output": None, "-n": None, "--number": None,
                  "-a": None, "--aggregate": None, "-p": None, "--profile": None, "--msg-template": None}


def _closing(script: str, i: int) -> int:
    """The index after the `)` that closes the substitution whose `(` is at `i`, quotes and nesting read; -1 if none."""
    depth, quote = 0, ""
    while i < len(script):
        c = script[i]
        if c == "\\" and quote != "'":
            i += 1
        elif quote == "'":
            quote = "" if c == "'" else quote
        elif c == '"':
            quote = "" if quote else '"'
        elif script[i:i + 2] == "$(" and quote:
            i = _closing(script, i + 1)
            if i < 0:
                return -1
            continue
        elif not quote:
            quote = "'" if c == "'" else ""
            depth += (c == "(") - (c == ")")
            if depth == 0:
                return i + 1
        i += 1
    return -1


def shell_commands(script: str) -> list[tuple[int, list[str], str]]:
    """The simple commands of a shell script: (line offset, words, the operator that ends it). Quotes, comments, line
    continuations and here-document bodies are read as the shell reads them; nothing is expanded or run."""
    out: list[tuple[int, list[str], str]] = []
    words: list[str] = []
    word: list[str] | None = None
    bodies: list[tuple[str, bool]] = []
    i = line = 0
    start = None
    n = len(script)

    def end_word():
        nonlocal word
        if word is not None:
            words.append("".join(word))
            word = None

    def end_command(op):
        nonlocal words, start
        end_word()
        if words:
            out.append((start or 0, words, op))
        elif out and op != "\n":
            out.append((line, [], op))
        words, start = [], None

    while i < n:
        c = script[i]
        if c in " \t\r":
            end_word()
            i += 1
            continue
        if c == "\n":
            end_command("\n")
            i, line = i + 1, line + 1
            for tag, dash in bodies:
                while i < n:
                    stop = script.find("\n", i)
                    stop = n if stop < 0 else stop
                    text = script[i:stop]
                    i, line = min(stop + 1, n), line + 1
                    if (text.lstrip("\t") if dash else text) == tag:
                        break
            bodies = []
            continue
        if c == "#" and word is None:
            while i < n and script[i] != "\n":
                i += 1
            continue
        if script[i:i + 2] == "((":      # arithmetic: `<<` is a shift there, not a here-document
            stop = _closing(script, i)
            if stop > 0 and script[stop - 2:stop] == "))" and not re.search(r"\$\((?!\()|`", script[i:stop]):
                word, line = [*(word or []), script[i:stop]], line + script.count("\n", i, stop)
                start = line if start is None else start
                i = stop
                continue
        if c in ";&|()" and not (c == "&" and script[i - 1:i] in ("<", ">")) and script[i:i + 2] != "&>":
            op = script[i:i + 2] if script[i:i + 2] in ("&&", "||", ";;", "|&") else c
            end_command(op)
            i += len(op)
            continue
        if start is None:
            start = line
        here = _HEREDOC.match(script, i) if c == "<" and script[i:i + 3] != "<<<" else None
        if here:
            end_word()
            bodies.append((next(g for g in here.groups() if g), here.group(0).startswith("<<-")))
            i = here.end()
            continue
        if word is None:
            word = []
        if c == "\\":
            if script[i + 1:i + 2] == "\n":
                line += 1
                if not word:
                    word = None
            else:
                word.append(script[i + 1:i + 2])
            i += 2
            continue
        if c in "'\"":
            i += 1
            while i < n and script[i] != c:
                if c == '"' and script[i] == "\\" and script[i + 1:i + 2] in ('"', "\\", "$", "`", "\n"):
                    i += 1
                    if script[i] == "\n":
                        line, i = line + 1, i + 1
                        continue
                elif c == '"' and script[i:i + 2] == "$(" and (stop := _closing(script, i + 1)) > 0:
                    word.append(script[i:stop])      # a quoted substitution keeps its own quotes; it is not read
                    line, i = line + script.count("\n", i, stop), stop
                    continue
                line += script[i] == "\n"
                word.append(script[i])
                i += 1
            i += 1
            continue
        if script[i:i + 3] == "<<<":
            word.append("<<<")
            i += 3
            continue
        word.append(c)
        i += 1
    end_command("")
    return out


def _scanner(words: list[str]) -> tuple[str, list[str]] | None:
    """(tool, its arguments) when the command starts a scanner."""
    words, runner = list(words), False
    while words:
        lead = next((k for k in (["uvx"], ["pipx", "run"], ["uv", "run"], ["uv", "tool", "run"], ["poetry", "run"],
                                 ["hatch", "run"], ["time"], ["sudo"], ["env"], ["exec"], ["command"])
                     if words[:len(k)] == k), None)
        if lead:
            words, runner = words[len(lead):], True
            if lead == ["command"] and re.match(r"-[a-zA-Z]", words[0] if words else ""):
                if re.search("[vV]", words[0]):
                    return None          # `command -v` asks where a program is; it does not run it
                words.pop(0)
        elif words[0] in ("if", "while", "until", "!", "then", "do", "else", "elif", "{") \
                or re.match(r"[A-Za-z_][A-Za-z0-9_]*=", words[0]):
            words.pop(0)
        elif runner and words[0].startswith("-"):
            del words[:2 if words[0] in _RUNNER_VALUES else 1]
        else:
            break
    if len(words) > 2 and re.fullmatch(r"(?:.*/)?python[0-9.]*", words[0]) and words[1] == "-m":
        words = words[2:]
    if not words:
        return None
    tool, args = words[0].rsplit("/", 1)[-1].split("@", 1)[0].split("==", 1)[0].replace("pip_audit", "pip-audit"), words[1:]
    if tool not in COMMANDS or (tool == "safety" and args[:1] not in (["check"], ["scan"])):
        return None
    if any(a in ("--version", "--help", "-h") for a in args):
        return None
    if "<<<" in args:                    # what follows is the scanner's input, not an option
        del args[args.index("<<<"):args.index("<<<") + 2]
    return tool, args


def _can_fail(commands: list[tuple[int, list[str], str]], at: int) -> bool | str:
    """Whether a nonzero exit of command `at` fails the step, under the runner's own `bash -e`. What follows the command
    in its own `&&`/`||` list can settle that it does not, in any script; that it does is said only for a plain one."""
    op, k = commands[at][2], at
    if "exec" in commands[at][1]:
        return NOT_KNOWN                 # nothing after a replaced shell runs
    fails = op in ("\n", ";", "")
    while op in ("&&", "||", "|", "|&") and k + 1 < len(commands) and commands[k + 1][1]:
        k += 1
        words = commands[k][1]
        if op == "||":
            if words[0] in ("true", ":", "echo") or words[:2] == ["exit", "0"]:
                return False if commands[k][2] not in ("&&", "||", "|", "|&") else NOT_KNOWN
            # a bare `exit` keeps the scan's own status; any other number than 0 fails; a variable is not read
            fails = words[0] == "exit" and (len(words) == 1 or (
                words[1].isascii() and words[1].isdigit() and int(words[1]) % 256 != 0)) and k == at + 1 \
                and commands[k][2] not in ("|", "|&")
            break
        op = commands[k][2]
    for n, (_, words, end) in enumerate(commands):
        read = n == at + 1 and commands[at][2] == "||" and words[:1] == ["exit"]
        if end in ("(", ")", ";;", "&") or (words and words[0] in _NOT_PLAIN and not read):
            return NOT_KNOWN
    return True if fails else NOT_KNOWN


def _bandit_options(args: list[str]) -> dict:
    """Severity and confidence floors, exclusions, skips, selected tests, configuration and baseline of one call."""
    lists: dict[str, list[str]] = {"exclude": [], "skip": [], "tests": []}
    single: dict[str, str | None] = {"config": None, "baseline": None, "severity": None, "confidence": None}
    counts, unknown, exit_zero, i = {"l": 0, "i": 0}, False, False, 0
    while i < len(args):
        a, value = args[i], None
        i += 1
        if a == "--":
            break
        if a.startswith("--") and "=" in a:
            a, value = a.split("=", 1)
        elif re.match(r"-[xstcbfonap].", a):
            a, value = a[:2], a[2:].removeprefix("=")
        if a in _BANDIT_VALUES:
            if value is None and i < len(args):
                value, i = args[i], i + 1
            name = _BANDIT_VALUES[a]
            if name in lists:
                lists[name] += [p for p in (value or "").split(",") if p]
            elif name:
                single[name] = value
        elif a == "--exit-zero":
            exit_zero = True
        elif re.fullmatch(r"-[rliqvd]+", a):
            counts = {k: counts[k] + a.count(k) for k in counts}
        elif _VARIES.search(a) and (a.startswith("-") or _VARIES.match(a)):
            unknown = True           # it can hold any option

    def floor(name, count):
        said = single[name]
        if unknown or (said and _VARIES.search(said)):
            return NOT_KNOWN
        return {"all": "low"}.get(said, said) if said else _LEVELS[min(max(count, 1), 3)]

    return {"severity_floor": floor("severity", counts["l"]), "confidence_floor": floor("confidence", counts["i"]),
            **lists, "config": single["config"], "baseline": single["baseline"], "exit_zero": exit_zero}


def _trivy_options(named: dict[str, str]) -> dict:
    """Trivy's declared policy. It exits 0 on findings unless an exit code is set."""
    code = named.get("exit-code", "0").strip()
    lists = {k: [p.strip() for key in keys for p in named.get(key, "").split(",") if p.strip()]
             for k, keys in (("severities", ("severity",)), ("exclude", ("skip-dirs", "skip-files")))}
    return {**lists, "can_fail": NOT_KNOWN if _VARIES.search(code) else code not in ("0", "")}


def _long_options(args: list[str]) -> dict[str, str]:
    named = {}
    for k, a in enumerate(args):
        if a.startswith("--"):
            name, eq, value = a[2:].partition("=")
            named[name] = value if eq else (args[k + 1] if k + 1 < len(args) else "")
        elif a in ("-s",) and k + 1 < len(args):
            named["severity"] = args[k + 1]
    return named


def _entry(tool: str, args: list[str], named: dict[str, str] | None, can_fail) -> dict:
    """The reported fields of one scan. `named` is an action's inputs; None means a command line."""
    entry: dict = {"tool": tool}
    if can_fail is True and any(_VARIES.match(a) for a in args):
        can_fail = NOT_KNOWN         # an argument from a variable can hold an option such as --exit-zero
    if tool == "bandit" and named is None:
        options = _bandit_options(args)
        if options.pop("exit_zero"):
            can_fail = False
        entry.update(options)
    elif tool == "bandit":           # its action's inputs are not read; its command's options are
        entry.update(severity_floor=NOT_KNOWN, confidence_floor=NOT_KNOWN, exclude=[], skip=[], config=None)
        can_fail = can_fail and NOT_KNOWN
    elif tool == "trivy":
        options = _trivy_options(_long_options(args) if named is None else named)
        own = options.pop("can_fail")
        if own is False and any(_VARIES.match(a) for a in args):
            own = NOT_KNOWN
        can_fail = False if own is False or can_fail is False else (can_fail if own is True else own)
        entry.update(options)
    else:
        can_fail = can_fail and NOT_KNOWN        # whether findings fail it depends on its own options or settings
    entry["blocking"] = can_fail
    return entry


def _get(node, key: str):
    if isinstance(node, yaml.MappingNode):
        for k, v in node.value:
            if isinstance(k, yaml.ScalarNode) and k.value == key:
                return v
    return None


def _soft(node) -> bool | str:
    """`continue-on-error` of a step or job: True, False, or not known (an expression)."""
    value = _get(node, "continue-on-error")
    if not isinstance(value, yaml.ScalarNode):
        return False
    return NOT_KNOWN if _EXPRESSION.search(value.value) else value.value.strip().lower() == "true"


def _other_shell(*nodes) -> bool:
    """Whether the step, or a `defaults: run:` of its job or workflow, names a shell other than plain bash or sh."""
    step, *owners = nodes
    for shell in (_get(step, "shell"), *(_get(_get(_get(o, "defaults"), "run"), "shell") for o in owners)):
        if shell is not None:
            return not (isinstance(shell, yaml.ScalarNode) and shell.value.strip() in ("bash", "sh"))
    return False


def _steps(root):
    """(job, step) of every step, by the workflow's own structure; a bare `steps:` list is read as one job."""
    jobs = _get(root, "jobs")
    units = [v for _, v in jobs.value] if isinstance(jobs, yaml.MappingNode) else []
    for unit in [*units, root]:
        steps = _get(unit, "steps")
        if isinstance(steps, yaml.SequenceNode):
            for step in steps.value:
                yield unit, step


def scan_workflow_text(text: str, name: str = "workflow.yml") -> list[dict]:
    """Every scan the workflow declares, one dict per scanner call. Raises yaml.YAMLError when it is not YAML."""
    found = []

    def add(line, entry, soft):
        if True in soft:
            entry["blocking"] = False
        elif NOT_KNOWN in soft and entry["blocking"] is not False:
            entry["blocking"] = NOT_KNOWN
        found.append({"file": name, "line": line, **entry})

    root = yaml.compose(text, Loader=yaml.SafeLoader)
    for job, step in _steps(root):
        soft = (_soft(job), _soft(step))
        uses, run = _get(step, "uses"), _get(step, "run")
        if isinstance(uses, yaml.ScalarNode):
            action = uses.value.strip().split("@", 1)[0].lower()
            if action in ACTIONS:
                inputs = _get(step, "with")
                named = {k.value: v.value for k, v in inputs.value
                         if isinstance(k, yaml.ScalarNode) and isinstance(v, yaml.ScalarNode)} \
                    if isinstance(inputs, yaml.MappingNode) else {}
                add(uses.start_mark.line + 1, {**_entry(ACTIONS[action], [], named, True), "command": uses.value}, soft)
        if isinstance(run, yaml.ScalarNode):
            # to the shell reader an expression is part of one word: its blanks, quotes and operators are not the shell's
            commands = shell_commands(_EXPRESSION.sub(
                lambda m: re.sub(r"[^A-Za-z0-9_.${}-]", "_", m.group(0)), run.value))
            for at, (offset, words, _) in enumerate(commands):
                hit = _scanner(words)
                if hit:
                    line = run.start_mark.line + 1 + (offset + 1 if run.style == "|" else 0)
                    can_fail = NOT_KNOWN if _other_shell(step, job, root) else _can_fail(commands, at)
                    add(line, {**_entry(*hit, None, can_fail), "command": " ".join(words)}, soft)
    return found


def declared_scans(member_root: Path) -> dict:
    """The member's declared scans: `scan declared`, `no scan declared` or `scan not known`, plus each scan found."""
    wf_dir = Path(member_root) / ".github" / "workflows"
    scans: list[dict] = []
    unreadable: list[str] = []
    if wf_dir.is_dir():
        for p in sorted([*wf_dir.glob("*.yml"), *wf_dir.glob("*.yaml")]):
            try:
                scans += scan_workflow_text(p.read_text(encoding="utf-8"), p.name)
            except (OSError, UnicodeDecodeError, yaml.YAMLError, RecursionError) as exc:
                unreadable.append(f"{p.name}: {exc.__class__.__name__}")
    return {"member_root": str(member_root), "status": DECLARED if scans else UNKNOWN if unreadable else NO_SCAN,
            "workflows_dir_present": wf_dir.is_dir(), "scans": scans, "unreadable": unreadable}


def _render(rep: dict) -> str:
    out = [f"{rep['member_root']}: {rep['status']}"]
    for s in rep["scans"]:
        extra = ""
        if s["tool"] == "bandit":
            extra = (f" severity>={s['severity_floor']} confidence>={s['confidence_floor']}"
                     f" exclude={','.join(s['exclude']) or '-'} skip={','.join(s['skip']) or '-'}")
        word = {True: "blocking", False: "NON-BLOCKING"}.get(s["blocking"], "blocking not known")
        out.append(f"  {s['file']}:{s['line']} {s['tool']} {word}{extra}")
    out += [f"  unreadable: {u}" for u in rep["unreadable"]]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Report the security scan a member's own CI declares (read only).")
    ap.add_argument("member_root", type=Path)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if not args.member_root.is_dir():
        print(f"not a directory: {args.member_root}", file=sys.stderr)
        return 2
    rep = declared_scans(args.member_root)
    print(json.dumps(rep, indent=2) if args.json else _render(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
