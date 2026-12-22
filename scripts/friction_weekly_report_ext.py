"""Render the weekly friction decision report for the Principal from one ranked review (V340-27).

Input: the JSON that `friction_review_ext.py review <inventory>` prints (the exit code 2 of an
INCOMPLETE review does not matter here; the JSON carries the status). Output: a dated Markdown
report and a JSON sidecar that next week's report reads as its "previous report".

Sections: cause order with its leverage inputs, coverage with every member that is not COMPLETE
named, pending capture IDs, unresolved historical rows (an earlier item that this review neither
lists nor shows as sorted stays listed as "status unknown"), the change since the previous report, and a dated choice line that
the Principal types beside the report.

Rule (fail closed): the report calls an order a ranking only when the review is COMPLETE by
independent checks (status, member counts, no notices, every member COMPLETE with its lists). Anything
else, including a missing or malformed field, renders as INCOMPLETE: the order is labelled
provisional, every member that was not read is named, and the report says it is not a complete
ranking. A review that is UNAVAILABLE (or carries no ranking at all) renders no order.

It reads the review's JSON only. It never opens a capture file: those are read by frame (byte
length) through `friction_review_ext.py`, never by line. An existing report of the same date is
kept: the Principal may have typed a choice in it, so a different one is refused.

Exit codes: 0 COMPLETE report written; 1 report written for an INCOMPLETE or UNAVAILABLE review;
2 nothing written (unreadable input, or a different report of that date exists).

Usage:
    friction_weekly_report_ext.py render REVIEW.json --date YYYY-MM-DD [--previous PREV.json]
                                  [--draft] [--out-dir DIR]
"""
import argparse
import errno
import hashlib
import json
import math
from datetime import date as _date
from pathlib import Path
import sys

FORMAT = "aget-weekly-friction-report/1"
COMPLETE, INCOMPLETE, UNAVAILABLE = "COMPLETE", "INCOMPLETE", "UNAVAILABLE"
RANK_KEYS = ("cause", "frequency", "reach", "unmitigated_share", "within_reach", "leverage")


def classify(review):
    """COMPLETE only when the independent checks below all agree; UNAVAILABLE when no ranking was produced;
    INCOMPLETE otherwise (including any missing or malformed field)."""
    if not isinstance(review, dict):
        return UNAVAILABLE
    if review.get("status") == UNAVAILABLE or not isinstance(review.get("ranked"), list):
        return UNAVAILABLE
    members = review.get("members")
    expected, complete = review.get("expected_members"), review.get("complete_members")
    checks = (
        review.get("status") == COMPLETE,
        type(expected) is int and type(complete) is int and expected > 0 and complete == expected,
        review.get("issues") == [],
        isinstance(members, list) and len(members) == expected
        and all(isinstance(m, dict) and m.get("status") == COMPLETE and isinstance(m.get("events"), list)
                and m.get("issues") == [] for m in members),
    )
    return COMPLETE if all(checks) else INCOMPLETE


def _checked_date(text):
    try:
        return _date.fromisoformat(text).isoformat()
    except (TypeError, ValueError):
        raise ValueError(f"date must be YYYY-MM-DD, got {text!r}")


def _order(review):
    rows = []
    for row in review.get("ranked") or []:
        if not isinstance(row, dict) or any(k not in row for k in RANK_KEYS):
            raise ValueError("ranked row lacks a leverage input; the review is not readable as a ranking")
        if any(isinstance(row[k], bool) or not isinstance(row[k], (int, float)) or not math.isfinite(row[k])
               for k in RANK_KEYS[1:]):
            raise ValueError(f"ranked row {row['cause']!r} has a leverage input that is not a finite number")
        product = row["frequency"] * row["reach"] * row["unmitigated_share"] * row["within_reach"]
        if not math.isclose(product, row["leverage"], abs_tol=1e-9):
            raise ValueError(f"ranked row {row['cause']!r} has a leverage that is not the product of its inputs")
        rows.append({k: row[k] for k in RANK_KEYS} | {
            "members": list(row.get("members", [])), "classes": dict(row.get("classes", {}))})
    rows.sort(key=lambda r: (-r["leverage"], r["cause"]))
    for n, row in enumerate(rows):
        row["rank"] = 1 if n == 0 else (rows[n - 1]["rank"] if row["leverage"] == rows[n - 1]["leverage"] else n + 1)
        row["tied"] = any(o is not row and o["leverage"] == row["leverage"] for o in rows)
    return rows


def _unlinked(member):
    """The historical rows of one member that no owner-reviewed decision is joined to, as the review names them."""
    return sorted(str(i["unlinked"]) for i in member.get("issues") or [] if isinstance(i, dict) and "unlinked" in i)


def _history(review):
    return [{"member": m.get("member", "(unnamed)"), "row": row}
            for m in sorted((m for m in review.get("members") or [] if isinstance(m, dict)),
                            key=lambda m: str(m.get("member"))) for row in _unlinked(m)]


def _coverage(review):
    members = [m for m in review.get("members") or [] if isinstance(m, dict)]
    rows = []
    for m in members:
        row = {"member": m.get("member", "(unnamed)"), "status": m.get("status", "(absent)")}
        if m.get("reason"):
            row["reason"] = str(m["reason"])
        history = _unlinked(m)
        issues = [i for i in m.get("issues") or [] if not (isinstance(i, dict) and "unlinked" in i)]
        if history:
            row["unresolved_rows"] = len(history)
        if m.get("status") != UNAVAILABLE and not isinstance(m.get("events"), list):
            # without its events nothing of this member was read, whatever status the review gives it
            row.update(status=UNAVAILABLE, reason="the review gives no event list for this member")
        if issues:
            row["issues"] = [i if isinstance(i, str) else json.dumps(i, sort_keys=True) for i in issues]
        rows.append(row)
    return {
        "complete": review.get("complete_members"), "expected": review.get("expected_members"),
        "members": rows,
        "unavailable": sorted(r["member"] for r in rows if r["status"] == UNAVAILABLE),
        "incomplete": sorted(r["member"] for r in rows if r["status"] == INCOMPLETE),
        "notices": [json.dumps(i, sort_keys=True) for i in review.get("issues") or []],
    }


def _pending(review):
    found = []
    for m in review.get("members") or []:
        for event in (m.get("events") or []) if isinstance(m, dict) else []:
            if event.get("status") == "pending":
                found.append({"member": m.get("member", "(unnamed)"), "capture_id": event.get("capture_id")})
    return sorted(found, key=lambda p: (p["member"], str(p["capture_id"])))


def _items(report):
    """(member, id, kind) of every item a report still holds open, `unknown` ones included. A historical row that also
    waits to be sorted is two items: each has its own section."""
    return ({(u["member"], u["id"], u["kind"]) for u in report["unknown"]}
            | {(h["member"], h["row"], "historical row") for h in report["history"]}
            | {(p["member"], p["capture_id"], "pending capture") for p in report["pending"]})


def _unknown(report, previous, review):
    """Earlier open items that this review neither lists nor shows as sorted. An item is sorted only when its own event
    says so or its member reads COMPLETE; a member that was read in part, or not at all, proves nothing."""
    if previous is None:
        return []
    complete, done = set(), set()
    if report["state"] != UNAVAILABLE:
        complete = {m["member"] for m in report["coverage"]["members"] if m["status"] == COMPLETE}
        done = {(m.get("member"), e.get("capture_id")) for m in review.get("members") or [] if isinstance(m, dict)
                for e in m.get("events") or [] if e.get("status") == "sorted"}
    return [{"member": member, "id": ident, "kind": kind}
            for member, ident, kind in sorted(_items(previous) - _items({**report, "unknown": []}), key=str)
            if member not in complete and (member, ident) not in done]


def _check_previous(previous, report):
    if not isinstance(previous, dict) or previous.get("format") != FORMAT:
        raise ValueError("previous report is not an aget-weekly-friction-report/1 sidecar")
    missing = [k for k in ("date", "state", "order", "pending", "history", "unknown", "coverage", "report_id")
               if k not in previous]
    if missing:
        raise ValueError(f"previous report lacks {', '.join(missing)}")
    if previous["date"] >= report["date"]:
        raise ValueError(f"previous report ({previous['date']}) is not earlier than this one ({report['date']})")


def _order_change(previous, report):
    gone = [name for name, r in (("previous", previous), ("this", report)) if r["state"] == UNAVAILABLE]
    if gone:
        return [f"Cause order not compared: {' and '.join(gone)} review UNAVAILABLE."]
    lines = []
    before = {r["cause"]: r for r in previous["order"]}
    now = {r["cause"]: r for r in report["order"]}
    for cause in sorted(now.keys() | before.keys()):
        b, n = before.get(cause), now.get(cause)
        if b is None:
            lines.append(f"{cause}: new, rank {n['rank']}, leverage {n['leverage']:g}.")
        elif n is None:
            lines.append(f"{cause}: no longer in the order (was rank {b['rank']}, leverage {b['leverage']:g}).")
        elif (b["rank"], b["leverage"]) != (n["rank"], n["leverage"]):
            lines.append(f"{cause}: rank {b['rank']} -> {n['rank']}, leverage {b['leverage']:g} -> {n['leverage']:g}.")
    lead_b = [r["cause"] for r in previous["order"] if r["rank"] == 1]
    lead_n = [r["cause"] for r in report["order"] if r["rank"] == 1]
    if lead_b != lead_n:
        lines.append(f"Leading cause: {', '.join(lead_b) or 'none'} -> {', '.join(lead_n) or 'none'}.")
    return lines


def _open_item_change(previous, report):
    lines, before, now = [], _items(previous), _items(report)
    lines += [f"New {kind}: {member} {ident}." for member, ident, kind in sorted(now - before, key=str)]
    lines += [f"Sorted {kind}: {member} {ident}." for member, ident, kind in sorted(before - now, key=str)]
    was = {(u["member"], u["id"], u["kind"]) for u in previous["unknown"]}
    for name in sorted({u["member"] for u in report["unknown"] if (u["member"], u["id"], u["kind"]) not in was}):
        count = sum(u["member"] == name for u in report["unknown"])
        lines.append(f"Status unknown: {count} earlier open item(s) of {name}, not seen in this review and not shown "
                     "as sorted.")
    return lines


def _coverage_change(previous, report):
    if UNAVAILABLE in (previous["state"], report["state"]):
        return []  # one review has no member list; the state line above says so
    lines = []
    before = {m["member"]: m for m in previous["coverage"]["members"]}
    now = {m["member"]: m for m in report["coverage"]["members"]}
    for name in sorted(before.keys() | now.keys()):
        b, n = before.get(name), now.get(name)
        if b is None or n is None:
            lines.append(f"Coverage: {name} {'is new in' if b is None else 'is no longer in'} the review.")
        elif b["status"] != n["status"]:
            lines.append(f"Coverage: {name} {b['status']} -> {n['status']}.")
        elif (b.get("reason"), b.get("issues")) != (n.get("reason"), n.get("issues")):
            lines.append(f"Coverage: {name} is still {n['status']}, for a different reason; see its detail.")
    if previous["coverage"]["notices"] != report["coverage"]["notices"]:
        lines.append(f"Review notices changed: {len(previous['coverage']['notices'])} -> "
                     f"{len(report['coverage']['notices'])}; see the coverage section.")
    return lines


def _change(report, previous):
    if previous is None:
        return {"previous": None, "lines": ["no previous report"]}
    lines = []
    if previous["state"] != report["state"]:
        lines.append(f"Review state: {previous['state']} -> {report['state']}.")
    if previous["state"] != COMPLETE or report["state"] != COMPLETE:
        lines.append("Caution: at least one of the two reports is not COMPLETE; differences below may "
                     "reflect coverage, not evidence.")
    lines += _order_change(previous, report) + _open_item_change(previous, report) + _coverage_change(previous, report)
    if not lines or all(line.startswith("Caution") for line in lines):
        lines.append("No change in the cause order, pending IDs, historical rows or coverage since the previous report.")
    return {"previous": {"date": previous["date"], "report_id": previous["report_id"],
                         "state": previous["state"]}, "lines": lines}


def build(review, date, previous=None, draft=False, note=None):
    state = classify(review)
    report = {
        "format": FORMAT, "date": _checked_date(date), "draft": bool(draft), "note": note, "state": state,
        "report_id": hashlib.sha256(json.dumps(review, sort_keys=True).encode()).hexdigest()[:12],
        "reason": str(review["reason"]) if isinstance(review, dict) and review.get("reason") else None,
        "order": _order(review) if state != UNAVAILABLE else [],
        "coverage": _coverage(review if isinstance(review, dict) else {}),
        "pending": _pending(review) if state != UNAVAILABLE else [],
        "history": _history(review) if state != UNAVAILABLE else [],
    }
    if previous is not None:
        _check_previous(previous, report)
    report["unknown"] = _unknown(report, previous, review)
    report["change"] = _change(report, previous)
    return report


def _cell(text):
    """Text of a review inside a Markdown table cell or list line: one line, no column break."""
    return " ".join(str(text).split()).replace("|", "/")


def _open(report, kind):
    return [f"- {_cell(u['member'])}: `{_cell(u['id'])}` (listed earlier; not seen in this review, status unknown)"
            for u in report["unknown"] if u["kind"] == kind]


def _pct(x):
    return "<1%" if 0 < x < 0.01 else f"{x:.0%}"


def render(report):
    state, out = report["state"], []
    tag = "DRAFT · " if report["draft"] else ""
    out.append(f"# {tag}Weekly friction decision report · {report['date']}")
    out.append("")
    out.append(f"Report ID `{report['report_id']}` · review state **{state}**")
    out.append("")
    if report.get("note"):
        out.append(f"> Note: {report['note']}")
        out.append("")
    cov = report["coverage"]
    if state == COMPLETE:
        out.append(f"> Review COMPLETE: {cov['complete']} of {cov['expected']} members read, no notices.")
    elif state == INCOMPLETE:
        out.append(f"> **INCOMPLETE REVIEW: {cov['complete']} of {cov['expected']} members read cleanly; "
                   f"{len(cov['notices'])} review notice(s). "
                   "The order below is provisional and is NOT a complete ranking. Do not choose a cause from "
                   "it without reading the coverage section.**")
    else:
        out.append("> **REVIEW UNAVAILABLE: no ranking was produced. Nothing below is a cause order.**")
        if report["reason"]:
            out.append(f"> Reason: {report['reason']}")
    out.append("")
    if state == COMPLETE:
        out.append("## Cause order")
    elif state == INCOMPLETE:
        out.append("## Provisional cause order (INCOMPLETE; not a complete ranking)")
    else:
        out.append("## Cause order: none (review UNAVAILABLE)")
    out.append("")
    if state != UNAVAILABLE:
        if report["order"]:
            out.append("Leverage = frequency × reach × unmitigated share × within-reach share. A structural-healthy "
                       "observation may be affirmed or calibrated, never routed to removal.")
            out.append("")
            out.append("| Rank | Cause | Leverage | Frequency | Reach | Unmitigated | Within reach | Classes | Members |")
            out.append("|---:|---|---:|---:|---:|---:|---:|---|---|")
            for r in report["order"]:
                rank = f"{r['rank']}{' (tie)' if r['tied'] else ''}"
                if state == INCOMPLETE:
                    rank += " provisional"
                out.append(f"| {rank} | {_cell(r['cause'])} | {r['leverage']:g} | {r['frequency']} | {r['reach']} | "
                           f"{_pct(r['unmitigated_share'])} | {_pct(r['within_reach'])} | "
                           f"{_cell(', '.join(f'{k} {v}' for k, v in sorted(r['classes'].items())))} | "
                           f"{_cell(', '.join(r['members']))} |")
        else:
            out.append("No sorted friction events were counted.")
        out.append("")
    out.append("## Coverage")
    out.append("")
    out.append(f"Members read cleanly: {cov['complete']} of {cov['expected']}.")
    if cov["unavailable"]:
        out.append(f"UNAVAILABLE (not read, not counted as zero): {', '.join(cov['unavailable'])}.")
    if cov["incomplete"]:
        out.append(f"INCOMPLETE (read with issues): {', '.join(cov['incomplete'])}.")
    out.append("")
    if cov["members"]:
        out.append("| Member | Status | Detail |")
        out.append("|---|---|---|")
        for m in cov["members"]:
            parts = [m["reason"]] if m.get("reason") else list(m.get("issues", []))
            if m.get("unresolved_rows"):
                parts.append(f"{m['unresolved_rows']} unresolved historical row(s), listed below")
            detail = "; ".join(parts)
            out.append(f"| {_cell(m['member'])} | {_cell(m['status'])} | {_cell(detail)} |")
        out.append("")
    for notice in cov["notices"]:
        out.append(f"- Review notice: `{notice}`")
    if cov["notices"]:
        out.append("")
    out.append("## Pending capture IDs (reported, not yet sorted)")
    out.append("")
    if report["pending"]:
        out.extend(f"- {_cell(p['member'])}: `{_cell(p['capture_id'])}`" for p in report["pending"])
    elif not _open(report, "pending capture"):
        out.append("None." if state != UNAVAILABLE else "Not readable (review UNAVAILABLE).")
    out.extend(_open(report, "pending capture"))
    out.append("")
    out.append("## Unresolved historical rows (from before the capture file; not ranked)")
    out.append("")
    if report["history"]:
        out.extend(f"- {_cell(h['member'])}: `{_cell(h['row'])}`" for h in report["history"])
    elif not _open(report, "historical row"):
        out.append("None." if state != UNAVAILABLE else "Not readable (review UNAVAILABLE).")
    out.extend(_open(report, "historical row"))
    out.append("")
    out.append("## Change since the previous report")
    out.append("")
    prev = report["change"]["previous"]
    if prev:
        out.append(f"Previous report: {prev['date']} (`{prev['report_id']}`, {prev['state']}).")
        out.append("")
    out.extend(f"- {_cell(line)}" for line in report["change"]["lines"])
    out.append("")
    out.append("## Choice (the Principal types this line beside the report)")
    out.append("")
    out.append(f"`Choice · report {report['date']} · id {report['report_id']} · state {state} · "
               "date: ________ · cause acted on: ________ · rank it held: ____`")
    out.append("")
    return "\n".join(out)


def _publish(out_dir, outputs):
    """Create the files that do not exist yet, or none of them. A file that is there is never opened for writing, so a
    choice typed while this runs is safe; one that differs raises FileExistsError. The page a person types into comes
    last, so a failure never removes it."""
    if out_dir.exists() and not out_dir.is_dir():
        raise NotADirectoryError(errno.ENOTDIR, "the output folder is a file", str(out_dir))
    out_dir.mkdir(parents=True, exist_ok=True)
    absent = {}
    for path, body in outputs.items():
        if not path.exists():
            absent[path] = body
        elif path.read_text() != body:
            raise FileExistsError(errno.EEXIST, "a different report exists", str(path))
    made = []
    try:
        for path, body in sorted(absent.items(), key=lambda item: item[0].suffix == ".md"):
            with open(path, "x") as handle:
                made.append(path)
                handle.write(body)
    except BaseException:
        for path in made:
            if absent[path].startswith(path.read_text()):   # only what this run wrote, never a line typed since
                path.unlink()
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    draw = commands.add_parser("render", help="Render the weekly report from a review's JSON")
    draw.add_argument("review", type=Path)
    draw.add_argument("--date", required=True, help="Report date, YYYY-MM-DD")
    draw.add_argument("--previous", type=Path, help="Sidecar JSON of the previous week's report")
    draw.add_argument("--draft", action="store_true", help="Label the report DRAFT")
    draw.add_argument("--note", help="One line shown under the title (for example, that the input is a fixture)")
    draw.add_argument("--out-dir", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        review = json.loads(args.review.read_text())
        previous = json.loads(args.previous.read_text()) if args.previous else None
        if args.previous and previous is None:
            raise ValueError("previous report is not an aget-weekly-friction-report/1 sidecar")
        report = build(review, args.date, previous, args.draft, args.note)
        text = render(report)
    except (OSError, ValueError) as error:
        print(f"UNAVAILABLE: {error}", file=sys.stderr)
        return 2
    except (AttributeError, KeyError, TypeError) as error:
        print(f"UNAVAILABLE: the review or the previous report has an unexpected shape "
              f"({type(error).__name__}: {error})", file=sys.stderr)
        return 2
    stem = f"weekly_friction_report_{report['date']}"
    outputs = {args.out_dir / f"{stem}.md": text,
               args.out_dir / f"{stem}.json": json.dumps(report, indent=2, sort_keys=True) + "\n"}
    try:
        _publish(args.out_dir, outputs)
    except FileExistsError as error:
        print(f"REFUSED: {error.filename} exists and differs; it may hold a typed choice. Move it, or pass another "
              "--out-dir.", file=sys.stderr)
        return 2
    except (OSError, ValueError) as error:
        print(f"UNAVAILABLE: {error}", file=sys.stderr)
        return 2
    print(f"{args.out_dir / (stem + '.md')} ({report['state']})")
    return 0 if report["state"] == COMPLETE else 1


if __name__ == "__main__":
    sys.exit(main())
