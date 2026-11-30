# Migration Message: v3.37.1 / v3.37.0 to v3.38.0

**Date**: 2026-11-28
**From**: AGET Framework Manager
**To**: Remote Fleet Supervisors
**Target Version**: 3.38.0
**Previous Release**: v3.37.1
**Migration Path**: v3.37.1 to v3.38.0, v3.37.0 to v3.38.0, or v3.36.0 to v3.38.0 in one hop (each supervisor chooses its route; on the one-hop route, M-3.37-1 to M-3.37-6 in `DEPLOYMENT_SPEC_v3.37.0.yaml` also apply). Earlier versions must reconcile the intervening handoffs first.
**Breaking Changes**: No public interface removal; disclosed behaviour changes include A6 (wind-down `checks_total`) and the narrowed execution-hook refusal described below.
**Release identity**: Publication is evidenced by the annotated tag `v3.38.0` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.38.0^{commit}'`; a file inside the tagged commit cannot name it.
**Currency note**: Read this message and any corrections from the producer's main branch. Check release availability and the final tag's peeled commit before acting. This build establishes neither.

## Migration Target

Verify the annotated core tag `v3.38.0` and its GitHub Release object; read the peeled commit with `git rev-parse 'v3.38.0^{commit}'`, and verify the corresponding template tag for each receiver. Stop if release identity cannot be verified. Read `handoffs/CORRECTIONS_v3.38.0.md` on the current main branch if it exists; absence means no correction has been filed. No delivered-files manifest is published: use the verified tag tree and `DEPLOYMENT_SPEC_v3.38.0.yaml`.

## What's New in v3.38.0

- Canonical wind-down absorbs the delivered verified denominator, skipped-check count and pending-work Markdown, keeping the v3.37 timeout and process-group cleanup (A1). Core and all 13 templates ship the same `scripts/wind_down.py` bytes.
- The kit recognises an exact, path-bound delivered version before authored-line classification (`delivered_versions.json` registers `scripts/wind_down.py` sha256 `1953be4fcd7b317fc98c71a77c993f5c30d82416840a00fd8e03ca118299b6cb` and `d333a55f122ba622cf30c80d13681076f0ec76d1b43ffc62697b8f3a1eaa371d`); edited neighbours remain held (A2).
- The kit delivers one exact receiver-test adaptation for an existing `subprocess.run` stub; it is not general stub compatibility (A3).
- The after-run check verifies that merged files adopted the release changes, including repair-mode, HEAD and already-adopted baseline handling (A7).
- A declared, environment-level credential rule applies to member code run on proof copies (A8); its limits are under Known Gaps.
- Superseded-line exemptions are restricted to GitHub Actions pins (B1). A hook that closes stdin early keeps its exit code (B3). Standalone principal `ACCEPT-LOSS` records bind to `push_batch.py` when bucket-D byte-line losses (`D_loss_review` / `lost_member_lines`) are the sole after-run failure.
- The SOP's Wave-0 Supervisor Self-Upgrade takes the release as a parameter, `RELEASE_VERSION=3.38.0`.

- **Migration kit**: The execution-hook refusal inherited from v3.36.0 is narrowed: an old-style, yield-only `pytest_runtest_protocol` hookwrapper whose surrounding calls match the kit's zero-argument or item-argument shape can now be proven, including this Aget's tracked-write guard. Other execution-hook implementations and new-style `wrapper=True` implementations remain refused. The helper calls are arbitrary Python; the retained witnesses do not authenticate evidence against hostile in-process code.

## Retained from v3.37.1 and its v3.37.0 base

The supervisor migration kit, zero-day release-age default (`min_release_age_days: 0`), typed per-act authority, adoption checks, batch procedure and close-out gate are retained. Earlier disclosures apply except for explicit repairs and the narrowed execution-hook refusal in the new release notes. Read `handoffs/CORRECTIONS_v3.37.0.md` before upgrading; its section 2 rows 1, 2 and 4 are not fixed in this release and their workarounds still apply.

## Breaking Changes

No public interface removal. Behaviour change (A6) for plain-v3.37 Agets: after the upgrade, the wind-down health report's `checks_total` excludes skipped checks; they are reported separately as `checks_skipped`. `scripts/capture_friction.py` is excluded from the update: keep your copy. Off-release `scripts/health_check.py` (`760f5f363e8e…`) and the 27 non-wind-down checks in `tests/test_wave_repairs.py` are deferred to v3.39.0 (`CAP-REL-038-03`) and remain held untouched at receivers.

Own edits of lines this release changes are superseded (B2). Where a member Aget had edited a line that v3.38.0 rewrites, the release's version of that line replaces the member's edit, and the member's behaviour may change. Tell each such member in its own upgrade message which edit was superseded. Known case: a member that wrote its own timeout into the wind-down health-check call (`timeout=<N>` in the `subprocess.run` call) loses that literal; v3.38.0 reads `AGET_WIND_DOWN_HEALTH_TIMEOUT` (integer seconds, 1 to 3600, default 120). A member that had 120 seconds keeps its behaviour. A member that had any other value, for example 60 seconds, runs with 120 seconds after the upgrade unless its launch sets `AGET_WIND_DOWN_HEALTH_TIMEOUT` to that value (for example in the `env` block of the member's `.claude/settings.json`). Comments or other lines a member added beside a rewritten line are its own lines and are expected to survive the merge.

## Deployment Requirements

Core requires Python 3.10+; the migration kit's test-body witness needs Python 3.12+. Copy the whole `scripts/migration_kit/` from the pinned core tree into the supervisor and install its declared dependencies (`scripts/migration_kit/requirements.txt`). The kit is separate from the template payload. Its session authority tools depend on Claude Code transcripts. Configure the actual source version (`3.37.1`, `3.37.0`, or `3.36.0`) and the `3.38.0` target explicitly; no default release is supplied.

## Upgrade Guide

### Requirement

The `python3` your supervisor session uses must import PyYAML and pytest (the kit runs both); check with `python3 -c "import yaml, pytest"`.

### Prerequisites (complete before seeding)

Run these commands from the supervisor root. Replace `<core-clone>` with the core checkout and use its verified release tree.

1. Verify release identity: `git -C <core-clone> cat-file -t v3.38.0` must read `tag`; read the peeled commit with `git -C <core-clone> rev-parse 'v3.38.0^{commit}'` and check out that exact commit. Publication is evidenced by the annotated tag and its GitHub Release object. Verify the corresponding template tags too. Save the supervisor's baseline commit, source version, tree status and local extensions; read the handoff and inherited corrections. Read any current `handoffs/CORRECTIONS_v3.38.0.md` from producer main. Offline, local tag inspection cannot establish the Release object or current-main currency; stop release verification if those are unavailable.
2. Physically copy the whole kit into the supervisor at `scripts/migration_kit/`, saving any installed kit outside this destination first so the copy replaces the whole directory:

   ```bash
   mkdir -p scripts
   cp -R <core-clone>/scripts/migration_kit scripts/
   ```

3. Review or declare `.aget/adoption_policy.json`, including skew limits, minimum release age (`min_release_age_days`) and Wave-1 soak (`wave1_soak`), before running the skew check; its declarations extend the defaults for every member checked. Before deciding to adopt, obtain the verified GitHub Release `publishedAt` calendar date in your receiver timezone (`gh release view v3.38.0 --repo aget-framework/aget --json publishedAt` — never substitute the candidate freeze record date) and run `python3 scripts/migration_kit/adoption_policy.py --check-age --published <RELEASE-PUBLISHED-YYYY-MM-DD> --release 3.38.0`; stop on exit 1 or 2. Wait for the declared Wave-1 soak before Wave 2, as required by the SOP's adoption checks.
4. Commit the exact production register bytes at `.aget/fleet/FLEET_STATE.yaml` in this supervisor repository before choosing `register_pin`. Stop on a dirty or unpinned register. A source commit from another repository does not pin a data-only copy. Set `.aget/migration_target.json` using the actual fields read by `release_target.py`: `from`, `to`, `register_pin`, `pinned_members`, `framework_root`, optional `pilots` (a list of pilot member names), and optional `producer` (the release producer when it is also a local fleet member; omit for remote fleets). This concrete example migrates from 3.37.1 to 3.38.0 and derives the member setting from the pinned register, rather than a batch size:

```bash
mkdir -p .aget
python3 - <<'PY'
import json
import subprocess
from pathlib import Path
import yaml

register_path = ".aget/fleet/FLEET_STATE.yaml"
pin = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
pinned = subprocess.check_output(["git", "show", f"{pin}:{register_path}"])
if Path(register_path).read_bytes() != pinned:
    raise SystemExit("STOP: commit the exact register bytes before configuring the target")
register = yaml.safe_load(pinned)
members = [agent for group in register["fleet"].values() if isinstance(group, dict)
           for agent in (group.get("agents") or [])
           if agent.get("agent_name") and agent.get("location")]
target = {"from": "3.37.1", "to": "3.38.0", "register_pin": pin,
          "pinned_members": len(members), "framework_root": "../aget-framework"}
Path(".aget/migration_target.json").write_text(json.dumps(target, indent=2) + "\n")
PY
```

Add `pilots` with the register names of the chosen pilots before readiness checks. Adjust `from` to the actual source version and `framework_root` to the folder holding `aget/` plus the template clones, with both source and target release tags available. Keep different source versions in separate batches. Existing `AGET_MIGRATION_*` and `AGET_FRAMEWORK_ROOT` environment settings override the file; remove stale overrides before proceeding.

5. Run `python3 scripts/migration_kit/check_fleet_skew.py --json` against the configured target before creating a ledger, seeding the permanent archive or upgrading the supervisor. Read the verdict: stop on BLOCKED or UNAVAILABLE. Bring floor members up in a separate migration with the appropriate target, then reconfigure this target and rerun the check before continuing.
6. Create the active ledger `data/v338_ledger/records.json` containing `{}` if it does not already exist. Preserve an existing ledger and its history:

   ```bash
   mkdir -p data/v338_ledger
   if [ ! -e data/v338_ledger/records.json ]; then
       printf '{}\n' > data/v338_ledger/records.json
   fi
   ```

### Seed before any launch

After all prerequisites, seed every earlier ledger that exists in `data/` AND the active ledger. From the supervisor root, the full command form is `python3 scripts/migration_kit/record_authority.py --archive-ledger data/<ledger>/records.json`. For each earlier ledger that exists, seed its scope history, then seed the active ledger. This example skips absent earlier ledgers:

```bash
for old in v335 v336 v337; do
    if [ -e "data/${old}_ledger/records.json" ]; then
        python3 scripts/migration_kit/record_authority.py --archive-ledger "data/${old}_ledger/records.json"
    fi
done
python3 scripts/migration_kit/record_authority.py --archive-ledger data/v338_ledger/records.json
```

Repeat for every other earlier ledger that exists. Seeding appends to `data/scope_archive.jsonl` beside the ledgers and updates the active ledger's anchor; a different old source ledger remains unchanged. The gate names unseeded ledgers and refuses launches until all are seeded. Use exact-case paths on case-insensitive disks. Commit the archive and ledgers together; never delete or edit the archive.

If a missing active ledger produces a refusal ending `repair or move it out of the data folder`, complete prerequisite 6, then repeat seeding; that refusal's remedy does not describe fresh-ledger setup.

### Continue the migration

In `sops/SOP_fleet_migration.md`, complete the remaining **Set up once per release** rows (including run root, supervisor name, batch session settings, batch-line prefix and transcripts), the batch-folder paragraph and **The migration's record** under **Kit Batch Procedure**, and **Part A — per-release inputs**. After seeding and before any Wave-1 work, follow **Wave Sequencing / Wave-0 Supervisor Self-Upgrade**, steps 1–3, with `RELEASE_VERSION=3.38.0`, for this supervisor's upgrade. The supervisor does not go through Part B as a member of its own batch. Then start Wave 1 with the pilots and run **Part B — the fixed procedure**, steps B0–B13, in order.

#### v3.38.0 notes for Part B

- Throughout, keep your `scripts/capture_friction.py`: the v3.38 update omits it. Do not copy it from the tag tree by hand.
- At B1, inspect retained external template symlinks for containment; compiled-cache filtering does not establish that retained links stay within the template.
- At B5, if a stale target caused seeding of the previous active ledger and the gate prints a refusal containing `scope archive has no ledger anchor; run record_authority.py --anchor-archive`, correct the target, create the new active ledger and repeat seeding including the active ledger; re-anchor with `python3 scripts/migration_kit/record_authority.py --anchor-archive` only after verifying the archive's complete history, never to bless lost evidence.
- During member merges, a member that sets its own wind-down timeout keeps it only if its launch sets `AGET_WIND_DOWN_HEALTH_TIMEOUT`; the local timeout literal is not carried.
- At B7a, inspect nested instructions, local overrides and rules separately because the halt check covers only root `AGENTS.md` and `CLAUDE.md`.
- After the release is installed and verified at a receiver, retire that receiver's own test exceptions for the B3 hook-exit defect; publication alone does not retire them.
- At B8, verify the version pin against `3.38.0` and record the unchanged `@aget-canonical-specs` pin for its separate reviewed update outside the kit batch and after-run window.
- An after-run check that reads INCONCLUSIVE because a receipt heading contains "attempt", or because a denied call's result was written before the call, is a known open defect: record it, do not treat it as PASS.

## Migration Kit: Shown and Not Shown

The candidate contains regression tests for the wind-down absorb, delivered-version recognition, the receiver-test adaptation, the adoption check, proof containment and the hook exit code. The builder's actual validation record supplies local test outcomes. The tag is cut only after a producer copy proof on real copies of the starting states passes; that proof is producer evidence, not receiver acceptance. This message claims no live migration to the final commit, hosted CI result, published template payload, successful fleet close-out or Ubuntu 26.04 qualification. The Wave-0 procedure ran on a synthetic fixture before the tag, not on a supervisor copy.

## Known Gaps

- Runtime qualification (F4): tested on Python 3.14 / pytest 9.0.2 / Pluggy 1.6.0. Python 3.12–3.13 are unverified locally; a source/code mismatch fails closed as INCONCLUSIVE. On Python 3.10–3.11 the test-body witness is unavailable and the exception is inert. Older pytest/Pluggy combinations are unqualified; the `HookImpl.wrapper` assumption can lose the named refusal reason on Pluggy <1.1, while the consumer still refuses an unfinished report.
- Known limit (O1, pre-existing at F9; plausible from source, not reproduced): the census counts an item as run from its setup event and does not require a call event after passed setup. `--setup-only`, or code that removes a failing call report, can therefore omit test bodies or failures while a run reads complete. A kit PASS alone does not establish that every setup-passed item had a call phase. This re-freeze discloses the gap and does not repair it.

- A8 containment is environment-level, not an operating-system file or network sandbox, and assumes a cooperative receiver; evidence forged by hostile member code is outside it. Member code on proof copies can still query the macOS keychain directly, push by file path to a local repository the operator can write, read `~/.ssh` keys and `~/.netrc`, read the retained Claude login token in merge sessions, and change its own environment or use other network clients. "No outward route" is not established.
- Only `AGET_WIND_DOWN_HEALTH_TIMEOUT` is read for the wind-down health timeout. Templates ship the A1 bytes without `tests/test_wind_down_delivered_repairs.py`; template A1 is verified by digest only.
- `scripts/capture_friction.py` is not updated by v3.38. A fix is planned for a later release.
- `handoffs/CORRECTIONS_v3.37.0.md` section 2 rows 1, 2 and 4 remain unfixed; use their workarounds.
- Members whose CI workflow differs from the template's on Python 3.13 or on the `fail-fast` setting get a one-line fix through their supervisor.
- The kit changes only the root `@aget-version` line; it does not update `@aget-canonical-specs`. Change that specification pin in a separate reviewed commit outside the kit batch and after-run window, then verify it against the intended release.
- Kit halt_check checks only root AGENTS.md/CLAUDE.md; a near-match-all receiver declaration can pass validation; pins are not bound to the target release. Inspect other instructions and pins separately.
- Scope evidence and its trust limits are unchanged from v3.37.0: the permanent, append-only `data/scope_archive.jsonl` and the ledgers are one trust domain; a scope instruction that was never recorded cannot be recognised — type launches as separate prompts.
- Ubuntu 26.04 qualification not yet done. v3.37.0 known gaps not repaired by a v3.38 scope row or explicitly narrowed above still apply; read `release-notes/v3.37.0.md`.

## Report Back

Return the release handoff's Completion Response: actual versions, baseline/final commits, status, deployed paths, preserved extensions, tests, halt results, health observations (including `checks_total` and `checks_skipped`) and exact-commit hosted CI where required. Include refusals verbatim, documents needed beyond the handoff and procedure, producer interventions and commands handed to the principal. Mark unresolved work HOLD and retain its evidence.

## Rollback

Never rewrite shared history or move published tags. Revert committed migration changes with `git revert`; before commit restore only recorded migration paths from the saved baseline. Re-run baseline tests and wake-up, and record ROLLED_BACK or HOLD. Each receiver rolls back to its own recorded baseline; the deployment specification's `rollback_ref: v3.37.1` is release-level metadata, not the baseline of a receiver whose recorded baseline is v3.37.0 or v3.36.0. Supervisor records, archives and temporary run directories survive a kit revert.

## Fleet Coordination

Use the SOP's adoption checks, **Wave Sequencing / Wave-0 Supervisor Self-Upgrade**, steps 1–3, and Part B for fleet coordination, including the declared Wave-1 soak before Wave 2; obtain producer acknowledgment of the receipt. Final core SHA, publication, template tags, hosted CI, prior-release closure and the required external receipt or explicit release exception remain TO CONFIRM.

## References

- `CHANGELOG.md`
- `release-notes/v3.38.0.md`
- `DEPLOYMENT_SPEC_v3.38.0.yaml`
- `handoffs/RELEASE_HANDOFF_v3.38.0.md`
- `sops/SOP_fleet_migration.md`
