"""FWK-R034 hold-round prototype: enumerate byte-line losses, never waive them.

Classes are advisory candidates, NOT authorship assertions. No authority parser or
acceptance consumer lives here. A loss remains a D failure for attended G2.2.
"""
import base64
from collections import Counter
import hashlib
import json
import re

SCHEMA = "attended-loss-review/v1"
PIN = re.compile(r"(?:-\s+)?uses:\s+([\w.-]+/[\w./-]+)@[^\s]+(?:\s+#.*)?$")
VERSION = re.compile(r'\s*"version"\s*:\s*"([^"\n]+)"\s*,?\s*$')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def capture(before, base, release):
    return {"schema": SCHEMA, **{key: base64.b64encode(value).decode("ascii") for key, value in (
        ("preimage_b64", before), ("base_b64", base), ("release_b64", release))}}


def _decode(item):
    meta = item["loss_review"]
    if not isinstance(meta, dict) or meta.get("schema") != SCHEMA:
        raise ValueError("unsupported schema")
    try:
        before, base, release = (base64.b64decode(meta[k], validate=True)
                                 for k in ("preimage_b64", "base_b64", "release_b64"))
    except (ValueError, TypeError, KeyError) as e:
        raise ValueError("invalid pre/base/release encoding") from e
    if (sha(before) != item.get("pre") or sha(base) != item.get("base_sha256")
            or sha(release) != item.get("sha256")):
        raise ValueError("pre/base/release digest mismatch")
    return before, base, release


def _root_version(data):
    def unique(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError("duplicate JSON key")
            d[k] = v
        return d
    try:
        obj = json.loads(data, object_pairs_hook=unique)
        return obj.get("version") if isinstance(obj, dict) else None
    except (ValueError, UnicodeError):
        return None


def _hint(path, raw, before, base, release):
    text = raw.decode("utf-8", "replace").strip()
    try:
        raw.decode("utf-8")
    except UnicodeError:
        return "unknown", "non-UTF-8 bytes"
    if path.endswith(".json"):
        m = VERSION.fullmatch(raw.decode())
        versions = [_root_version(x) for x in (base, before, release)]
        matches = [VERSION.fullmatch(x.decode("utf-8", "replace")) for x in before.splitlines()]
        if (m and all(isinstance(v, str) for v in versions) and versions[0] != versions[2]
                and m[1] == versions[1] and sum(bool(x and x[1] == m[1]) for x in matches) == 1):
            return "template-owned-stamp", "root JSON /version candidate; occurrence authorship unproved"
        if m or '"version"' in text:
            return "unknown", "JSON version location/ownership not established"
    if path.startswith(".github/workflows/") and PIN.fullmatch(text):
        action = PIN.fullmatch(text)[1]
        def pins(data):
            return [m.group(0) for raw_line in data.splitlines()
                    if (m := PIN.fullmatch(raw_line.decode("utf-8", "replace").strip())) and m[1] == action]
        old_pins, new_pins = pins(base), pins(release)
        if len(old_pins) == len(new_pins) == 1 and old_pins != new_pins:
            return "template-owned-pin", "same action changed in base/release; step ownership unproved"
        return "general-own-edit", "no unique changed base/release action; ownership unproved"
    in_template = raw in base.splitlines(keepends=True) or raw in release.splitlines(keepends=True)
    if text.startswith("#") and not re.match(r"#\s*version\s*:", text, re.I) and not in_template:
        return "general-own-edit", "ordinary pre-image comment absent from base/release; ownership unproved"
    if (not text or "version" in text.lower() or re.search(r"['\"]?uses['\"]?\s*:", text)
            or in_template):
        return "unknown", "template, payload, formatting, or ownership ambiguity"
    return "general-own-edit", "pre-image line absent from base/release; ownership unproved"


def report(item, working, head_blob, *, root, head_commit, context):
    """One row per lost physical pre-image occurrence (including blank lines and EOLs).

    Exact-byte multiplicities define loss; this does not prove semantic location,
    continuity, or authorship of equal bytes. Repeated identities name an ambiguous
    deficit representative, never a claimed surviving/deleted source occurrence.
    None means known file absence; callers must distinguish unreadable from absent.
    """
    before, base, release = _decode(item)
    if not isinstance(head_commit, str) or not re.fullmatch(r"[0-9a-f]{40,64}", head_commit):
        raise ValueError("HEAD commit unreadable")
    prelines = before.splitlines(keepends=True)
    totals = Counter(prelines)
    have = {where: Counter((data or b"").splitlines(keepends=True))
            for where, data in (("working tree", working), ("HEAD", head_blob))}
    seen, rows = Counter(), []
    for n, raw in enumerate(prelines, 1):
        seen[raw] += 1
        missing = [where for where, counts in have.items() if seen[raw] > counts[raw]]
        if not missing:
            continue
        cls, basis = _hint(item["path"], raw, before, base, release)
        ambiguous = totals[raw] > 1
        if ambiguous:
            cls, basis = "unknown", "repeated byte-line deficit; source occurrence identity unproved"
        line_id = sha(json.dumps([item["path"], item["pre"], n, sha(raw)], separators=(",", ":")).encode())
        rows.append({"line_id": line_id, "pre_line": n, "occurrence": seen[raw],
                     "pre_count": totals[raw], "occurrence_ambiguous": ambiguous,
                     "bytes_sha256": sha(raw), "bytes_b64": base64.b64encode(raw).decode(),
                     "text": raw.decode("utf-8", "replace").removesuffix("\n"),
                     "class": cls, "class_basis": basis, "ownership": "unproved",
                     "missing_from": missing, "decision": "pending",
                     "pre_context": [{"line": k + 1, "text": prelines[k].decode("utf-8", "replace").removesuffix("\n"),
                                      "bytes_b64": base64.b64encode(prelines[k]).decode()}
                                     for k in range(max(0, n - 3), min(len(prelines), n + 2))]})
    if (not isinstance(context, dict) or not isinstance(context.get("aget"), str) or not context["aget"]
            or not isinstance(context.get("attempt"), str) or not context["attempt"]
            or not re.fullmatch(r"[0-9a-f]{64}", context.get("packet_sha256", ""))):
        raise ValueError("receiver/attempt/packet binding unavailable")
    result = {"schema": SCHEMA, "root": str(root), "path": item["path"], "binding": context,
              "pre_sha256": sha(before), "base_sha256": sha(base), "release_sha256": sha(release),
              "working_sha256": sha(working) if working is not None else "absent",
              "head_blob_sha256": sha(head_blob) if head_blob is not None else "absent",
              "head_commit": head_commit, "lines": rows, "automatic_acceptance": False,
              "inspection": {key: base64.b64encode(data).decode() if data is not None else None for key, data in (
                  ("preimage_b64", before), ("base_b64", base), ("release_b64", release),
                  ("working_b64", working), ("head_b64", head_blob))},
              "limit": "byte-line multiplicity, not semantic location or authorship"}
    result["report_sha256"] = sha(json.dumps(result, sort_keys=True, separators=(",", ":")).encode())
    # Derived display lines are excluded from the canonical report hash. They are proposals,
    # not instructions to a receiver and not evidence that the principal accepted anything.
    result["principal_lines"] = [f"G2.2 ACCEPT-LOSS {result['report_sha256']} {r['line_id']}" for r in rows]
    return result


def judge(root, item, blob, working_kind, working, out, head_commit, context):
    if working_kind not in ("file", "absent"):
        out["inconclusive"].append(f"D: {item['path']}: loss review working tree unreadable ({working_kind})")
        return
    try:
        result = report(item, working if working_kind == "file" else None, blob,
                        root=root, head_commit=head_commit, context=context)
    except (ValueError, TypeError, KeyError) as e:
        out["inconclusive"].append(f"D: {item['path']}: loss review invalid ({e})")
        return
    out.setdefault("lost_member_lines", []).append(result)
    if result["lines"]:
        message = (f"{item['path']}: {len(result['lines'])} pre-image line occurrence(s) lost; "
                   "attended per-line accept required")
        out.setdefault("D_loss_review", []).append({"D_index": len(out["D"]), "message": message,
            "path": item["path"], "report_sha256": result["report_sha256"],
            "line_ids": [r["line_id"] for r in result["lines"]]})
        out["D"].append(message)
