# Release Handoff: AGET v3.40.1

**Date**: 2026-12-23 (candidate record date; the GitHub Release object records the publication date). Previous release: v3.40.0. Publication is evidenced by the annotated tag `v3.40.1` and its GitHub Release object. Read the peeled commit with `git rev-parse 'v3.40.1^{commit}'`.

## Release Summary

A patch release with two fixes and nothing else. A new user who follows the supervisor or spec-engineer template's README now gets passing tests, and an upgrade no longer adds three session patterns and a compatibility checker that the release does not list to a member that lacks them. Supported routes: v3.39.1 to v3.40.1 and v3.40.0 to v3.40.1, each in one kit run.

## Context for External Fleets

The migration kit changed in one file, `scripts/migration_kit/prepare_launch.py`. A supervisor copies the whole `scripts/migration_kit/` folder again from the core clone at the tag, as for v3.40.0. A fleet that has not reached v3.39.1 migrates to v3.39.1 first. The batch procedure is `sops/SOP_fleet_migration.md`.

## Script Deployment

| Recipient | Deploy | Verify |
|---|---|---|
| Members of all 13 templates | `scripts/fleet_scope.py` (from v3.40.0), taken from the member's own template at the tag | sha256 `12eed29716fe01867fb238e9b3cd1712f776648cd2d58e42f132be8e8b7cae1c` |
| Members of the advisor, consultant, developer, spec-engineer and worker templates | `sync_checker.py` in the `scripts` folder (from v3.40.0), taken from the member's own template at the tag | sha256 `5591a06aa48e7a5d7b77001f1b694ac49262cb4106f4a974323cd530a344085f` |
| Supervisors | `scripts/friction_weekly_report_ext.py` (from v3.40.0) | sha256 `13df15bc212327cff3d857ecaa090d962e3b25a5fac0c44485367f0d95e868ff` |
| Supervisors | the whole `scripts/migration_kit/` folder and `sops/SOP_fleet_migration.md`, from the core | `python3 scripts/migration_kit/release_checks_declared.py --help` exits 0; the three kit files match `DEPLOYMENT_SPEC_v3.40.1.yaml` (`prepare_launch.py` sha256 `8e5970c9df5ca21625691a2d94ceddc9ae5b479abc7dc254cd4daca9bef5d7f5`) |

A member at v3.40.0 already holds the files of the first three rows. A member at v3.39.1 receives the rows that apply to its template. A copy that is unchanged from the from-version is replaced. A copy the member changed is kept, and the member merges the new lines into it; such a copy will not match the sha256 above, so for it the result that counts is the row's source tests passing against it, and a passing test does not show the merge is complete: review the merged lines. The kit leaves a member's `README.md` alone. The supervisor template's `CUSTOMIZATION_GUIDE.md` is part of the release: for a supervisor-template member upgraded in a kit batch, an unedited copy is replaced and an edited one is kept for the member to merge. A supervisor that upgrades itself by Wave-0 does not get the file, because that route covers scripts and tests, and has to copy the file by hand.

## Breaking Changes

None. On the route from v3.39.1, for a member of the advisor, consultant, developer, spec-engineer or worker template that lacks them, the launch plan lists four files fewer (`wake.py`, `wind_down.py`, `sign_off.py`, `check_compatibility.py`). It records the first three under `closure_named_not_installed`; `check_compatibility.py` is never reached, so it is not named. A member's own copy of any of the four files is no longer compared with the release or listed for merge, when nothing but `sync_checker.py` or its test leads to it. The plans of the other templates, and of the route from v3.40.0, are unchanged.

## Removals

None.

## Deployment Requirements

The framework runs on Python 3.10 or later. Run the migration kit on Python 3.12 or later, as before: on 3.10 and 3.11 its test witness cannot run, and the result reads INCONCLUSIVE. The kit also needs PyYAML (`scripts/migration_kit/requirements.txt`) and pytest.

## Upgrade Guide

Follow `handoffs/REMOTE_MIGRATION_MESSAGE_v3.40.1.md`. The deployment contract is `DEPLOYMENT_SPEC_v3.40.1.yaml`.

## Smoke Test

These checks restate, for the person who runs each, steps 2 and 5 of `handoffs/REMOTE_MIGRATION_MESSAGE_v3.40.1.md` and the table above.

Once, on the supervisor, after it has copied the migration kit (a member does not have the kit: it is not a template payload):

- `python3 -c "import sys, yaml, pytest; assert sys.version_info >= (3, 12)"` and `python3 scripts/migration_kit/release_checks_declared.py --help` both exit 0.

On each upgraded member, before the supervisor accepts the upgrade:

- Each script in the table above that applies to the member's template matches its sha256. For a copy the member changed, the row's source tests pass against it instead.
- The member's receipt lists no release test that failed or could not run. If one did, the upgrade is not accepted.

## Rollback

Revert the committed migration changes without rewriting shared history, or stay on the version you came from (v3.40.0 or v3.39.1). A supervisor also puts back the kit it set aside. A defect found in v3.40.1 is fixed forward with a patch.

## Pilot tracking

Not filled at candidate time; pilot receipts are recorded after publication.
