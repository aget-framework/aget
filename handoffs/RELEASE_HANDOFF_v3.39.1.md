# Release Handoff: AGET v3.39.1

**Date**: 2026-12-18 (candidate record date; the GitHub Release object records the publication date). Previous release: v3.39.0. Publication is evidenced by the annotated tag `v3.39.1` and its GitHub Release object. Read the peeled commit with `git rev-parse 'v3.39.1^{commit}'`.

## Release Summary

A patch with four bug fixes and no new capability. From v3.39.0 in one hop.

## Context for External Fleets

The supervisor's migration kit is copied from `scripts/migration_kit/` in the core clone, as for v3.39.0; it is unchanged in this release and is not installed by a template upgrade. Its batch procedure is `sops/SOP_fleet_migration.md`, whose release-specific lines this release advances to 3.39.1. A fleet that has not yet reached v3.39.0 migrates to v3.39.0 first. The friction review's owner acts described for v3.39.0 (inventory, custody root, a first `--baseline` review) are unchanged.

## Script Deployment

| Recipient | Deploy | Verify |
|---|---|---|
| Core, all 13 templates, every member | `scripts/capture_friction.py` (copied together with the next row) | sha256 `3629cf550032dbd9413416385996ee3383c65827f50d33326c1b4a0f9f4a47a5` |
| Core, all 13 templates, every member | `scripts/friction_review_ext.py` (copied together with the previous row) | sha256 `999e88af8313bc8b1c23dce3919a0e57679eb2d9f7806ddc2bbfdb1bd92a199b` |
| Core, all 13 templates, every member | `scripts/wind_down.py` | sha256 `27654d2df23faa216b76efddd58657558cd826187dc2310d442dea892da3c219` |
| Core only | `scripts/fleet_scope.py` | sha256 `e3cc98abf9f9ff432c1e653065e2b8e2e9d9d7308eb8ec001eb4a12cc722064f` |

For each of the three scripts, a copy unchanged from v3.39.0 is replaced; a copy the member changed gets the new file beside it (`.py.v3.39.1`) for the owner to merge, as `sops/SOP_fleet_migration.md` prescribes. A member's own wind-down additions stay in the member's extension file, which this release does not touch (see the SOP's merge step). Core changes alone do not establish delivery in a template repository.

## Breaking Changes

None. Two wind-downs in one minute now produce two session records; in a git repository, a retried capture repairs a missing recovery mark or is refused.

## Removals

None.

## Deployment Requirements

Python 3.10+.

## Upgrade Guide

Follow `handoffs/REMOTE_MIGRATION_MESSAGE_v3.39.1.md`. The deployment contract is `DEPLOYMENT_SPEC_v3.39.1.yaml`.

## Pilot tracking

Not filled at candidate time; pilot receipts are recorded after publication.
