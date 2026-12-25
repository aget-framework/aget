# Release Handoff: AGET v3.40.2

**Date**: 2026-12-24 (candidate record date; the GitHub Release object records the publication date). Previous release: v3.40.1. Publication is evidenced by the annotated tag `v3.40.2` and its GitHub Release object. Read the peeled commit with `git rev-parse 'v3.40.2^{commit}'`.

## Release Summary

A patch release that repairs faults by which the framework's own scripts sent, overwrote or deleted a person's files. The rare cases that remain are in `release-notes/v3.40.2.md` under "Known and not repaired". People will notice one change: in agents of the advisor, consultant, developer, spec-engineer, supervisor and worker templates, wind-down and sign-off commit only the files that were added with `git add`. Up to v3.40.1 both committed every file that Git does not ignore, and sign-off sent them. Supported routes: v3.39.1, v3.40.0 and v3.40.1 to v3.40.2, each in one kit run.

## Context for External Fleets

Tell each person who works with an upgraded agent about the new habit before the upgrade: **sign-off no longer saves everything by itself.** A file that nobody added stays on that one computer. Commits that an old wind-down made and nobody has sent yet still go along with the next sign-off: the migration message says how to look at them first.

If an old sign-off ever sent a password or key, this release does not take it back. That password or key must be replaced.

The migration kit itself did not change in this release. A supervisor copies the whole `scripts/migration_kit/` folder again from the core clone at the tag. A fleet that has not reached v3.39.1 migrates to v3.39.1 first. The batch procedure is `sops/SOP_fleet_migration.md`.

## Script Deployment

Every script comes from the member's own template at the tag, unless the row says core. sha256 values not shown here are in `DEPLOYMENT_SPEC_v3.40.2.yaml`.

| Recipient | Deploy | Verify |
|---|---|---|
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
| Supervisors | the whole `scripts/migration_kit/` folder and `sops/SOP_fleet_migration.md`, from the core | `python3 scripts/migration_kit/release_checks_declared.py --help` exits 0; `prepare_launch.py` sha256 `8e5970c9df5ca21625691a2d94ceddc9ae5b479abc7dc254cd4daca9bef5d7f5` |

A copy that is unchanged from the from-version is replaced. **A copy the member changed is kept**, and the member merges the new lines into it. Until that is done, a kept session script still commits and sends everything. So in every upgraded member, run this line in its folder:

```bash
find -L . -name '*.py' -not -path '*/tests/*' -exec grep -lE 'add[^a-z]+-A' {} +
```

It should print nothing. It looks at Python files only, so it does not name an old `session_logger.sh` in the `scripts` folder, whose `end` command commits the log folder. A script it names is an old one: do not use it to sign off before it is replaced. In a supervisor that holds the migration kit, it also names `scripts/migration_kit/after_run_check.py`, which only mentions the command in a comment.

The kit leaves a member's `README.md` and `CHANGELOG.md` alone. `AGENTS.md`, `CLAUDE.md` and `.claude/` are protected files. The protected write list holds the `.claude/` changes and, for `AGENTS.md`, only the `@aget-version` line. In supervisors and in members of the developer and worker templates, the wind-down and sign-off lines of `AGENTS.md` changed too. Copy those lines by hand from the template at v3.40.2, in a separate commit after the batch: during the batch the halt check stops on them.

A supervisor that upgrades itself by Wave-0 receives scripts and tests. It copies the other changed files by hand, above all these: `setup.sh`, `validate.sh`, `.aget/patterns/github/migrate_issues.py`, the files `commit_verification.py`, `wind_down.py` and `wind_down_safe.py` in `.aget/patterns/session/`, and `src/aget/patterns/session/wind_down.py`.

If a member changed its own `session_protocol.py` in the `scripts` folder, the kit's launch planner stops with `InspectionFailed` and writes no plan; nothing is lost. This concerns members of the advisor, consultant, developer, spec-engineer and supervisor templates. The way out is in step 3 of the migration message.

## Breaking Changes

No file format changes. Four commands now stop with an error where they went on before: `migrate_issues.py` without `--repo`, `generate_agents_zsh.py` and `generate_template_ontology.py` when the output file exists, and `setup.sh` when it runs a second time. The changed habit of wind-down and sign-off is described above.

## Removals

None.

## Deployment Requirements

The framework runs on Python 3.10 or later. Run the migration kit on Python 3.12 or later: on 3.10 and 3.11 its test witness cannot run, and the result reads INCONCLUSIVE. The kit also needs PyYAML (`scripts/migration_kit/requirements.txt`) and pytest.

## Upgrade Guide

Follow `handoffs/REMOTE_MIGRATION_MESSAGE_v3.40.2.md`. The deployment contract is `DEPLOYMENT_SPEC_v3.40.2.yaml`.

## Smoke Test

Once, on the supervisor, after it has copied the migration kit (a member does not have the kit: it is not a template payload):

- `python3 -c "import sys, yaml, pytest; assert sys.version_info >= (3, 12)"` and `python3 scripts/migration_kit/release_checks_declared.py --help` both exit 0.

On each upgraded member, before the supervisor accepts the upgrade:

- The search line above prints nothing.
- Each script that applies to the member's template matches its sha256. For a copy the member changed, the row's source tests pass against it instead.
- The member's receipt lists no release test that failed or could not run. If one did, the upgrade is not accepted.

## Rollback

Revert the committed migration changes without rewriting shared history, or stay on the version you came from. A supervisor also puts back the kit it set aside. Going back brings back the old sign-off, which sends every file in the folder. A defect found in v3.40.2 is fixed forward with a patch.

## Pilot tracking

Not filled at candidate time; pilot receipts are recorded after publication.
