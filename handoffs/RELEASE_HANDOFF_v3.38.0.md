# Release Handoff — AGET v3.38.0

**Date**: 2026-11-30. Previous release: v3.37.1. Publication is evidenced by the annotated tag `v3.38.0` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.38.0^{commit}'`; a file inside the tagged commit cannot name it.

## Release Summary

From v3.37.1, v3.37.0, or v3.36.0 in one hop, deploy the wind-down adoption fixes and the migration-kit checks: canonical wind-down absorbs the delivered verified denominator, skipped-check count and pending-work Markdown (A1); the kit recognises an exact, path-bound delivered version (A2), delivers one exact receiver-test adaptation (A3), checks that merged files adopted the release changes (A7), declares an environment-level credential rule for member code on proof copies (A8), restricts superseded-line exemptions to GitHub Actions pins (B1) and keeps the exit code of a hook that closes stdin early (B3), and binds standalone principal `ACCEPT-LOSS` lines at `push_batch.py` when bucket-D byte-line losses (`D_loss_review` / `lost_member_lines`) are the sole after-run failure. Read `release-notes/v3.38.0.md` and `DEPLOYMENT_SPEC_v3.38.0.yaml`. The source for copy lists is the final tag tree; no separate delivered-files manifest is published.

## Context for External Fleets

The supervisor's migration kit is copied from `scripts/migration_kit/` in the core clone. It is not installed by a template upgrade. Its batch procedure is in `sops/SOP_fleet_migration.md` v1.11.0, whose Wave-0 Supervisor Self-Upgrade now takes the release as a parameter (`RELEASE_VERSION=3.38.0`), and its session guide is `scripts/migration_kit/BATCH_SESSION.md`. Set the real source and target releases explicitly; the kit fixes one source and one target per process, and older internal schema and receipt labels do not select the target release.

The tag is cut only after a producer copy proof on real copies of the starting states passes. That proof is producer evidence: each receiving supervisor proves the upgrade again on its own copies at adoption, and producer evidence never counts as receiver acceptance.

## Script Deployment

| Recipient | Deploy from the pinned core or template tree | Verify |
|---|---|---|
| Supervisor | Entire `scripts/migration_kit/` and the current fleet migration SOP | Declared dependencies (`scripts/migration_kit/requirements.txt`); explicit source and target release; adoption policy and skew check; post-apply halt check (SOP Part B step B7a) |
| Receiver using wind-down | `scripts/wind_down.py` from core or templates (same bytes; M-3.38-1) | sha256 `e8342db21bed9c89ad1f3d76780b46b0b633e8d0cc59ed045790dcbf9b97050d`; a local timeout policy other than 120 s needs `AGET_WIND_DOWN_HEALTH_TIMEOUT` set at launch |
| Receiver with an existing `subprocess.run` stub in `tests/test_wave_repairs.py` | Nothing to copy: the kit writes the A3 adaptation (`scripts/migration_kit/receiver_adaptations.json`) only where that file carries the exact line | Bound to the rule's named path, function and exact line; any other line or stub is not adapted |
| Receiver keeping `scripts/capture_friction.py` | Nothing: v3.38 excludes this file from the update | Keep your copy; a fix is planned for a later release |
| Receiver carrying off-release `scripts/health_check.py` (`760f5f363e8e…`) | Nothing: deferred to v3.39.0 (`CAP-REL-038-03`) | Keep receiver copy on `hold`; A3 adapts the `wind_down` stub in `tests/test_wave_repairs.py` so all 30 checks stay green |

Use the corresponding published template tree for receiver template payloads and preserve local extensions. Core changes alone do not establish delivery in any template repository.

## Breaking Changes

No public interface removal is declared. Behaviour change (A6) for plain-v3.37 Agets: after the upgrade, the wind-down health report's `checks_total` excludes skipped checks; they are reported separately as `checks_skipped`.

## Removals

No interface removals.

## Deployment Requirements

Python 3.10+ is the core minimum; the migration kit test-body witness requires Python 3.12+. The kit authority and session tools read Claude Code records. Other command-line tools have no new migration outcome evidence in this release.

## Upgrade Guide

### Requirement

The `python3` your supervisor session uses must import PyYAML and pytest (the kit runs both); check with `python3 -c "import yaml, pytest"`.

Complete the [migration message's setup and seeding steps](REMOTE_MIGRATION_MESSAGE_v3.38.0.md#prerequisites-complete-before-seeding), including adoption policy review, the release-age gate, the skew check and archive seeding, from the supervisor root.

In `sops/SOP_fleet_migration.md`, complete the remaining **Set up once per release** rows (including run root, supervisor name, batch session settings, batch-line prefix and transcripts), the batch-folder paragraph and **The migration's record** under **Kit Batch Procedure**, and **Part A — per-release inputs**. After seeding and before any Wave-1 work, follow **Wave Sequencing / Wave-0 Supervisor Self-Upgrade**, steps 1–3, with `RELEASE_VERSION=3.38.0`, for this supervisor's upgrade. The supervisor does not go through Part B as a member of its own batch. Then start Wave 1 with the pilots and run **Part B — the fixed procedure**, steps B0–B13, in order.

Use the [migration message's v3.38.0 notes for Part B](REMOTE_MIGRATION_MESSAGE_v3.38.0.md#v3380-notes-for-part-b) at their named steps and observe the SOP's declared Wave-1 soak before Wave 2.

## What was shown and what was not

The candidate contains regression tests for these changes. Attach the builder's actual local validation receipt; this handoff does not claim a final-commit test result. The producer copy proof is a release condition, not a shipped file, and it is not receiver acceptance. The Wave-0 procedure in this release ran on a synthetic fixture before the tag, not on a supervisor copy. Hosted CI, public release availability, template tag contents, live receiver acceptance, fleet close-out and Ubuntu 26.04 qualification remain unverified by this release-files build.

## Known Items

- `scripts/capture_friction.py` is not updated by v3.38; keep your copy. A fix is planned for a later release.
- Off-release `scripts/health_check.py` (`760f5f363e8e…`) and the 27 non-wind-down checks in receiver `tests/test_wave_repairs.py` are explicitly deferred to v3.39.0 under `CAP-REL-038-03`: canonical `scripts/health_check.py` does not yet emit `summary.skipped`, so `scripts/health_check.py` remains out of `scripts/migration_kit/delivered_versions.json` (`hold` — receiver copies stay untouched) while the A3 stub adaptation keeps receiver `tests/test_wave_repairs.py` green.
- Three migration-kit defects published in `handoffs/CORRECTIONS_v3.37.0.md` section 2 are not fixed in this release: row 1 (the result census refuses the release's root `conftest.py`), row 2 (the B2 rehearsal does not perform merges) and row 4 (the merge session has no permitted route to a blob id). The workarounds in that table still apply.
- Two kit after-run check defects remain open: a receipt heading containing "attempt", and a denied call's result written before the call, each make the check read INCONCLUSIVE.
- A8 containment is environment-level, not an operating-system file or network sandbox, and assumes a cooperative receiver; evidence forged by hostile member code is outside it. Its five stated exceptions are listed in `DEPLOYMENT_SPEC_v3.38.0.yaml` `known_limitations`. "No outward route" is not established.
- Only `AGET_WIND_DOWN_HEALTH_TIMEOUT` is read for the wind-down health timeout; a receiver's local timeout literal is not carried. Templates ship the A1 bytes without `tests/test_wind_down_delivered_repairs.py`, so template A1 is verified by digest only.
- Members whose CI workflow differs from the template's on Python 3.13 or on the `fail-fast` setting get a one-line fix through their supervisor.
- Receiver-side test exceptions for the B3 hook-exit defect retire after the fix is installed and verified at that receiver, not at publication.
- v3.37.0 known items carry forward unless a v3.38 scope row repairs them; read `handoffs/RELEASE_HANDOFF_v3.37.0.md` Known Items and `release-notes/v3.37.0.md`. In particular, the kit still changes only the root `@aget-version` line and not `@aget-canonical-specs`; the halt check still covers only root `AGENTS.md` and `CLAUDE.md`; scope evidence and its trust limits are unchanged; v3.38 names no repair to the close-authorization guard propagation, so follow `handoffs/CORRECTIONS_v3.35.0.md` rows 4 and 5 until a template tag carries it.

## Rollback

Never reset or rewrite shared history, and never move published tags. Revert a committed migration with `git revert`. Before commit, restore only the recorded migration path set from the saved baseline. Re-run baseline tests and wake-up, and record ROLLED_BACK or HOLD. Each receiver rolls back to its own recorded baseline; the `rollback_ref: v3.37.1` field in `DEPLOYMENT_SPEC_v3.38.0.yaml` is release-level metadata and is not the baseline of a receiver whose recorded baseline is v3.37.0 or v3.36.0. Reverting the supervisor's kit update does not delete its records, durable migration archives or temporary run directories.

## Completion Response

Report the source and target version, baseline and final commits, tree state, paths deployed and extensions preserved. Include actual suite summaries, body skips and inconclusive checks, B7a verdicts, required hosted CI on the exact published commit, the wind-down `checks_total` and `checks_skipped` you observed, and wake-up/wind-down results. Record every refusal verbatim, additional document needed, producer intervention and command handed to the principal. A supervisor also records the target configuration, register pin, batch outcomes, scope evidence retained, separate launch/push prompts, unresolved members and close-out status.

## Fleet Action Required

Follow the migration message's setup and the SOP's adoption checks, **Wave Sequencing / Wave-0 Supervisor Self-Upgrade**, steps 1–3, and Part B, including the declared Wave-1 soak before Wave 2. A receiver receipt is evidence to review; only the producer's acknowledgment closes the loop.

## Pilot Tracking

TO CONFIRM: final core identity, publication, template availability, hosted CI and live pilot receipt. Prior-release closure and the required external receiver receipt or explicit release exception remain separate publication decisions.

## Acknowledgment

Return the completion response with PASS, HOLD or ROLLED_BACK and the reasons. This candidate handoff itself does not establish downstream acceptance.
