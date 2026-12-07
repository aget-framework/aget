# Release Handoff — AGET v3.39.0

**Date**: 2026-12-07 (candidate record date; the GitHub Release object records the publication date). Previous release: v3.38.0. Publication is evidenced by the annotated tag `v3.39.0` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.39.0^{commit}'`; a file inside the tagged commit cannot name it.

## Release Summary

From v3.38.0 in one hop, deploy local friction capture and a ranked review: a marked friction report is recorded in the member's own repository under a durable capture ID, sorted there by its owner, and read by the fleet's supervisor as a ranked review that names every member it could not read. The core ships the two scripts and the specification (`specs/AGET_FRICTION_SPEC.md` v1.1.0); all 13 templates ship the capture hook wired in `.claude/settings.json`, the core and all 13 templates ship the sorting skill; the supervisor template ships the weekly friction review procedure. Nothing leaves the principal's fleet by default.

## Context for External Fleets

The supervisor's migration kit is copied from `scripts/migration_kit/` in the core clone, as for v3.38.0; it is unchanged in this release and is not installed by a template upgrade. Its batch procedure is `sops/SOP_fleet_migration.md`, whose Wave-0 Supervisor Self-Upgrade takes the release as a parameter (`RELEASE_VERSION=3.39.0`). Set the real source and target releases explicitly; the kit supplies no default.

The friction review needs one owner act per fleet before it can read as complete: the first review runs with `--baseline` and reads INCOMPLETE by design. The review is the supervisor template's weekly friction review; a supervisor that is not built from the template copies that section into its own review procedure.

## Script Deployment

| Recipient | Deploy from the pinned core or template tree | Verify |
|---|---|---|
| Core, all 13 templates, every member | `scripts/capture_friction.py` and `scripts/friction_review_ext.py`, copied together (same bytes everywhere; M-3.39-1) | sha256 `a2449eb77c68d6d3b9458ab75153ca6a896dfda3dbc9adbe8304ca27ece0e6ab` and `cfb007060596ce42934b5e3ab1662126063b0f7321b6dc0dda73754691629aa2` |
| Every template, and every member that wants capture | `.claude/settings.json` UserPromptSubmit command `python3 "$CLAUDE_PROJECT_DIR/scripts/capture_friction.py"` (M-3.39-2) | One hook only: stop if another capture command already handles the event, and review it first |
| Core, every template and member | `.claude/skills/aget-record-friction/SKILL.md` (M-3.39-3) | The file exists; it names the `friction_review_ext.py triage` command |
| Supervisor and supervisor template | the weekly friction review in `sops/SOP_fleet_coordination.md` (M-3.39-4) | An inventory, a custody root outside every repository, `--baseline` once, two reviews |
| Receiver keeping a customized `scripts/capture_friction.py` | Nothing automatic: the new script lands beside it for a merge by the owner | A member whose `scripts/capture_friction.py` is not the S1 script (the v3.38 hook, a customized hook, or none) stays INCOMPLETE in the review until the S1 script replaces it; the review reads the hook file, and checks the harness configuration only with `hook_receipts: true`, and then under any event, so moving the command to another event later goes unnoticed |

Core changes alone do not establish delivery in any template repository. Use the corresponding published template tree for receiver template payloads and preserve local extensions.

## Breaking Changes

No public interface removal is declared. Behaviour: members that adopt the new settings record captures in `sessions/friction_captures.md` and decisions in `.aget/logs/friction_ledger.jsonl`; the pre-existing `sessions/FRICTION_LEDGER.md` is read as legacy history and never edited. A clean-tree check reads a member that tracks `sessions/` as dirty after its first capture and first triage until both paths are ignored, or committed only to a repository whose remote stays private to the principal (the capture file holds verbatim notes: never push it to a public remote).

## Removals

No interface removals.

## Deployment Requirements

Python 3 and POSIX file locking. The supervisor review needs read access to each member's repository at the location the inventory declares and one absolute directory, outside every checkout, for the custody record. The core minimum remains Python 3.10+.

## Upgrade Guide

Complete the setup and seeding steps in the [migration message](REMOTE_MIGRATION_MESSAGE_v3.39.0.md#prerequisites-complete-before-seeding) from the supervisor root. Then follow `sops/SOP_fleet_migration.md` Part A and Part B and its Wave-0 Supervisor Self-Upgrade (`RELEASE_VERSION=3.39.0`), and observe the declared Wave-1 soak before Wave 2. After a member is installed, check one capture and one repeated triage on it (the migration message's behavioral smoke) before relying on the review.

## What was shown and what was not

The release candidate's regression tests pass (the guarded full suite, 497 of 497 test files, none failing). A fixture built from each template's published input ran one capture, one repeated triage (counted once) and two reviews on all 13 templates. A real member's supervisor ran the three acceptance cases on fresh copies and once on a real member. The producer wrote these results; they are not receiver acceptance. **Not shown:** hosted CI on the tagged commits, a new instance created from each template by a receiver, the hook on a non-Claude harness, a producer copy proof of the unchanged kit for this release, and any outside fleet's first review.

## Known Items

- The first review of every fleet reads INCOMPLETE by design (owner `--baseline`); the second is the first that can read COMPLETE.
- A member whose `scripts/capture_friction.py` is not the S1 script (the published v3.38 hook, a customized hook, or none) stays INCOMPLETE until the S1 script replaces it. The review classifies the hook file, not the harness: with `hook_receipts: true` in the inventory it also needs an install receipt (`python3 scripts/friction_review_ext.py receipt <member>`, run in the member root once the hook is wired) that matches what it runs and a harness configuration that names the hook under any event; neither shows that a prompt reached it or that it still does after a later change to the settings, so submit one marked prompt after wiring and after any change to the harness settings.
- A member whose legacy ledger `sessions/FRICTION_LEDGER.md` has rows reads INCOMPLETE until each row has an owner-reviewed locator; a member upgraded from the v3.38 hook often has such rows.
- A repeated hook delivery is recognized only when the payload carries an event or message ID; whether the Claude harness's payload does was not established, so treat a repeated prompt as possibly two captures.
- Twelve templates' `.gitignore` listed `.claude/settings.json`; this release un-ignores it in those twelve (the document-processor template never ignored it). A member keeps its own `.gitignore`: a repository you start from a copy will not track the wiring unless you un-ignore it.
- A custody root that is missing, older than a checkpoint or the anchor, or edited makes the review UNAVAILABLE until the owner restores it (`reset` and `rebind` are owner acts that record a reason).
- Before a member's checkout is replaced (a re-clone, or a restore from a committed baseline), stop every session of that member (no capture, no triage) and keep them stopped until the restore is checked: copy `sessions/friction_captures.md`, `.aget/logs/friction_ledger.jsonl` and, when it exists, `sessions/FRICTION_LEDGER.md` aside, run the fleet review, replace the checkout, restore the copies and `cmp` each restored file with its copy. Without the copies the review reads that member UNAVAILABLE (neither the capture file nor a legacy ledger remains) or names only the captures and rows it had seen; text in the legacy ledger outside every `## FRICTION ` row is never counted or fingerprinted by the review, so it is lost with no witness, and so is a capture made after the copy or while a session could still capture.
- Replace the writer of a member still on the published v3.38 hook while no session of that member can capture: that hook creates its ledger without a lock, so two simultaneous first reports can erase one.
- `sessions/FRICTION_LEDGER.md` is ignored in git by all 13 v3.38 templates (their `.gitignore` lists `sessions/`) and is the only copy of the notes the v3.38 hook captured: `git clean -x`, deleting `sessions/` or a re-clone removes it, and a loss before that member's first fleet review has no witness. Copy it aside first, and keep the copy until that review has run.
- `scripts/health_check.py` skipped-check absorption and the 27 non-wind-down checks in a receiver's `tests/test_wave_repairs.py`, deferred to v3.39.0 by `CAP-REL-038-03` in the v3.38.0 notes, are not in this release; it carries to the next one. Off-release receiver copies stay untouched.
- The kit defects in `handoffs/CORRECTIONS_v3.37.0.md` section 2 (rows 1, 2 and 4) and the v3.38.0 known items remain; read `handoffs/RELEASE_HANDOFF_v3.38.0.md` Known Items and `handoffs/CORRECTIONS_v3.38.0.md`.
- Six terms used in the specification (Capture file, Capture ID, Decision log, Legacy ledger, Member inventory, Custody record) are candidates, not yet governed vocabulary.

## Rollback

Never reset or rewrite shared history, and never move published tags. Revert a committed migration with `git revert`. Before commit, restore only the recorded migration path set from the saved baseline. Re-run baseline tests and wake-up, and record ROLLED_BACK or HOLD. Each receiver rolls back to its own recorded baseline; `rollback_ref: v3.38.0` in `DEPLOYMENT_SPEC_v3.39.0.yaml` is release-level metadata. Deleting `sessions/friction_captures.md` is not a rollback: where the member's git directory holds its high-water mark (a checkout that has recorded a capture since it was cloned or replaced), the review reads that member UNAVAILABLE (and the whole review INCOMPLETE) and the hook refuses new captures until the owner repairs it; a fresh, re-cloned or replaced checkout has no mark: it reads UNAVAILABLE when neither the capture file nor a legacy ledger remains, and otherwise INCOMPLETE with each capture a review had already seen named as missing.

## Completion Response

Report the source and target version, baseline and final commits, tree state, paths deployed and extensions preserved. Include one capture and one repeated triage on a member (the capture ID, the counted events), the first and second review verdicts and exit codes, any member read as INCOMPLETE or UNAVAILABLE and why, exact-commit hosted CI where required, and wake-up and wind-down results. Record every refusal verbatim.

## Fleet Action Required

Follow the migration message's setup, the SOP's adoption checks and Part B, and the supervisor's weekly friction review. A receiver receipt is evidence to review; only the producer's acknowledgment closes the loop.

## Pilot Tracking

TO CONFIRM: final core identity, publication, template availability, hosted CI, and the first live pilot receipt. Prior-release closure and the required external receiver receipt, or an explicit release exception, remain separate publication decisions.

## Acknowledgment

Return the completion response with PASS, HOLD or ROLLED_BACK and the reasons. This handoff itself does not establish downstream acceptance.
