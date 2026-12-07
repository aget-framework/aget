# Migration Message: v3.38.0 to v3.39.0

**Date**: 2026-12-07 (candidate record date; the GitHub Release object records the publication date)
**From**: AGET Framework Manager
**To**: Remote Fleet Supervisors
**Target Version**: 3.39.0
**Previous Release**: v3.38.0
**Migration Path**: v3.38.0 to v3.39.0 in one kit run. Earlier versions must reconcile the intervening handoffs first (v3.37.1 and v3.37.0 members: migrate to v3.38.0 first, then to v3.39.0; one-hop routes from them were not examined for this release).
**Breaking Changes**: No public interface removal; the behaviour changes are disclosed below.
**Release identity**: Publication is evidenced by the annotated tag `v3.39.0` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.39.0^{commit}'`; a file inside the tagged commit cannot name it.
**Currency note**: Read this message and any corrections from the producer's main branch, not the version tag. Check release availability and the final tag's peeled commit before acting.
**Corrections probe (verbatim; the corrections file is a post-tag artifact and cannot exist at the tag)**: run exactly, from the supervisor root, with `<core-clone>` the verified core checkout of Prerequisite 1 (the producer's repository, not the supervisor's own)

```bash
git -C <core-clone> fetch origin main && git -C <core-clone> show origin/main:handoffs/CORRECTIONS_v3.39.0.md
```

Stop if the fetch fails. Only when the fetch succeeded and the error says the path does not exist in `origin/main` of `<core-clone>` does absence mean no correction has been filed; otherwise apply every row on top of the tag payload.

## Migration Target

Verify the annotated core tag `v3.39.0` and its GitHub Release object; read the peeled commit with `git rev-parse 'v3.39.0^{commit}'`, and verify the corresponding template tag for each receiver. Stop if release identity cannot be verified.

## What's New in v3.39.0

- **Local friction capture.** `scripts/capture_friction.py` records a marked friction report verbatim in the member's `sessions/friction_captures.md` under a durable capture ID; a repeated delivery of one event recovers the first ID when its payload carries an event or message ID, and an ID reused with a different body is refused (UNAVAILABLE).
- **Sorting.** `scripts/friction_review_ext.py triage <capture-id> <value-class> <cause>` records the owner's decision in `.aget/logs/friction_ledger.jsonl`. The same decision repeated counts once; a correction names the revision it replaces.
- **Ranked review.** `scripts/friction_review_ext.py review <inventory>` ranks the open causes across a supervisor's members, lists pending capture IDs, and names every member it could not read (UNAVAILABLE) with the whole review INCOMPLETE (exit 2). The first review of a fleet is an owner act (`--baseline`) and reads INCOMPLETE; a custody record kept outside every member checkout names anything later missing.
- **All 13 templates** ship the capture hook wired in `.claude/settings.json`; the core and all 13 templates ship the sorting skill `.claude/skills/aget-record-friction/SKILL.md`; the supervisor template adds the weekly friction review to `sops/SOP_fleet_coordination.md`.
- **Specification**: `specs/AGET_FRICTION_SPEC.md` v1.1.0 (CAP-FRIC-005-04, -05; CAP-FRIC-007-01 to -08).

## Retained from v3.38.0

The supervisor migration kit, zero-day release-age default, typed per-act authority, adoption checks, batch procedure and close-out gate are unchanged. Read `handoffs/RELEASE_HANDOFF_v3.38.0.md` Known Items and `handoffs/CORRECTIONS_v3.38.0.md` before upgrading; their limits carry forward.

## Breaking Changes

No public interface removal. Behaviour: a member that adopts the settings records captures in `sessions/friction_captures.md` and decisions in `.aget/logs/friction_ledger.jsonl`, and `sessions/FRICTION_LEDGER.md` is read as legacy history and never edited. In a member that tracks `sessions/`, the first capture adds the capture file and the first triage changes the decision log, so a clean-tree check reads the member as dirty until both paths are ignored, or committed only to a repository whose remote stays private to the principal (the capture file holds verbatim notes: never push it to a public remote). A member whose `scripts/capture_friction.py` is not the S1 script (the published v3.38 hook, a customized hook, or none) keeps its member INCOMPLETE in the review until the S1 script replaces it. The review classifies the hook file, not the harness: only `hook_receipts: true` also requires an install receipt (`receipt <member>`, run in the member root once the hook is wired) that matches what it runs and a harness configuration that names the hook under any event, and neither shows that a prompt reached it or that it still does after a later change to the settings, so submit one marked prompt after wiring and after any change to the harness settings. A member whose legacy ledger has rows reads INCOMPLETE until each has an owner-reviewed locator. A hook already wired for the same event is reviewed by its owner and is not overwritten; the new script lands beside a customized `scripts/capture_friction.py` for a merge.

## Deployment Requirements

Python 3 and POSIX file locking on every member and on the supervisor. The kit is copied from the pinned core tree into the supervisor as for v3.38.0 and installs its declared dependencies (`scripts/migration_kit/requirements.txt`). The review needs read access to each member's checkout and one absolute directory outside every repository for the custody record.

## Upgrade Guide

### Requirement

The `python3` your supervisor session uses must import PyYAML and pytest (the kit runs both); check with `python3 -c "import yaml, pytest"`.

### Prerequisites (complete before seeding)

Run these from the supervisor root. Replace `<core-clone>` with the core checkout at its verified release tree.

1. Verify release identity: `git -C <core-clone> cat-file -t v3.39.0` must read `tag`; read the peeled commit with `git -C <core-clone> rev-parse 'v3.39.0^{commit}'` and check out that exact commit. Verify the corresponding template tags too. Save the supervisor's baseline commit and test run before any change.
2. Physically copy the whole kit into the supervisor at `scripts/migration_kit/`, saving any installed kit outside this destination first so the copy replaces the whole directory:

   ```bash
   mkdir -p scripts
   cp -R <core-clone>/scripts/migration_kit scripts/
   ```

3. Review or declare `.aget/adoption_policy.json` (skew limits, `min_release_age_days`, `wave1_soak`) before running the skew check. Obtain the verified GitHub Release `publishedAt` date in your receiver timezone before deciding to adopt.
4. Commit the exact production register bytes at `.aget/fleet/FLEET_STATE.yaml` before choosing `register_pin`; stop on a dirty or unpinned register. Set `.aget/migration_target.json` with `"from": "3.38.0"`, `"to": "3.39.0"`, the committed `register_pin`, `pinned_members`, and the `framework_root` folder holding `aget/` and the template clones (both release tags available). Keep different source versions in separate batches.
5. Run `python3 scripts/migration_kit/check_fleet_skew.py --json` against the configured target before creating a ledger or upgrading the supervisor; stop on BLOCKED or UNAVAILABLE.
6. Create the active ledger `data/v339_ledger/records.json` containing `{}` if it does not exist; preserve an existing ledger and its history:

   ```bash
   mkdir -p data/v339_ledger
   if [ ! -e data/v339_ledger/records.json ]; then
       printf '{}\n' > data/v339_ledger/records.json
   fi
   ```

### Seed before any launch

Seed every earlier ledger that exists in `data/` and then the active ledger, from the supervisor root:

```bash
for old in v335 v336 v337 v338; do
    if [ -e "data/${old}_ledger/records.json" ]; then
        python3 scripts/migration_kit/record_authority.py --archive-ledger "data/${old}_ledger/records.json"
    fi
done
python3 scripts/migration_kit/record_authority.py --archive-ledger data/v339_ledger/records.json
```

Repeat for any other earlier ledger that exists. Commit the archive and ledgers before launches. If a refusal ends `repair or move it out of the data folder`, complete prerequisite 6 and seed again.

### Continue the migration

In `sops/SOP_fleet_migration.md`, complete the remaining **Set up once per release** rows, the batch-folder paragraph and **The migration's record** under **Kit Batch Procedure**, and **Part A — per-release inputs**. After seeding and before any Wave-1 work, follow **Wave Sequencing / Wave-0 Supervisor Self-Upgrade** steps 1 to 3, then Part B, and observe the declared Wave-1 soak before Wave 2.

#### v3.39.0 notes for Part B

- At B8, verify the version pin against `3.39.0`; the kit changes only the root `@aget-version` line, so record the unchanged `@aget-canonical-specs` pin for its separate reviewed update.
- `.claude/settings.json` is a protected path: apply the hook through the attended protected-file step, once, and stop if another capture command already handles `UserPromptSubmit`.
- A member with its own `scripts/capture_friction.py` receives the new script beside it for a merge; do not copy it from the tag tree by hand.
- A member still on the published v3.38 hook: replace both scripts while no session of that member can capture (that hook creates its ledger without a lock, so two simultaneous first reports can erase one).
- A member started from a v3.38 template has `sessions/FRICTION_LEDGER.md` ignored in git (all 13 templates' `.gitignore` files list `sessions/`), and it is the only copy of the notes its v3.38 hook captured: `git clean -x`, deleting `sessions/` or a re-clone removes it, and a loss before the first fleet review has no witness. Copy it aside first, and keep the copy until that review has run.
- Set up the friction review once per fleet after the members are installed (see the supervisor template's weekly friction review).

## Behavioral Smoke

Record a pre-migration baseline (`python3 -m pytest tests/ -q`) per member before applying any payload. Run rows 1 to 4 in an independent copy of the member (`cp -R <member> <copy>` for a member whose `.git` is a directory: the copy keeps its own git directory and its untracked files such as `.claude/settings.json`; never `git worktree add`, and never a member whose `.git` is a file, because a linked worktree's captures and decisions go to the real member's main worktree), with a new empty state directory and a new custody root for each run: they add a capture and a decision that a real review would count. Remove the copy afterwards. Then, per member, after the payload:

| # | Payload feature | Probe (run this) | Expected |
|---|---|---|---|
| 1 | M-3.39-1, M-3.39-2 (writer and hook) | `printf '%s' '{"prompt":"record friction: smoke","event_id":"s1"}' \| python3 scripts/capture_friction.py` from the member root with `CLAUDE_PROJECT_DIR` set to it | one line `logged to sessions/friction_captures.md (status: new, capture-id: <32 hex>)` |
| 2 | M-3.39-1 (repeat is one event) | the same command again with the same `event_id` | the same capture-id; the capture file still holds one entry |
| 2b | M-3.39-2 (hook wiring) | in a harness session opened in the copy, submit the prompt `record friction: wired` | the session shows a `[friction-capture] logged to sessions/friction_captures.md (status: new, capture-id: <32 hex>)` line, and the capture file holds a second entry |
| 3 | M-3.39-3 (sorting) | `python3 scripts/friction_review_ext.py triage <capture-id> structural-healthy approval`, twice | the decision recorded once; its revision printed |
| 4 | M-3.39-4 (review) | with `AGET_FRICTION_STATE` set to a new empty directory, `python3 scripts/friction_review_ext.py receipt m` run once in the copy, an `inventory.json` such as `{"fleet":"smoke","hook_receipts":true,"members":[{"name":"m","location":"."}]}` and a new custody root outside the repository: `python3 scripts/friction_review_ext.py review inventory.json --custody <root> --baseline`, then without `--baseline` | first INCOMPLETE (exit 2), second COMPLETE (exit 0) for a member whose `scripts/capture_friction.py` is the S1 script and that has no legacy ledger rows |
| 5 | no new failures | `python3 -m pytest tests/ -q` | no failure that the baseline did not have |

## Migration Kit: Shown and Not Shown

The kit is unchanged in this release. The payload was exercised by a fixture built from each template's published input (13 of 13) and by a real fleet member's supervisor on fresh copies and once on a real member; it was not run through the kit on a producer copy for this release. Each receiving supervisor proves the upgrade again on its own copies at adoption. Producer evidence never counts as receiver acceptance.

## Known Gaps

- The first review of every fleet reads INCOMPLETE by design; trust the second.
- A custody root that is missing, older than a checkpoint or the anchor, or edited makes the review UNAVAILABLE until the owner restores it; `reset --reason CODE` archives the old record and logs the reason, and `rebind --reason CODE` re-establishes a lost checkpoint and leaves a gap every review reports; both are owner acts.
- The hook is wired for the Claude harness's per-prompt event; no conformance test exists for other harnesses.
- `scripts/health_check.py` skipped-check absorption and the 27 non-wind-down checks in a receiver's `tests/test_wave_repairs.py`, deferred by `CAP-REL-038-03`, are not in this release.
- A repeated hook delivery is recognized only when the payload carries an event or message ID; whether the Claude harness's payload does was not established.
- Twelve templates' `.gitignore` listed `.claude/settings.json`; those twelve now un-ignore it (the document-processor template never ignored it). A member keeps its own `.gitignore`.
- Before a member's checkout is replaced (a re-clone, or a restore from a committed baseline), stop every session of that member (no capture, no triage) and keep them stopped until the restore is checked: copy `sessions/friction_captures.md`, `.aget/logs/friction_ledger.jsonl` and, when it exists, `sessions/FRICTION_LEDGER.md` aside, run the fleet review, replace the checkout, restore the copies and `cmp` each restored file with its copy. Without the copies the review reads that member UNAVAILABLE (neither the capture file nor a legacy ledger remains) or names only the captures and rows it had seen; text in the legacy ledger outside every `## FRICTION ` row is never counted or fingerprinted by the review, so it is lost with no witness, and so is a capture made after the copy or while a session could still capture.
- `handoffs/CORRECTIONS_v3.37.0.md` section 2 rows 1, 2 and 4 remain unfixed; use their workarounds. The v3.38.0 known gaps (A8 containment limits, the two open after-run check defects, the single timeout variable, the unchanged `@aget-canonical-specs` pin) carry forward.

## Report Back

Return the release handoff's Completion Response: actual versions, baseline and final commits, status, deployed paths, preserved extensions, the six smoke results (rows 1, 2, 2b, 3, 4 and 5), the first and second review verdicts and exit codes, tests, halt results and exact-commit hosted CI where required. Include refusals verbatim.

## Rollback

Never rewrite shared history or move published tags. Revert committed migration changes with `git revert`; before commit restore only recorded migration paths from the saved baseline. Re-run baseline tests and wake-up, and record ROLLED_BACK or HOLD. Each receiver rolls back to its own recorded baseline; the deployment specification's `rollback_ref: v3.38.0` is release-level metadata.

## Fleet Coordination

Use the SOP's adoption checks, Wave-0 Supervisor Self-Upgrade steps 1 to 3 and Part B, including the declared Wave-1 soak before Wave 2; obtain producer acknowledgment of the receipt.

## References

- `CHANGELOG.md`
- `release-notes/v3.39.0.md`
- `DEPLOYMENT_SPEC_v3.39.0.yaml`
- `handoffs/RELEASE_HANDOFF_v3.39.0.md`
- `specs/AGET_FRICTION_SPEC.md`
- `sops/SOP_fleet_migration.md`
