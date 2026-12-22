# Migration Message: v3.39.1 to v3.40.0

**Date**: 2026-12-22
**From**: AGET Framework Manager
**To**: Remote Fleet Supervisors
**Target Version**: 3.40.0
**Previous Release**: v3.39.1
**Migration Path**: v3.39.1 to v3.40.0 only (one hop). A fleet on an earlier version first migrates to v3.39.1 with `handoffs/REMOTE_MIGRATION_MESSAGE_v3.39.1.md`, then follows this message.
**Breaking Changes**: None.
**Release identity**: Publication is evidenced by the annotated tag `v3.40.0` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.40.0^{commit}'`.
**Currency note**: Read this message and any corrections from the producer's main branch. Check release availability and the tag's peeled commit before acting.

## What's New in v3.40.0

- An upgrade now runs the release's own tests in each member that holds them.
- The launch packet shows which security scan a member's own CI declares. The migration does not run it.
- Bandit rule B324 no longer reports the templates' file fingerprints.
- Supervisors can turn the weekly friction review into a dated page with a line for the principal's choice.
- Contributors to the public repositories sign off their commits.

## Migration Target

In `.aget/migration_target.json`, set `from` to `3.39.1` and `to` to `3.40.0`. Unset any `AGET_MIGRATION_*` environment overrides left from an earlier run.

## Upgrade

1. **Copy the kit again.** It changed in this release. Set your installed `scripts/migration_kit/` aside outside your repository, copy the whole folder from the core clone at the tag `v3.40.0`, and commit it, naming the clone's commit. Copy `sops/SOP_fleet_migration.md` from the same tag.
2. **Check the kit.** The kit needs Python 3.12 or later. `python3 -c "import sys, yaml, pytest; assert sys.version_info >= (3, 12)"` and `python3 scripts/migration_kit/release_checks_declared.py --help` must both exit 0.
3. **Upgrade yourself, then your pilots, then the rest**, as `sops/SOP_fleet_migration.md` describes (Wave-0, then the kit batch procedure).
4. **Read each launch packet before you approve it.** It lists the release tests this member will run, the ones it will not run and why, and the security scan its CI declares.
5. **Read each receipt.** A release test that failed or could not run means the upgrade is not accepted.

The files each kind of member receives, with their sha256 values, are in `handoffs/RELEASE_HANDOFF_v3.40.0.md` and `DEPLOYMENT_SPEC_v3.40.0.yaml`. A copy the member changed is kept, and the member merges the new lines into it. The release's tests catch a kept copy whose `hashlib.md5` call still lacks the B324 mark. A passing test does not show that the merge is complete, so review the merged lines. Version lines advance with the kit run (`.aget/version.json`, `AGENTS.md` `@aget-version`, and `manifest.yaml` where the member has one).

## After the Upgrade: the Weekly Friction Page

This step is for supervisors who already run the weekly friction review. Wave-0 installs `scripts/friction_weekly_report_ext.py` in a supervisor built from the supervisor template; any other supervisor copies it from the core. Save the review's output, then render it. Both files name your members, so keep them in a private folder:

```bash
REPORT_DIR=~/friction_reports   # a private folder, outside every repository
mkdir -p "$REPORT_DIR"
python3 scripts/friction_review_ext.py review "$MEMBER_INVENTORY" > "$REPORT_DIR/review.json"
python3 scripts/friction_weekly_report_ext.py render "$REPORT_DIR/review.json" --date YYYY-MM-DD --out-dir "$REPORT_DIR"
```

From the second week on, add `--previous "$REPORT_DIR/weekly_friction_report_<last date>.json"`.

## Report Back

Report the target version, the kit run's outcome, any release test that did not pass, and any changed copy that still waits for its merge. A producer-written check is not receiver acceptance.

## Rollback

Revert the committed migration changes without rewriting shared history, or stay on v3.39.1. Put back the kit you set aside. A defect found in v3.40.0 is fixed forward with a patch.

## References

`release-notes/v3.40.0.md`, `handoffs/RELEASE_HANDOFF_v3.40.0.md`, `DEPLOYMENT_SPEC_v3.40.0.yaml`, `sops/SOP_fleet_migration.md`.
