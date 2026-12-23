# Migration Message: v3.39.1 or v3.40.0 to v3.40.1

**Date**: 2026-12-23
**From**: AGET Framework Manager
**To**: Remote Fleet Supervisors
**Target Version**: 3.40.1
**Previous Release**: v3.40.0
**Migration Path**: v3.39.1 to v3.40.1, or v3.40.0 to v3.40.1, in one hop each. A fleet on an earlier version first migrates to v3.39.1 with `handoffs/REMOTE_MIGRATION_MESSAGE_v3.39.1.md`, then follows this message.
**Breaking Changes**: None.
**Release identity**: Publication is evidenced by the annotated tag `v3.40.1` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.40.1^{commit}'`.
**Currency note**: Read this message and any corrections from the producer's main branch. Check release availability and the tag's peeled commit before acting.

## What's New in v3.40.1

- On the route from v3.39.1, an upgrade no longer adds `patterns/session/wake.py`, `wind_down.py`, `sign_off.py` and `check_compatibility.py` to a member of the advisor, consultant, developer, spec-engineer or worker template that lacks them, when only `sync_checker.py` or its test names them. The launch plan records the first three as named, not installed. The release lists none of them, and no test that this release adds or changes needs them.
- The supervisor and spec-engineer templates' README now shows the `domain` value their own tests accept. This helps new members only: the kit leaves an existing member's `README.md` alone. The supervisor template's `CUSTOMIZATION_GUIDE.md` shows the same value; for a supervisor-template member upgraded in a kit batch, the kit replaces an unedited copy and keeps an edited one for the member to merge. A supervisor that upgrades itself by Wave-0 does not get the file, because that route covers scripts and tests, and has to copy the file by hand.

Everything else is as in v3.40.0. A fleet coming from v3.39.1 also receives the v3.40.0 changes. Read `release-notes/v3.40.0.md` and the weekly-friction-page section of `handoffs/REMOTE_MIGRATION_MESSAGE_v3.40.0.md` for what changed, but follow only this message's steps.

## Migration Target

In `.aget/migration_target.json`, set `from` to the version the members of the batch read (3.39.1 or 3.40.0) and `to` to `3.40.1`. One kit run takes one `from`: run members at 3.39.1 and members at 3.40.0 as separate runs; a mixed batch was not tried. Unset any `AGET_MIGRATION_*` environment overrides left from an earlier run. The kit derives its batch slug from the major and minor version (`v340`), so a 3.40.1 run reuses the slug of a 3.40.0 run; read the SOP's setup table (`sops/SOP_fleet_migration.md`, the rows "Release target" and "Records") before starting it, and check `register_pin` and `pinned_members`.

## Upgrade

1. **Copy the kit again.** `scripts/migration_kit/prepare_launch.py` changed in this release. Set your installed `scripts/migration_kit/` aside outside your repository, copy the whole folder from the core clone at the tag `v3.40.1`, and commit it, naming the clone's commit. Copy `sops/SOP_fleet_migration.md` from the same tag.
2. **Check the kit.** The kit needs Python 3.12 or later. `python3 -c "import sys, yaml, pytest; assert sys.version_info >= (3, 12)"` and `python3 scripts/migration_kit/release_checks_declared.py --help` must both exit 0.
3. **Upgrade yourself, then your pilots, then the rest**, as `sops/SOP_fleet_migration.md` describes (Wave-0, then the kit batch procedure).
4. **Read each launch packet before you approve it.** It lists the release tests this member will run, the ones it will not run and why, the security scan its CI declares, and under `closure_named_not_installed` the paths that a shipped file only names. Those are not installed.
5. **Read each receipt.** A release test that failed or could not run means the upgrade is not accepted.

The sha256 values of the scripts and kit files that members and supervisors receive are in `handoffs/RELEASE_HANDOFF_v3.40.1.md` and `DEPLOYMENT_SPEC_v3.40.1.yaml`. A copy the member changed is kept, and the member merges the new lines into it. The launch packet lists every other unprotected file the plan places, with its digest. Protected files (`AGENTS.md`, `CLAUDE.md` and `.claude/`) are in the separate protected write list that the principal applies, and the member's session edits the version carriers.

## Report Back

Report the target version, the kit run's outcome, any release test that did not pass, and any changed copy that still waits for its merge. A producer-written check is not receiver acceptance.

## Rollback

Revert the committed migration changes without rewriting shared history, or stay on the version you came from. Put back the kit you set aside. A defect found in v3.40.1 is fixed forward with a patch.

## References

`release-notes/v3.40.1.md`, `handoffs/RELEASE_HANDOFF_v3.40.1.md`, `DEPLOYMENT_SPEC_v3.40.1.yaml`, `sops/SOP_fleet_migration.md`.
