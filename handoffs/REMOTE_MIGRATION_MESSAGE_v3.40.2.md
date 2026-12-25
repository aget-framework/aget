# Migration Message: v3.39.1, v3.40.0 or v3.40.1 to v3.40.2

**Date**: 2026-12-24
**From**: AGET Framework Manager
**To**: Remote Fleet Supervisors
**Target Version**: 3.40.2
**Previous Release**: v3.40.1
**Migration Path**: v3.39.1, v3.40.0 or v3.40.1 to v3.40.2, in one hop each. A fleet on an earlier version first migrates to v3.39.1 with `handoffs/REMOTE_MIGRATION_MESSAGE_v3.39.1.md`, then follows this message.
**Breaking Changes**: No file format changes. Four commands now stop with an error where they went on before: `migrate_issues.py` without `--repo`, `generate_agents_zsh.py` and `generate_template_ontology.py` when the output file exists, and `setup.sh` when it runs a second time. One habit changes: see the next section.
**Release identity**: Publication is evidenced by the annotated tag `v3.40.2` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.40.2^{commit}'`.
**Currency note**: Read this message and any corrections from the producer's main branch. Check release availability and the tag's peeled commit before acting.

## What's New in v3.40.2

- **Wind-down and sign-off commit only the files that were added with `git add`**, in agents of the advisor, consultant, developer, spec-engineer, supervisor and worker templates. Up to v3.40.1 both committed every file that Git does not ignore, and sign-off sent them, a `.env` file included; the supervisor template already left out `.env`, but not a name like `.env.local`. Tell the people who work with these agents before you upgrade: sign-off no longer saves everything by itself.
- If an old sign-off ever sent a password or key, replace that password or key. The upgrade does not take it back.
- Before the first new sign-off in an upgraded agent, look at its unsent commits and its staged files. An old wind-down may have committed or staged files that nobody added, and the next sign-off sends them. `git log -c --name-only --format= --branches --not --remotes` names the files in the commits (with several remotes, write `--remotes=<name>` for the one that sign-off sends to), `git status --short` shows a staged file with a letter in the first column.
- Several faults by which the clean-up script, the document organizer, the installer, the supervisor's `setup.sh` and the core's migration scripts lost a person's files are repaired. `release-notes/v3.40.2.md`, "Known and not repaired", names the cases that remain; copy the folder of the agent before you run one of these scripts.

A fleet coming from an earlier version also receives the changes in between. Read `release-notes/v3.40.0.md` and `release-notes/v3.40.1.md` for what changed, but follow only this message's steps.

## Migration Target

In `.aget/migration_target.json`, set `from` to the version the members of the batch read (3.39.1, 3.40.0 or 3.40.1) and `to` to `3.40.2`. One kit run takes one `from`: run members on different versions as separate runs; a mixed batch was not tried. Unset any `AGET_MIGRATION_*` environment overrides left from an earlier run. The kit derives its batch slug from the major and minor version (`v340`), so a 3.40.2 run reuses the slug of an earlier 3.40 run; read the SOP's setup table (`sops/SOP_fleet_migration.md`, the rows "Release target" and "Records") before starting it, and check `register_pin` and `pinned_members`.

## Upgrade

1. **Copy the kit again.** Set your installed `scripts/migration_kit/` aside outside your repository, copy the whole folder from the core clone at the tag `v3.40.2`, and commit it, naming the clone's commit. Copy `sops/SOP_fleet_migration.md` from the same tag.
2. **Check the kit.** The kit needs Python 3.12 or later. `python3 -c "import sys, yaml, pytest; assert sys.version_info >= (3, 12)"` and `python3 scripts/migration_kit/release_checks_declared.py --help` must both exit 0.
3. **Upgrade yourself, then your pilots, then the rest**, as `sops/SOP_fleet_migration.md` describes (Wave-0, then the kit batch procedure). Wave-0 brings only `scripts` and `tests`. Before you run your tests, also copy these from the supervisor template at `v3.40.2`: `setup.sh`, `validate.sh`, `.aget/patterns/github/migrate_issues.py`, the files `commit_verification.py`, `wind_down.py` and `wind_down_safe.py` in `.aget/patterns/session/`, and `src/aget/patterns/session/wind_down.py`. Where you changed one, merge instead.
   If a member changed its own `scripts/session_protocol.py`, the kit's launch planner stops with `InspectionFailed` and writes no plan; nothing is lost. This concerns members of the advisor, consultant, developer, spec-engineer and supervisor templates. The way out: in the member, commit its changed file, put the template's file of the member's present version in its place and commit that. Run the kit. Then merge the member's own lines from the first commit into the new file, as in step 6.
4. **Read each launch packet before you approve it.** It lists the release tests this member will run, the ones it will not run and why, the security scan its CI declares, and every unprotected file the plan places.
5. **Read each receipt.** A release test that failed or could not run means the upgrade is not accepted.
6. **Look for old session scripts in each upgraded member.** The kit keeps a script the member changed. In the member's folder, this line should print nothing:

   ```bash
   find -L . -name '*.py' -not -path '*/tests/*' -exec grep -lE 'add[^a-z]+-A' {} +
   ```

   A script it names still commits every file. Merge the new version into it before anyone signs off with it. In your own repository it also names `scripts/migration_kit/after_run_check.py`, which only mentions the command in a comment.

The sha256 values are in `handoffs/RELEASE_HANDOFF_v3.40.2.md` and `DEPLOYMENT_SPEC_v3.40.2.yaml`. Protected files are `AGENTS.md`, `CLAUDE.md` and `.claude/`. The separate protected write list, which the principal applies, holds the `.claude/` changes and only the version line of `AGENTS.md`. The member's session edits the version carriers. After the batch, in a commit of its own, copy the new wind-down and sign-off lines of `AGENTS.md` by hand into your own file and into members of the developer and worker templates.

## Report Back

Report the target version, the kit run's outcome, any release test that did not pass, any changed copy that still waits for its merge, and any member where the search line still names a script. A producer-written check is not receiver acceptance.

## Rollback

Revert the committed migration changes without rewriting shared history, or stay on the version you came from. Put back the kit you set aside. Going back brings back the old sign-off, which sends every file in the folder. A defect found in v3.40.2 is fixed forward with a patch.

## References

`release-notes/v3.40.2.md`, `handoffs/RELEASE_HANDOFF_v3.40.2.md`, `DEPLOYMENT_SPEC_v3.40.2.yaml`, `sops/SOP_fleet_migration.md`.
