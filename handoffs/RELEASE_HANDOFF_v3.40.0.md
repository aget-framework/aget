# Release Handoff: AGET v3.40.0

**Date**: 2026-12-22 (candidate record date; the GitHub Release object records the publication date). Previous release: v3.39.1. Publication is evidenced by the annotated tag `v3.40.0` and its GitHub Release object. Read the peeled commit with `git rev-parse 'v3.40.0^{commit}'`.

## Release Summary

A minor release that hardens upgrades. A member's upgrade now runs the release's own tests, the templates no longer trip Bandit rule B324, and supervisors get a weekly friction page to decide from. From v3.39.1 in one hop.

## Context for External Fleets

The migration kit changed. A supervisor copies the whole `scripts/migration_kit/` folder again from the core clone at the tag; a template upgrade does not install it. The batch procedure is `sops/SOP_fleet_migration.md` 1.12.0. A fleet that has not reached v3.39.1 migrates to v3.39.1 first. The set-up acts of the friction review (inventory, custody root, a first `--baseline` review) are unchanged from v3.39.0; the weekly report needs them done.

## Script Deployment

| Recipient | Deploy | Verify |
|---|---|---|
| Members of all 13 templates | `scripts/fleet_scope.py` | sha256 `12eed29716fe01867fb238e9b3cd1712f776648cd2d58e42f132be8e8b7cae1c` |
| Members of the advisor, consultant, developer, spec-engineer and worker templates | `sync_checker.py` in the `scripts` folder | sha256 `5591a06aa48e7a5d7b77001f1b694ac49262cb4106f4a974323cd530a344085f` |
| Supervisors | `scripts/friction_weekly_report_ext.py` | sha256 `13df15bc212327cff3d857ecaa090d962e3b25a5fac0c44485367f0d95e868ff` |
| Supervisors | the whole `scripts/migration_kit/` folder and `sops/SOP_fleet_migration.md`, from the core | `python3 scripts/migration_kit/release_checks_declared.py --help` exits 0; the three changed files match `DEPLOYMENT_SPEC_v3.40.0.yaml` |

A copy that is unchanged from v3.39.1 is replaced. A copy the member changed is kept, and the member merges the new lines into it: the kit's launch packet says how, and the by-hand route puts the new file beside it (`.py.v3.40.0`). The release's tests catch a kept copy whose `hashlib.md5` call still lacks the B324 mark. A passing test does not show that the merge is complete, so review the merged lines. Core changes alone do not establish delivery in a template repository.

## Breaking Changes

None. `prepare_launch.py` now stops when the target release's deployment specification is malformed, and a release test that fails or cannot run keeps an upgrade from being recorded as accepted.

## Removals

None.

## Deployment Requirements

The framework runs on Python 3.10 or later. Run the migration kit on Python 3.12 or later, as before: on 3.10 and 3.11 its test witness cannot run, and the result reads INCONCLUSIVE. The kit also needs PyYAML (`scripts/migration_kit/requirements.txt`) and pytest.

## Upgrade Guide

Follow `handoffs/REMOTE_MIGRATION_MESSAGE_v3.40.0.md`. The deployment contract is `DEPLOYMENT_SPEC_v3.40.0.yaml`.

## Pilot tracking

Not filled at candidate time; pilot receipts are recorded after publication.
