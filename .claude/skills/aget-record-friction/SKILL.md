---
name: aget-record-friction
description: Sort a locally captured friction report by its durable ID.
---

Read the capture confirmation for the ID. For an older entry in the pre-S1 `sessions/FRICTION_LEDGER.md`, use its reviewed legacy locator from the local review; S1 reads that file as legacy history, and S1 tooling must not edit it. Classify the event as avoidable, structural-healthy, or owed. Ambiguity defaults to owed. Supply a short root-cause code that the principal can recognize without exposing raw note text.

```sh
python3 scripts/friction_review_ext.py triage "$CAPTURE_ID" "$VALUE_CLASS" "$CAUSE"
```

The core command records a local JSONL decision and prints its revision. Repeating the same decision is safe. To correct a decision, inspect the current revision and pass `--replaces "$REVISION"`. Use `--mitigated` for a resolved cause and `--outside-reach` for an action beyond this Aget's reach. For a reviewed historical JSONL entry, supply its exact `--legacy-triage` row locator. Leave ambiguous matches open. Affirm or calibrate structural-healthy controls. Owed entries stay visible for review. The S1 capture file `sessions/friction_captures.md` retains the original note; only the capture hook and this command write it. Do not edit it.
