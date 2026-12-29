# Migration Message: to v3.41.1

**Date**: 2026-12-29
**From**: AGET Framework Manager
**To**: Remote Fleet Supervisors
**Target Version**: 3.41.1
**Previous Release**: v3.41.0
**Migration Path**: v3.39.0, v3.39.1, v3.40.0, v3.40.1, v3.40.2 or v3.41.0 to v3.41.1, in one hop each. A fleet on an earlier version first migrates to v3.39.1 with `handoffs/REMOTE_MIGRATION_MESSAGE_v3.39.1.md`, then follows this message.
**Breaking Changes**: None new. A fleet that comes from before v3.40.2 also gets that release's changes of habit: read `release-notes/v3.40.2.md`.
**Release identity**: Publication is evidenced by the annotated tag `v3.41.1` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.41.1^{commit}'`.
**Currency note**: Read this message and any corrections from the producer's main branch. Check release availability and the tag's peeled commit before acting.

## What's New in v3.41.1

- **Help for the next session to name the work left open.** Wind down asks for each open step, the person's own included, under `## Pending Work`; wake-up shows that section and lists the open goals of `governance/GOALS.md`. Tell the people who work with your agents: after finishing a listed step, wind down again, or the next wake-up may still list it. Tell them too the faults that remain (`release-notes/v3.41.1.md`, "Known faults, some of them new in this release").

A fleet coming from an earlier version also receives the changes in between. Read the release notes of the versions you skip, but follow only this message's steps.

## Before you accept any upgrade: two files the kit does not place

Members of the advisor, consultant, developer, spec-engineer and worker templates carry release tests that import `patterns/session/wake.py` and `patterns/housekeeping/doc_check.py`. The kit's launch plan does not place these two files, because it reads only the first name of a dotted import (`from patterns.session.wake import ...`). A member that lacks them gets those tests failing at collection, and under step 8 its upgrade is not accepted until you have placed them: **step 7**. This was so at v3.40.2 and v3.41.0 too. The launch-plan repair that v3.41.0 announced was for files reached through another file, not for this. Some worker members also lack a link that the kit does not make: it is in step 7 too.

## Coming from v3.40.1 or earlier

v3.40.2 changed a habit and repaired scripts that sent a person's files. These steps of that release still apply:

- Tell the people who work with agents of the advisor, consultant, developer, spec-engineer, supervisor and worker templates before you upgrade: wind-down and sign-off commit only the files added with `git add`, and sign-off no longer saves everything by itself.
- If an old sign-off ever sent a password or key, replace that password or key. The upgrade does not take it back.
- Before the first new sign-off in an upgraded agent, look at its unsent commits and its staged files. An old wind-down may have committed or staged files that nobody added, and the next sign-off sends them. `git log -c --name-only --format= --branches --not --remotes` names the files in the commits (with several remotes, write `--remotes=<name>` for the one that sign-off sends to); `git status --short` shows a staged file with a letter in the first column.
- After the batch, in a commit of its own, copy the new wind-down and sign-off lines of `AGENTS.md` by hand into your own file and into members of the developer and worker templates.
- Several faults by which the clean-up script, the document organizer, the installer, `setup.sh` and the core's migration scripts lost a person's files are repaired; `release-notes/v3.40.2.md`, "Known and not repaired", names the cases that remain.
- Going back to a version before v3.40.2 brings back the old sign-off, which sends every file in the folder.

## Migration Target

In `.aget/migration_target.json`, set `from` to the version the members of the batch read (3.39.0, 3.39.1, 3.40.0, 3.40.1, 3.40.2 or 3.41.0) and `to` to `3.41.1`. One kit run takes one `from`: run members on different versions as separate runs; a mixed batch was not tried. Unset any `AGET_MIGRATION_*` environment overrides left from an earlier run. The kit derives its batch slug from the major and minor version (`v341`); read the SOP's setup table (`sops/SOP_fleet_migration.md`, the rows "Release target" and "Records") before starting, and check `register_pin` and `pinned_members`.

**If you ran a v3.41.0 batch:** both releases have the slug `v341`, so both use `data/v341_ledger/records.json` and the batch folders under `migration/v341/`. Give this run batch numbers that neither holds yet. A recorded launch line is bound to the batch number alone, so a reused number could start this run on the old line.

## Upgrade

1. **Copy the kit again.** Set your installed `scripts/migration_kit/` aside outside your repository, copy the whole folder from the core clone at the tag `v3.41.1`, and commit it, naming the clone's commit. Copy `sops/SOP_fleet_migration.md` from the same tag.
2. **Check the kit.** The kit needs Python 3.12 or later. `python3 -c "import sys, yaml, pytest; assert sys.version_info >= (3, 12)"` and `python3 scripts/migration_kit/release_checks_declared.py --help` must both exit 0.
3. **Upgrade yourself, then your pilots, then the rest**, as `sops/SOP_fleet_migration.md` describes (Wave-0, then the kit batch procedure). Wave-0 brings only `scripts` and `tests`.
   - **Also take `sessions/README.md`** in every supervisor and every pilot you migrate by hand whose template has it (advisor, consultant, developer, spec-engineer, supervisor, worker): copy it where yours is unchanged, or rename its "Next Actions" row to "Pending Work". A new test reads that row and fails on the old one.
   - Every supervisor also copies `.claude/skills/aget-wind-down/SKILL.md` and `.claude/skills/aget-close-session/SKILL.md` from the supervisor template at `v3.41.1` into its own folder (protected files: the principal applies them, or says so to your session). If you changed yours, keep it and merge as in step 5.
   - A supervisor that comes from v3.40.1 or earlier also copies these from the supervisor template at `v3.41.1` before it runs its tests: `setup.sh`, `validate.sh`, `.aget/patterns/github/migrate_issues.py`, the files `commit_verification.py`, `wind_down.py` and `wind_down_safe.py` in `.aget/patterns/session/`, and `src/aget/patterns/session/wind_down.py`. Where you changed one, merge instead.
   - If a member that comes from v3.40.1 or earlier changed its own `scripts/session_protocol.py`, the kit's launch planner stops with `InspectionFailed` and writes no plan; nothing is lost. This concerns members of the advisor, consultant, developer, spec-engineer and supervisor templates. The way out: in the member, commit its changed file, put the template's file of the member's present version in its place and commit that. Run the kit. Then merge the member's own lines from the first commit into the new file and commit that. On that commit, run the member's tests again, with the release tests that its launch packet lists, and record the commit's id and the results. The kit's receipt describes the member before your merge, so do not accept the upgrade on the receipt alone. Until the merge is done, do not wind down or sign off with these scripts: the old file commits every file. These two are commits your remote does not have yet: name them on the push line (`sops/SOP_fleet_migration.md`, step B0).
4. **Read each launch packet before you approve it.** It lists the release tests this member will run, the ones it will not run and why, the security scan its CI declares, and every unprotected file the plan places.
5. **Apply the protected write list.** The two skills are under `.claude/`, so they are on that list, which the principal applies. A member that changed one keeps it: merge into it every change of the template's skill. In a clone of the member's template, `git diff v3.41.0 v3.41.1 -- .claude/skills` shows the changes of this release; a member that comes from before v3.41.0 also takes `git diff v3.40.2 v3.41.0 -- .claude/skills/aget-close-session/SKILL.md`.
6. **Copy the new lines of `AGENTS.md` by hand.** `git diff v3.41.0 v3.41.1 -- AGENTS.md` in a clone of the member's template shows them among the version numbers: two for the developer template, none for advisor and consultant, one for the others. The developer template's new test reads its template only, not a member.
7. **Place two files the launch plan does not** (known since v3.40.2). Members of the advisor, consultant, developer, spec-engineer and worker templates carry release tests that import `patterns/session/wake.py` and `patterns/housekeeping/doc_check.py`. After the kit run, and before you run such a member's tests: if it lacks one of the two, copy it from its own template at `v3.41.1` to the same path, commit it, and say in your report where you did. Never overwrite a file the member already has. A worker member that also lacks the link `session_protocol.py` in its `scripts` folder fails installer tests before the upgrade and after it, because the launch plan does not make that link either: where the member has `aget_session_protocol.py` in that folder, make the link there as the template has it (`ln -s aget_session_protocol.py session_protocol.py`, run inside the member's `scripts` folder), commit it and report it.
8. **Read each receipt.** A release test that failed or could not run means the upgrade is not accepted; one that failed only for a file of step 7 is run again after that step, and the result recorded.
9. **Coming from v3.40.1 or earlier, look for old session scripts in each upgraded member, before you accept it.** The kit keeps a script the member changed. This line, run in the member's folder, finds Python files to read:

   ```bash
   find -L . -name '*.py' -not -path '*/tests/*' -exec grep -lE 'add[^a-z]+-A' {} +
   ```

   Read each file it names. A match is not proof of a fault: in your own repository it names `scripts/migration_kit/after_run_check.py`, which only mentions the command in a comment. An empty result is not proof either: look also at what "Three things the line does not see" in `release-notes/v3.40.2.md` names (`scripts/session_logger.sh`, the old clean-up script, and the wind-down and sign-off lines of `AGENTS.md` or `CLAUDE.md`). Merge the new version into every old one before anyone signs off with it, run the member's tests, and record what you read.

The sha256 values are in `handoffs/RELEASE_HANDOFF_v3.41.1.md` and `DEPLOYMENT_SPEC_v3.41.1.yaml`. Protected files are `AGENTS.md`, `CLAUDE.md` and `.claude/`. The member's session edits the version carriers.

## Report Back

Report the target version, the kit run's outcome, any release test that did not pass, any changed copy that still waits for its merge, and any member where an old script still waits for its merge. A producer-written check is not receiver acceptance.

## Rollback

Revert the committed migration changes without rewriting shared history, or stay on the version you came from. Put back the kit you set aside. A defect found in v3.41.1 is fixed forward with a patch.

## References

`release-notes/v3.41.1.md`, `handoffs/RELEASE_HANDOFF_v3.41.1.md`, `DEPLOYMENT_SPEC_v3.41.1.yaml`, `sops/SOP_fleet_migration.md`.
