# Release Handoff: AGET v3.41.0

**Date**: 2026-12-28 (candidate record date; the GitHub Release object records the publication date). Previous release: v3.40.2. Publication is evidenced by the annotated tag `v3.41.0` and its GitHub Release object. Read the peeled commit with `git rev-parse 'v3.41.0^{commit}'`.

## Release Summary

A minor release. A person can close a session with one line whose options have one written meaning. The migration kit's launch plan no longer loses the names of files reached through another file. Supported routes: v3.39.0, v3.39.1, v3.40.0, v3.40.1 and v3.40.2 to v3.41.0, each in one kit run.

## Context for External Fleets

Tell each person who works with an upgraded agent what `--time-box`, `--retro` and `--observations` now mean, and that a close line naming an event that has not happened (`after the push, ...`) now holds the session open.

**A fleet that comes from v3.40.1 or earlier** also takes over v3.40.2's change: wind-down and sign-off commit only the files added with `git add`. Tell the people who work with these agents; replace any password or key an old sign-off sent; before the first new sign-off look at each agent's unsent commits and staged files; copy the new wind-down and sign-off lines of `AGENTS.md` by hand. The migration message gives each step.

The close skill is a protected file, under `.claude/`: the kit puts it on the protected write list for the principal to apply. An agent that keeps its own close skill keeps it, and does not get the new meanings until it merges them.

The migration kit changed in `scripts/migration_kit/prepare_launch.py`. A supervisor copies the whole `scripts/migration_kit/` folder again from the core clone at the tag. A fleet that has not reached v3.39.0 migrates to v3.39.1 first. The batch procedure is `sops/SOP_fleet_migration.md`.

## Script Deployment

Every file comes from the member's own template at the tag, unless the row says core. sha256 values not shown here are in `DEPLOYMENT_SPEC_v3.41.0.yaml`.

| Recipient | Deploy | Verify |
|---|---|---|
| The core and members of all 13 templates | `.claude/skills/aget-close-session/SKILL.md` | row M-3.41-1 of the specification |
| Core repository | `specs/AGET_FRICTION_SPEC.md`, `specs/AGET_SESSION_SPEC.md`, `sops/SOP_release_process.md` | row M-3.41-3 of the specification |
| Members of the advisor, consultant, developer, spec-engineer, worker templates | `patterns/session/sign_off.py`, `patterns/session/wind_down.py`, `aget_session_protocol.py` in the `scripts` folder, `src/aget/patterns/session/wind_down.py`, `templates/minimal/session_protocol.py` | row M-3.40.2-1 of the specification |
| Members of the advisor, consultant, developer, spec-engineer templates | `session_protocol.py` in the `scripts` folder | row M-3.40.2-2 of the specification |
| Supervisors | `session_protocol.py` in the `scripts` folder, `.aget/patterns/session/commit_verification.py`, `.aget/patterns/session/wind_down.py`, `.aget/patterns/session/wind_down_safe.py`, `src/aget/patterns/session/wind_down.py` | row M-3.40.2-3 of the specification |
| The core and members of all 13 templates | `scripts/permission_cleanup.py` | row M-3.40.2-4 of the specification |
| Members of the advisor, consultant, developer, spec-engineer, worker templates | `patterns/housekeeping/cleanup.py`, `.aget/patterns/organization/organize_docs.py`, `aget_release_hygiene.py` in the `scripts` folder | row M-3.40.2-5 of the specification |
| Supervisors | `setup.sh`, `.aget/patterns/github/migrate_issues.py` | row M-3.40.2-6 of the specification |
| Core repository | `scripts/run_suite_gated.py`, `scripts/migrate_template_to_v3.py`, `scripts/migrate_ldoc_to_v2.py`, `scripts/migrate_spec_headers.py`, `scripts/generate_template_ontology.py`, `scripts/generate_agents_zsh.py` | row M-3.40.2-7 of the specification |
| Members of all 13 templates | `scripts/fleet_scope.py` (from v3.40.0) | sha256 `12eed29716fe01867fb238e9b3cd1712f776648cd2d58e42f132be8e8b7cae1c` |
| Members of the advisor, consultant, developer, spec-engineer and worker templates | `sync_checker.py` in the `scripts` folder (from v3.40.0) | sha256 `5591a06aa48e7a5d7b77001f1b694ac49262cb4106f4a974323cd530a344085f` |
| Supervisors | `scripts/friction_weekly_report_ext.py` (from v3.40.0) | sha256 `13df15bc212327cff3d857ecaa090d962e3b25a5fac0c44485367f0d95e868ff` |
| Supervisors | the whole `scripts/migration_kit/` folder and `sops/SOP_fleet_migration.md`, from the core | `python3 scripts/migration_kit/release_checks_declared.py --help` exits 0; `prepare_launch.py` sha256 `a7be82878c1db9a2a79ca62ab3cdb499c5761da0afffa3074e281949b39fc6c8` |

A copy that is unchanged from the from-version is replaced. **A copy the member changed is kept**, and the member merges the new lines into it.

A member that comes from v3.40.1 or earlier may still hold an old session script that commits and sends every file. In every such member, run this line in its folder:

```bash
find -L . -name '*.py' -not -path '*/tests/*' -exec grep -lE 'add[^a-z]+-A' {} +
```

Read each file it names: it is likely an old script, and is not used to sign off before it is merged or replaced. An empty result does not prove a member safe: the line looks at Python files only, so it does not name an old `session_logger.sh` in the `scripts` folder, whose `end` command commits the log folder, nor old lines in `AGENTS.md`. In a supervisor that holds the migration kit, it also names `scripts/migration_kit/after_run_check.py`, which only mentions the command in a comment.

The kit leaves a member's `README.md` and `CHANGELOG.md` alone. `AGENTS.md`, `CLAUDE.md` and `.claude/` are protected files.

If a member that comes from v3.40.1 or earlier changed its own `session_protocol.py` in the `scripts` folder, the kit's launch planner stops with `InspectionFailed` and writes no plan; nothing is lost. This concerns members of the advisor, consultant, developer, spec-engineer and supervisor templates. The way out is in step 3 of the migration message.

## Breaking Changes

None. No file format changes and no command is removed.

## Removals

None.

## Deployment Requirements

The framework runs on Python 3.10 or later. Run the migration kit on Python 3.12 or later: on 3.10 and 3.11 its test witness cannot run, and the result reads INCONCLUSIVE. The kit also needs PyYAML (`scripts/migration_kit/requirements.txt`) and pytest.

## Upgrade Guide

Follow `handoffs/REMOTE_MIGRATION_MESSAGE_v3.41.0.md`. The deployment contract is `DEPLOYMENT_SPEC_v3.41.0.yaml`.

## Smoke Test

Once, on the supervisor, after it has copied the migration kit (a member does not have the kit: it is not a template payload):

- `python3 -c "import sys, yaml, pytest; assert sys.version_info >= (3, 12)"` and `python3 scripts/migration_kit/release_checks_declared.py --help` both exit 0.

On each upgraded member, before the supervisor accepts the upgrade:

- The close skill matches its sha256, or the member merged every change of the template's skill into its own copy.
- Each script that applies to the member's template matches its sha256. For a copy the member changed, the row's source tests pass against it instead.
- The member's receipt lists no release test that failed or could not run. If one did, the upgrade is not accepted.

## Rollback

Revert the committed migration changes without rewriting shared history, or stay on the version you came from. Going back to a version before v3.40.2 brings back the old sign-off, which sends every file in the folder. A supervisor also puts back the kit it set aside. A defect found in v3.41.0 is fixed forward with a patch.

## Pilot tracking

Not filled at candidate time; pilot receipts are recorded after publication.
