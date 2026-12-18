# Migration Message: v3.39.0 to v3.39.1

**Date**: 2026-12-18
**From**: AGET Framework Manager
**To**: Remote Fleet Supervisors
**Target Version**: 3.39.1
**Previous Release**: v3.39.0
**Migration Path**: v3.39.0 to v3.39.1 only (one hop). A fleet on an earlier version first migrates to v3.39.0 with `handoffs/REMOTE_MIGRATION_MESSAGE_v3.39.0.md`, then follows this message.
**Breaking Changes**: None.
**Release identity**: Publication is evidenced by the annotated tag `v3.39.1` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.39.1^{commit}'`.
**Currency note**: Read this message and any corrections from the producer's main branch. Check release availability and the tag's peeled commit before acting.

## Migration Target

In `.aget/migration_target.json`, set `from` to `3.39.0` and `to` to `3.39.1`.

## What's New in v3.39.1

- A security scanner no longer flags the friction review's git blob id.
- In a git repository, a retried friction capture repairs a missing recovery mark, or is refused, instead of reporting success with the mark missing; the hook reads one stable client event ID.
- A second wind-down in the same minute no longer overwrites the earlier session record.
- Core only: the MD5 fingerprint in `fleet_scope.py` is marked as not a security hash.

## Upgrade

Source: the core framework at the annotated tag `v3.39.1` (read its peeled commit as above). Follow `sops/SOP_fleet_migration.md` (kit route), which this release re-keys to 3.39.1. The three scripts `scripts/capture_friction.py`, `scripts/friction_review_ext.py` and `scripts/wind_down.py` are copied from that tag; verify their sha256 values in `DEPLOYMENT_SPEC_v3.39.1.yaml`. For each script, a copy unchanged from v3.39.0 is replaced; a copy the member changed gets the new file beside it (`.py.v3.39.1`) for the owner to merge. Local wind-down additions stay in the member's extension file, which this release does not touch (see the SOP's merge step). Version carriers advance with the kit run (`.aget/version.json`, `AGENTS.md` `@aget-version`, `manifest.yaml` where the member has one).

The kit derives its batch slug from the major and minor version (`v339`), so a 3.39.1 run reuses the slug of a 3.39.0 run; read the SOP's ledger and stale-pin rules before starting it and unset any `AGET_MIGRATION_*` overrides left from the earlier run.

## Report Back

Report the target version, the kit run's outcome and any `.py.v3.39.1` file left for a merge, as `sops/SOP_fleet_migration.md` describes. A producer-written check is not receiver acceptance.

## Rollback

Revert the committed migration changes without rewriting shared history, or stay on v3.39.0. A defect found in v3.39.1 is fixed forward with a further patch.

## References

`release-notes/v3.39.1.md`, `handoffs/RELEASE_HANDOFF_v3.39.1.md`, `DEPLOYMENT_SPEC_v3.39.1.yaml`, `sops/SOP_fleet_migration.md`.
