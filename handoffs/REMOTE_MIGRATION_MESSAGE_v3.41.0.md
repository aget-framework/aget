# Migration Message: v3.39.0 to v3.40.2 to v3.41.0

**Date**: 2026-12-28
**From**: AGET Framework Manager
**To**: Remote Fleet Supervisors
**Target Version**: 3.41.0
**Previous Release**: v3.40.2
**Migration Path**: v3.39.0, v3.39.1, v3.40.0, v3.40.1 or v3.40.2 to v3.41.0, in one hop each. A fleet on an earlier version first migrates to v3.39.1 with `handoffs/REMOTE_MIGRATION_MESSAGE_v3.39.1.md`, then follows this message.
**Breaking Changes**: None new. A fleet that comes from before v3.40.2 also gets that release's changes of habit: read `release-notes/v3.40.2.md`.
**Release identity**: Publication is evidenced by the annotated tag `v3.41.0` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.41.0^{commit}'`.
**Currency note**: Read this message and any corrections from the producer's main branch. Check release availability and the tag's peeled commit before acting.

## What's New in v3.41.0

- **The closing line has one meaning.** `/aget-close-session` defines `--time-box M`, `--retro`, `--observations`, an option it does not know, and `after`. Tell the people who work with your agents: a close line that names an event which has not happened now holds the session open. Tell them too where agents did not follow the text (`release-notes/v3.41.0.md`, "Known and not repaired").
- **The launch plan** no longer loses the names of files that are reached through another file.

A fleet coming from an earlier version also receives the changes in between. Read the release notes of the versions you skip, but follow only this message's steps.

## Coming from v3.40.1 or earlier

v3.40.2 changed a habit and repaired scripts that sent a person's files. These steps of that release still apply:

- Tell the people who work with agents of the advisor, consultant, developer, spec-engineer, supervisor and worker templates before you upgrade: wind-down and sign-off commit only the files added with `git add`, and sign-off no longer saves everything by itself.
- If an old sign-off ever sent a password or key, replace that password or key. The upgrade does not take it back.
- Before the first new sign-off in an upgraded agent, look at its unsent commits and its staged files. An old wind-down may have committed or staged files that nobody added, and the next sign-off sends them. `git log -c --name-only --format= --branches --not --remotes` names the files in the commits (with several remotes, write `--remotes=<name>` for the one that sign-off sends to); `git status --short` shows a staged file with a letter in the first column.
- After the batch, in a commit of its own, copy the new wind-down and sign-off lines of `AGENTS.md` by hand into your own file and into members of the developer and worker templates.
- Several faults by which the clean-up script, the document organizer, the installer, `setup.sh` and the core's migration scripts lost a person's files are repaired; `release-notes/v3.40.2.md`, "Known and not repaired", names the cases that remain.
- Going back to a version before v3.40.2 brings back the old sign-off, which sends every file in the folder.

## Migration Target

In `.aget/migration_target.json`, set `from` to the version the members of the batch read (3.39.0, 3.39.1, 3.40.0, 3.40.1 or 3.40.2) and `to` to `3.41.0`. One kit run takes one `from`: run members on different versions as separate runs; a mixed batch was not tried. Unset any `AGET_MIGRATION_*` environment overrides left from an earlier run. The kit derives its batch slug from the major and minor version (`v341`); read the SOP's setup table (`sops/SOP_fleet_migration.md`, the rows "Release target" and "Records") before starting, and check `register_pin` and `pinned_members`.

## Upgrade

1. **Copy the kit again.** Set your installed `scripts/migration_kit/` aside outside your repository, copy the whole folder from the core clone at the tag `v3.41.0`, and commit it, naming the clone's commit. Copy `sops/SOP_fleet_migration.md` from the same tag.
2. **Check the kit.** The kit needs Python 3.12 or later. `python3 -c "import sys, yaml, pytest; assert sys.version_info >= (3, 12)"` and `python3 scripts/migration_kit/release_checks_declared.py --help` must both exit 0.
3. **Upgrade yourself, then your pilots, then the rest**, as `sops/SOP_fleet_migration.md` describes (Wave-0, then the kit batch procedure). Wave-0 brings only `scripts` and `tests`.
   - Every supervisor also copies `.claude/skills/aget-close-session/SKILL.md` from the supervisor template at `v3.41.0` into its own folder (a protected file: the principal applies it, or says so to your session). If you changed yours, keep it and merge as in step 5.
   - A supervisor that comes from v3.40.1 or earlier also copies these from the supervisor template at `v3.41.0` before it runs its tests: `setup.sh`, `validate.sh`, `.aget/patterns/github/migrate_issues.py`, the files `commit_verification.py`, `wind_down.py` and `wind_down_safe.py` in `.aget/patterns/session/`, and `src/aget/patterns/session/wind_down.py`. Where you changed one, merge instead.
   - If a member that comes from v3.40.1 or earlier changed its own `scripts/session_protocol.py`, the kit's launch planner stops with `InspectionFailed` and writes no plan; nothing is lost. This concerns members of the advisor, consultant, developer, spec-engineer and supervisor templates. The way out: in the member, commit its changed file, put the template's file of the member's present version in its place and commit that. Run the kit. Then merge the member's own lines from the first commit into the new file and commit that. On that commit, run the member's tests again, with the release tests that its launch packet lists, and record the commit's id and the results. The kit's receipt describes the member before your merge, so do not accept the upgrade on the receipt alone. Until the merge is done, do not wind down or sign off with these scripts: the old file commits every file. These two are commits your remote does not have yet: name them on the push line (`sops/SOP_fleet_migration.md`, step B0).
4. **Read each launch packet before you approve it.** It lists the release tests this member will run, the ones it will not run and why, the security scan its CI declares, and every unprotected file the plan places.
5. **Apply the protected write list.** The close skill is under `.claude/`, so it is on that list, which the principal applies. A member that changed its close skill keeps it: merge into it every change of the template's skill. In a clone of the member's template, `git diff v3.40.2 v3.41.0 -- .claude/skills/aget-close-session/SKILL.md` shows them all (the skill did not change between v3.39.0 and v3.40.2).
6. **Read each receipt.** A release test that failed or could not run means the upgrade is not accepted.
7. **Coming from v3.40.1 or earlier, look for old session scripts in each upgraded member, before you accept it.** The kit keeps a script the member changed. This line, run in the member's folder, finds Python files to read:

   ```bash
   find -L . -name '*.py' -not -path '*/tests/*' -exec grep -lE 'add[^a-z]+-A' {} +
   ```

   Read each file it names. A match is not proof of a fault: in your own repository it names `scripts/migration_kit/after_run_check.py`, which only mentions the command in a comment. An empty result is not proof either: look also at what "Three things the line does not see" in `release-notes/v3.40.2.md` names (`scripts/session_logger.sh`, the old clean-up script, and the wind-down and sign-off lines of `AGENTS.md` or `CLAUDE.md`). Merge the new version into every old one before anyone signs off with it, run the member's tests, and record what you read.

The sha256 values are in `handoffs/RELEASE_HANDOFF_v3.41.0.md` and `DEPLOYMENT_SPEC_v3.41.0.yaml`. Protected files are `AGENTS.md`, `CLAUDE.md` and `.claude/`. The member's session edits the version carriers.

## Report Back

Report the target version, the kit run's outcome, any release test that did not pass, any changed copy that still waits for its merge, and any member where an old script still waits for its merge. A producer-written check is not receiver acceptance.

## Rollback

Revert the committed migration changes without rewriting shared history, or stay on the version you came from. Put back the kit you set aside. A defect found in v3.41.0 is fixed forward with a patch.

## References

`release-notes/v3.41.0.md`, `handoffs/RELEASE_HANDOFF_v3.41.0.md`, `DEPLOYMENT_SPEC_v3.41.0.yaml`, `sops/SOP_fleet_migration.md`.
