#!/usr/bin/env python3
"""Record marked friction locally and print its durable ID for triage.

UserPromptSubmit hook. The prompt continues when capture is unavailable.
Use --self-test to check the marker grammar.
"""
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

# The hook also runs under python -I in a newly materialized template.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from friction_review_ext import CAPTURE, write_capture

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# S1 writes only its own capture file. The pre-S1 sessions/FRICTION_LEDGER.md is history,
# read (never written) by friction_review_ext.py.
LEDGER = os.path.join(REPO, *CAPTURE.parts)

# CAP-FRIC-001-02/03: recall-biased marker. A dropped capture is invisible (worst failure);
# an over-capture is cleaned cheaply at harvest. Verbs note/record/capture/log; noun is
# typo-tolerant (f..r..t..) so "friction"/"firction"/"fricton" all match. The verb prefix is
# load-bearing (CAP-FRIC-001-03): it blocks self-capture of quoted "friction:" text.
MARKER = re.compile(r"(?:note|record|capture|log)\s+f\w*r\w*t\w*\s*:\s*(.*)",
                    re.IGNORECASE | re.DOTALL)



def extract(prompt):
    """Return the verbatim friction text following the marker, or None (CAP-FRIC-001)."""
    m = MARKER.search(prompt)
    if not m:
        return None
    text = m.group(1).strip()
    # If wrapped like "(... note friction: ... )", drop one unbalanced trailing ).
    if text.endswith(")") and text.count("(") < text.count(")"):
        text = text[:-1].rstrip()
    return text or "(marker present but no text followed)"


# Client fields that name one delivered prompt, most specific first. Only these are read: a
# content-derived ID would collapse two genuine identical prompts into one capture, and a
# dropped capture is the worst failure (CAP-FRIC-001-02).
EVENT_ID_FIELDS = ("event_id", "message_id")


def event_id_of(payload):
    """The stable ID the client supplied for this delivery, or None.

    Text and integers are accepted (an integer message ID is common); empty text, booleans,
    floats and containers are ignored so a marked prompt is still captured, without an ID.
    """
    for field in EVENT_ID_FIELDS:
        value = payload.get(field)
        if isinstance(value, bool):
            continue
        if isinstance(value, int):
            value = str(value)
        if isinstance(value, str) and value.strip():
            return value
    return None


def append_entry(note, session, ts, ledger=LEDGER, event_id=None):
    """Keep the existing call signature and return the capture ID for local triage.

    `ledger` names the member: its S1 capture file, or (older callers) its
    sessions/FRICTION_LEDGER.md. Either way the capture goes to the S1 capture file.
    """
    path = Path(ledger).resolve()
    if path.parent.name == "sessions":
        root = path.parent.parent
    elif path.parts[-len(CAPTURE.parts):] == CAPTURE.parts:
        root = path.parents[len(CAPTURE.parts) - 1]
    else:
        raise ValueError(f"not a member capture path: {ledger}")
    return write_capture(root, note, session, ts, event_id)


def self_test():
    """V-FRIC-001: verb variant + typo captured; no-verb quoted text rejected."""
    cases = [
        ("note friction: X", True),
        ("record friction: own-repo Edit prompted", True),
        ("record firction: typo still caught", True),   # typo-tolerant noun
        ("CAPTURE FRICTION: case-insensitive", True),
        ('he said "friction: foo" in passing', False),  # no verb prefix → not captured
        ("just a normal prompt", False),
    ]
    failures = []
    for prompt, should_match in cases:
        got = extract(prompt) is not None
        if got != should_match:
            failures.append(f"  {prompt!r}: expected match={should_match}, got {got}")
    if failures:
        print("V-FRIC-001 FAIL:\n" + "\n".join(failures))
        return 1
    print("V-FRIC-001 PASS (6/6: verb variants + typo captured; no-verb noise rejected)")
    return 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0  # malformed input: never block (CAP-FRIC-001 contract)
    if not isinstance(payload, dict) or not isinstance(payload.get("prompt"), str):
        return 0
    note = extract(payload["prompt"])
    if note is None:
        return 0  # no marker: silent pass
    session = str(payload.get("session_id") or "unknown")
    ts = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    try:
        key = append_entry(note, session, ts, event_id=event_id_of(payload))
    except (OSError, ValueError) as error:
        # The prompt continues, but the refusal must be visible: stdout enters the session.
        print(f"[friction-capture] UNAVAILABLE, NOT logged: {error}")
        print(f"[friction-capture] UNAVAILABLE: {error}", file=sys.stderr)
        return 0
    # UserPromptSubmit stdout enters the assistant's context — confirm capture so the
    # assistant knows it is logged (CAP-FRIC-001-04 backstop awareness).
    print(f"[friction-capture] logged to {CAPTURE} (status: new, capture-id: {key}) @ {ts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
