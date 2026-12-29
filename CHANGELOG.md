# Changelog

All notable changes to the AGET Framework will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

**Note**: This CHANGELOG reflects the public aget-framework/aget repository. For complete version history including release gaps and template-specific changes, see [VERSION_HISTORY.md](docs/VERSION_HISTORY.md).

---

## [Unreleased]

Items confirmed in-flight for a future release (latest released: **3.41.1**). Per Keep a Changelog 1.1.0 forward-work convention.

- Issue-governance spec delta for the `/aget-file-issue` pre-filing probes (skill layer shipped in 3.26.0; formal requirement rides the next spec pass).
- Template `/aget-file-issue` structural refresh (routing + probe steps to all templates; fleet routing propagation staged per the 3.26.0 rollout decision).
- **Traceability ratchet**: the test-requirement floor rises +5pp per minor release from the v3.29 measured floor.

## [3.41.1] - 2026-12-29

The next session names the work you left open. Previous release: v3.41.0. Supported routes: v3.39.0, v3.39.1, v3.40.0, v3.40.1, v3.40.2 and v3.41.0 to v3.41.1, each in one kit run.

### Fixed

- Wind down and the close skill ask for open steps as bullets under `## Pending Work`, the heading that wake-up shows, and for the reason beside each decision (`/aget-wind-down`, `/aget-close-session`).
- Wake-up lists the open goals of `governance/GOALS.md` (`scripts/wake_up.py`; `show_open_goals`).
- `AGENTS.md` of eleven templates names the heading for open steps, and the developer template's wake-up shows what the newest note leaves open.
- `sessions/README.md` of six templates calls the section "Pending Work".

For the faults that remain, and what was shown, see [release-notes/v3.41.1.md](release-notes/v3.41.1.md).

## [3.41.0] - 2026-12-28

You can close a session with one line whose options have one meaning. Previous release: v3.40.2. Supported routes: v3.39.0, v3.39.1, v3.40.0, v3.40.1 and v3.40.2 to v3.41.0, each in one kit run.

### Changed

- **The options of the closing line have one meaning.** `/aget-close-session` (now 1.1.0, in the core and all 13 templates) defines `--time-box M`, `--retro`, `--observations`, an option it does not know, and a line that begins with `after`.
- The close may call `date` on its own for a time box, and writes the session note when wind-down made none.

### Fixed

- The migration kit's launch plan names the files that a names-only file reaches through another file (`scripts/migration_kit/prepare_launch.py`).
- `specs/AGET_FRICTION_SPEC.md` 1.1.1: the maintainers' private lesson numbers are removed; no requirement changed.
- One passage of `sops/SOP_release_process.md` is reworded.

### Added

- A security policy (`SECURITY.md`), and the issue forms warn not to post sensitive data.

For details see [release-notes/v3.41.0.md](release-notes/v3.41.0.md).

## [3.40.2] - 2026-12-24

Previous release: v3.40.1. Supported routes: v3.39.1, v3.40.0 and v3.40.1 to v3.40.2, each in one kit run.

### Changed

- **In six templates (advisor, consultant, developer, spec-engineer, supervisor, worker), wind-down and sign-off commit only the files you added with `git add`.** Every other file you made or changed stays on your computer; the scripts name what was left out, but not files that Git ignores, and at most twenty names in each list. Commits that are not sent yet still go along, also those an old wind-down made. Up to v3.40.1 both committed every file that Git does not ignore, and sign-off sent them, a `.env` file included; the supervisor template already left out `.env`, but not a name like `.env.local`. An agent or project set up earlier keeps its old scripts until they are replaced: see [release-notes/v3.40.2.md](release-notes/v3.40.2.md).

### Fixed

- `scripts/run_suite_gated.py --bisect` puts unsaved edits back, also after Ctrl-C; the release notes name the cases in which it cannot. Before, it ran `git checkout -- .` and they were lost.
- `scripts/migrate_template_to_v3.py` archives `docs/` instead of deleting it, and replaces nothing in an earlier archive.
- `scripts/migrate_ldoc_to_v2.py` and `scripts/migrate_spec_headers.py` leave a file unchanged when they would lose header text.
- `scripts/generate_template_ontology.py` and `scripts/generate_agents_zsh.py` do not write over files that exist. With `--all`, the ontology generator obeys `--output-dir`.
- `scripts/permission_cleanup.py`, in the core and all 13 templates: a second run on the same day keeps the first backup.
- `scripts/instantiate_template.py` says when PyYAML is missing, and writes the persona that six templates test for.
- The start pages name the packages the checks need and fetch every folder they use. The core's pages use agent names the creation script accepts.

No file format changes. Four commands now stop with an error where they went on before: `migrate_issues.py` without `--repo`, `generate_agents_zsh.py` and `generate_template_ontology.py` when the output file exists, and `setup.sh` when it runs a second time. The changed habit is the first entry above. For details see [release-notes/v3.40.2.md](release-notes/v3.40.2.md).

## [3.40.1] - 2026-12-23

Previous release: v3.40.0. Supported routes: v3.39.1 to v3.40.1 and v3.40.0 to v3.40.1, each in one kit run.

### Fixed

- **Migration kit** (`scripts/migration_kit/prepare_launch.py`, sha256 `8e5970c9df5ca21625691a2d94ceddc9ae5b479abc7dc254cd4daca9bef5d7f5`): an upgrade no longer adds four files that the release does not list to a member that lacks them (`patterns/session/wake.py`, `patterns/session/wind_down.py`, `patterns/session/sign_off.py` and `check_compatibility.py` from the `scripts` folder). Two shipped files, `sync_checker.py` (in the `scripts` folder of five templates) and its test, only name the first three; the import closure read those names as dependencies and gave the reason "a shipped test needs it". They are now recorded as named and not installed. A file that names one of the four by a quoted or joined path still brings it in; a dotted import such as `from patterns.session.wake import X` is not followed, as in v3.40.0. A member's own copy of any of the four files is no longer compared with the release or listed for merge when nothing but `sync_checker.py` or its test leads to it.
- **Supervisor and spec-engineer templates**: the Quick Start step "Configure identity" told a new user to set `"domain": "your-domain"`, which each template's own identity test rejects. The step now shows the accepted value (`supervision`, `specification-engineering`). The supervisor template's `CUSTOMIZATION_GUIDE.md` line offering `"coordination"` is corrected the same way.

No breaking change. For details see [release-notes/v3.40.1.md](release-notes/v3.40.1.md).

## [3.40.0] - 2026-12-22

Previous release: v3.39.1. Supported upgrade route: v3.39.1 to v3.40.0 in one hop.

### Added

- **Weekly friction report** (`scripts/friction_weekly_report_ext.py`, core and supervisor template): turns one ranked friction review into a dated page with a line where the principal types a choice. If the review is not complete, the page says so, calls the order provisional and names every member that did not read complete.
- **Release tests in the migration launch packet** (`scripts/migration_kit/prepare_launch.py`, `release_checks_declared.py`): a member's upgrade instructions name the release's own tests that the member holds, one pytest command each, before the last full test run. Tests that do not apply are listed with the reason.
- **Declared security scan in the launch packet** (`scripts/migration_kit/member_scan_declared.py`): the packet shows which security scan the member's own CI declares. The migration does not run that scan.
- **Contributor sign-off** (`CONTRIBUTING.md`): every commit in a pull request carries a Developer Certificate of Origin 1.1 sign-off (`git commit -s`).
- **Specifications**: CAP-SEC-009 (non-security digests are marked; `specs/AGET_SECURITY_SPEC.md` 1.2.0) and CAP-MIG-021 (release tests and declared scan in the launch packet; `specs/AGET_MIGRATION_SPEC.md` 1.8.0).

### Fixed

- In all 13 templates, the MD5 file fingerprint in `scripts/fleet_scope.py` (and in `sync_checker.py`, which 5 of them have) is marked `usedforsecurity=False`, so Bandit rule B324 no longer reports it. The fingerprint values are unchanged. The core copy was fixed in v3.39.1.
- The two by-hand routes of `sops/SOP_fleet_migration.md` (the supervisor's own upgrade, and a pilot upgraded by hand) apply every script and test that a release added or changed. Before, they copied three session scripts only, so a supervisor could read 3.40.0 without this release's files.
- The version edits in the same file change only the version number; before, a pilot upgraded by hand lost any text that followed `@aget-version` on its line. A second run of the by-hand routes keeps a merge in progress, and the routes stop when one of the three session script paths is a folder.

### Behaviour changes

- `prepare_launch.py` stops, and makes no packet, when the target release's deployment specification is malformed.
- A release test that fails, or cannot run, keeps that member's upgrade from being recorded as accepted.

No breaking change. For details see [release-notes/v3.40.0.md](release-notes/v3.40.0.md).

## [3.39.1] - 2026-12-18

### Fixed
- `scripts/friction_review_ext.py` (sha256 `999e88af8313bc8b1c23dce3919a0e57679eb2d9f7806ddc2bbfdb1bd92a199b`): the git blob id is a SHA-1 identifier, not a security hash; that call is now marked `usedforsecurity=False`, so the B324 finding on it is gone from a member's security scan.
- `scripts/capture_friction.py` (sha256 `3629cf550032dbd9413416385996ee3383c65827f50d33326c1b4a0f9f4a47a5`) and `scripts/friction_review_ext.py`: in a git repository, a retried capture whose first attempt left no recovery mark now repairs the missing mark, or is refused, instead of reporting success with the mark missing, and the hook reads one stable client event ID: an `event_id` that is non-blank text or an integer is used (an integer is read as its text; before, a non-zero integer ID such as 12345 made the hook report UNAVAILABLE and drop the capture); blank text and any other type are ignored, and then a valid `message_id` is used if present, else the report is captured with no usable ID.
- `scripts/wind_down.py` (sha256 `27654d2df23faa216b76efddd58657558cd826187dc2310d442dea892da3c219`): a second wind-down in the same minute no longer overwrites the earlier session record; it creates the next free `_2`, `_3` file.
- `scripts/fleet_scope.py` (sha256 `e3cc98abf9f9ff432c1e653065e2b8e2e9d9d7308eb8ec001eb4a12cc722064f`): the MD5 fingerprint is marked `usedforsecurity=False`; the fingerprint value is unchanged.

No new capability and no breaking change. For details see [release-notes/v3.39.1.md](release-notes/v3.39.1.md).

## [3.39.0] - 2026-12-07

Previous release: v3.38.0. Supported upgrade route: v3.38.0 to v3.39.0 in one hop. The migration kit is unchanged.

### Added

- **Local friction capture** (`scripts/capture_friction.py`, sha256 `a2449eb77c68d6d3b9458ab75153ca6a896dfda3dbc9adbe8304ca27ece0e6ab`): a marked friction report is recorded verbatim in `sessions/friction_captures.md` under a durable capture ID; a repeated delivery of one event whose payload carries an event or message ID recovers the first ID, and an ID reused with a different body is refused as UNAVAILABLE.
- **Sorting and ranked review** (`scripts/friction_review_ext.py`, sha256 `cfb007060596ce42934b5e3ab1662126063b0f7321b6dc0dda73754691629aa2`): `triage` records the owner's decision in `.aget/logs/friction_ledger.jsonl` (the same decision counts once; a correction names the revision it replaces); `review` ranks a supervisor's members, lists pending capture IDs, and marks an unreadable member UNAVAILABLE and the whole review INCOMPLETE. The first review of a fleet is an owner act (`--baseline`).
- **Every template** ships the capture hook wired in `.claude/settings.json`; the core and every template ship the sorting skill `.claude/skills/aget-record-friction/SKILL.md`; the supervisor template adds the weekly friction review to `sops/SOP_fleet_coordination.md`.
- `specs/AGET_FRICTION_SPEC.md` v1.1.0: CAP-FRIC-005-04 and -05, V-FRIC-005 per template, CAP-FRIC-007-01 to -08 (local-first fleet harvest), V-FRIC-007.

### Behaviour changes

A member that adopts the settings records captures in `sessions/friction_captures.md` and decisions in `.aget/logs/friction_ledger.jsonl`; `sessions/FRICTION_LEDGER.md` is read as legacy history and never edited. In a member that tracks `sessions/`, the first capture and first triage make a clean-tree check read the member as dirty until both paths are ignored, or committed only to a repository whose remote stays private to the principal (the capture file holds verbatim notes: never push it to a public remote). A member whose `scripts/capture_friction.py` is not the S1 script (the published v3.38 hook, a customized hook, or none) stays INCOMPLETE in the review until the S1 script replaces it; the review reads the hook file, and checks the harness configuration only with `hook_receipts: true`, and then under any event, so moving the command to another event later goes unnoticed.

### Not changed by this release

- `scripts/health_check.py` skipped-check absorption and the 27 non-wind-down checks in a receiver's `tests/test_wave_repairs.py` (a receiver file, not part of this release), deferred to v3.39.0 by `CAP-REL-038-03`, are not delivered here and carry to the next release.
- The migration kit, `scripts/wind_down.py` and the kit defects in `handoffs/CORRECTIONS_v3.37.0.md` section 2 are unchanged.

See `release-notes/v3.39.0.md`, `handoffs/RELEASE_HANDOFF_v3.39.0.md` and `handoffs/REMOTE_MIGRATION_MESSAGE_v3.39.0.md`.

## [3.38.0] - 2026-11-30

Previous release: v3.37.1 (retaining its zero-day release-age default). Supported upgrade routes: v3.37.1, v3.37.0, and v3.36.0 (one hop). The tag is cut only after a producer copy proof on real copies of the starting states passes; each receiving supervisor proves the upgrade again at adoption.

### Changes by scope row

- **A1**: Absorb the delivered verified denominator, skipped-check count and pending-work Markdown into canonical wind-down, retaining the v3.37 timeout and process-group cleanup. Include `checks_skipped` whenever the report supplies a skipped count, including zero.
- **A2**: Recognize an exact, path-bound delivered version before authored-line classification (`scripts/migration_kit/delivered_versions.json` registers both the off-release v3.34 `scripts/wind_down.py` repair sha256 `1953be4fcd7b317fc98c71a77c993f5c30d82416840a00fd8e03ca118299b6cb` and the v3.37.1 resolved-file bridge `scripts/wind_down.py` sha256 `d333a55f122ba622cf30c80d13681076f0ec76d1b43ffc62697b8f3a1eaa371d`); edited neighbours remain held.
- **A3**: Deliver one exact receiver-test adaptation for existing `subprocess.run` stubs; this is not general stub compatibility and preserves the A1 wind-down bytes.
- **A4**: `specs/AGET_RELEASE_SPEC.md` v1.20.0 adds `CAP-REL-038` (Off-Release Delivery Closure) and `specs/AGET_MIGRATION_SPEC.md` v1.7.0 adds `CAP-MIG-020` (Delivered-Version Recognition), requiring off-release framework-delivered files at registered receivers to be recorded and either absorbed, retired, or explicitly deferred with target minor version and disposition.
- **A5**: The tag is cut only after a producer copy proof on real copies of the starting states passes, with negative controls and an outside review. It is a release condition, not a shipped file.
- **A6**: Behaviour-change disclosure (below).
- **A7**: Check whether merged files adopted release changes, including repair-mode, HEAD and already-adopted baseline handling.
- **A8**: Add the declared credential rule for member code on proof copies. Its limits are stated under Adoption notes.
- **B1**: Restrict superseded-line exemptions to GitHub Actions pins after positional and token-substitution review fixes.
- **B3**: Preserve the exit code of a hook that closes stdin early and close its stdin before another write error escapes.

### Fixes found by the producer copy proof

- **Wind-down**: a session start stored with a UTC offset no longer stops the wind-down with a `TypeError`; the duration is computed in a common time frame. One supervisor already carried this fix; the release now ships it. The A1 `scripts/wind_down.py` in core and all 13 templates is therefore sha256 `e8342db21bed9c89ad1f3d76780b46b0b633e8d0cc59ed045790dcbf9b97050d`; the digest `0c99742f9ea4aea951ca25f917bbb4c246cc517516490c1e21515a59d2be7169` of an earlier pre-release candidate does not apply.
- **Migration kit**: batch sessions raise Claude Code's Bash output capture to 150000 characters and its default and maximum command timeout to 50 minutes (`BASH_MAX_OUTPUT_LENGTH`, `BASH_DEFAULT_TIMEOUT_MS`, `BASH_MAX_TIMEOUT_MS`), so a long or slow suite run keeps the kit's report line. The report checks are unchanged: a longer output or run, a shorter timeout chosen for one call, or a managed output setting below the cap still reads INCONCLUSIVE.
- **Migration kit**: a receiver's baseline session no longer runs the member's own session-end hooks, so a member's wind-down cannot write a session note into its tree while the baseline is recorded; the migration session still runs every hook, and the tree check is unchanged.
- **Migration kit**: the kit's pytest report line is printed after pytest's short test summary, just before the count line, so a receiver whose run has many failing or erroring tests keeps it in the part of a long tool result a session shows; the report checks are unchanged.
- **Migration kit**: the after-run check reads the session's suite run again on Claude Code 2.1.310. That version's transcripts also hold `api-request-blob` records, copies of each request's calls under the same tool ids, and the check counted every call twice and read every session INCONCLUSIVE. A copy is no longer counted as a call; it must copy a call recorded before it, with the same command, and two recorded calls with one id still refuse.
- **Migration kit**: a merge session gets the configured source release's template text as the three-way base of each MERGE path, staged and sealed with the release bytes. Every line the release changed or added relative to that base takes the release's text, also where the member dropped or edited it (boilerplate, version stamps, workflow action pins); the member's other lines stay. A MERGE path whose release bytes equal the base needs no adoption, so the member's unchanged file is no longer read as the release not adopted. The base comes from the repository the release takes the path from, and a file that repository did not have at the previous release has an empty base, so its adoption is judged instead of read INCONCLUSIVE.
- **Migration kit**: the MERGE instruction tells the session to keep its own comment lines, also beside a line the release replaces, and never to replace the whole file with the release's copy. A release's version of a line still replaces the member's edit of that line. The prompt also asks the session to run its full suite last (after any narrower run) and to search with the Grep and Read tools, so the after-run check can judge both.
- **Migration kit**: a member's edit of a template-owned field the release changed no longer reads as a lost line, as the release's text replaces it: a version stamp (`**Version**:`, `# Version:`, a JSON `"version"`) and an action pin (tag or full SHA) of one action in one workflow job or step, each matched by identity and only where it occurs once in the previous release, the release and the member's file. Every other line of the member's stays required, including a comment beside a changed line, a line the release deleted, and a pin in a job the member added; the MERGE instruction says so for the last.
- **Migration kit**: the lines of a delivered version registered for a path, found by digest in the member's own history, are the framework's delivery where they still stand unchanged since that delivery, not the member's own lines, so a merge that takes the release's version of them is not read as losing them. A `.json` file's release lines are compared without a trailing comma, so a value adopted as an object's last member counts as adopted.
- **Migration kit**: the batch rehearsal's suite limit can be set per receiver (`--suite-timeout`), for a member whose full suite takes longer than the default 1,500 s; a run that hits the limit still reads as not complete, and its whole process group is killed, so no test worker outlives it.
- **Migration kit**: a merge session's suite selection that differs from its approved baseline selection only by test producer files the release itself placed, with the release's bytes at HEAD and in the working tree, counts as the approved selection; a member-added or edited producer, or any other difference, still refuses.
- **Migration kit**: `prepare_launch.py --attended-loss-review` (fresh packets only) captures a held merge item's pre-image, base and release bytes; the after-run check then lists every pre-image line the merge lost, in the working tree or HEAD, as a review row with an advisory class and its own accept line, and keeps the check failed. No class, stamp, pin or delivered version waives a row.
- **Migration kit**: a held merge item's MERGE instruction names the release's template-owned pin lines, each action version (`uses: owner/action@ref`) and runner image (`runs-on:`) the release changed against the previous release, which the merge must carry: in the release's jobs and steps the release's line replaces the member's, and a job or step the member added keeps its own pins. The same instruction names every release line the after-run adoption check requires (each line the release changed or added against the previous release), so a merge that takes in a step the release added carries all of its lines. The after-run adoption check is unchanged.

- **Migration kit**: The execution-hook refusal inherited from v3.36.0 is narrowed: an old-style, yield-only `pytest_runtest_protocol` hookwrapper whose surrounding calls match the kit's zero-argument or item-argument shape can now be proven, including this Aget's tracked-write guard. Other execution-hook implementations and new-style `wrapper=True` implementations remain refused. The helper calls are arbitrary Python; the retained witnesses do not authenticate evidence against hostile in-process code.

- **Migration kit**: `batch_authority.py`, `record_authority.py`, `result_binding.py` and `push_batch.py` record and bind standalone principal `G2.2 ACCEPT-LOSS` authority receipts (`accepted_loss_receipts.jsonl`) on attended-loss-review packets when `after_run_check.py` failed solely on bucket-D byte-line losses (`D_loss_review` / `lost_member_lines`) and every lost-line row in that bound report has a verified standalone typed `ACCEPT-LOSS` prompt; unapproved rows, any other failure or inconclusive bucket, or unbound results still refuse.

### Behaviour changes

Plain-v3.37 Agets: after the upgrade, the wind-down health report's checks_total excludes skipped checks; they are reported separately as checks_skipped (scope row A6).

### Not changed by this release

- `scripts/capture_friction.py` is not updated by v3.38; keep your copy. A fix is planned for a later release.
- Off-release `scripts/health_check.py` (`760f5f363e8e…`) and the 27 non-wind-down checks in receiver `tests/test_wave_repairs.py` are explicitly deferred to v3.39.0 under `CAP-REL-038-03`: canonical `scripts/health_check.py` does not yet emit `summary.skipped`, so `scripts/health_check.py` remains out of `scripts/migration_kit/delivered_versions.json` (`hold` — receiver copies stay untouched) while the A3 stub adaptation keeps receiver `tests/test_wave_repairs.py` green.
- Three migration-kit defects published in `handoffs/CORRECTIONS_v3.37.0.md` section 2 are not fixed in this release: row 1 (the result census refuses the release's root `conftest.py`), row 2 (the B2 rehearsal does not perform merges) and row 4 (the merge session has no permitted route to a blob id). The workarounds in that table still apply.
- Mission v2 Slice A is deferred to v3.39. The formal session vocabulary and statement layer is not in this release.

### Adoption notes

- Runtime qualification (F4): tested on Python 3.14 / pytest 9.0.2 / Pluggy 1.6.0. Python 3.12–3.13 are unverified locally; a source/code mismatch fails closed as INCONCLUSIVE. On Python 3.10–3.11 the test-body witness is unavailable and the exception is inert. Older pytest/Pluggy combinations are unqualified; the `HookImpl.wrapper` assumption can lose the named refusal reason on Pluggy <1.1, while the consumer still refuses an unfinished report.
- Known limit (O1, pre-existing at F9; plausible from source, not reproduced): the census counts an item as run from its setup event and does not require a call event after passed setup. `--setup-only`, or code that removes a failing call report, can therefore omit test bodies or failures while a run reads complete. A kit PASS alone does not establish that every setup-passed item had a call phase. This re-freeze discloses the gap and does not repair it.

- Each receiving supervisor proves the upgrade on its own copies at adoption. Producer evidence never counts as receiver acceptance.
- Proof containment (A8) assumes a cooperative receiver. Evidence forged by hostile member code is outside it and is recorded as an A8 limit; the A8 rule is environment-level, not an operating-system sandbox.
- Members whose CI workflow differs from the template's on Python 3.13 or on the `fail-fast` setting get a one-line fix through their supervisor.
- A member that sets its own wind-down timeout keeps it only if its launch sets `AGET_WIND_DOWN_HEALTH_TIMEOUT`.
- One member's version declaration needs a fix before adoption; the fix is routed through its supervisor.
- One legacy analyzer Aget is exempt from v3.38; its upgrade route is planned separately, and the adoption count excludes it.
- Issue review before the lock demoted five candidate items and added none to this release. Two kit after-run check defects remain open: a receipt heading containing "attempt", and a denied call's result written before the call, each make the check read INCONCLUSIVE. Both are in the backlog; the second is a named stop cause for the producer copy proof.

Scope-lock provenance: the release scope was locked on 2026-10-24.

## [3.37.1] - 2026-11-04

Patch on v3.37.0. Previous release: v3.37.0. Prepared files do not establish publication or receiver acceptance.

### Fixed

- **Migration kit release-age default is 0** (`scripts/migration_kit/adoption_policy.py`, `sops/SOP_fleet_migration.md`): with no adoption policy file, a supervisor was told `DO NOT ADOPT YET` for the first 7 days after a release. The ruled default is 0; the 7-day value was a proposal, never approved (disclosed in `handoffs/CORRECTIONS_v3.37.0.md`, row 2). A wait you declare in the environment or policy file still applies, as do the patch rule and the Wave-1 soak. Failing-first controls added under `tests/migration_kit/`.

## [3.37.0] - 2026-10-17

Receiver migration fixes and the runner pin, with the receiver adoption kit and template payload containment and wind-down health reporting. Previous release: v3.36.0. Prepared files do not establish publication or receiver acceptance. Publication is evidenced by the annotated tag `v3.37.0` and its GitHub Release object. Read the tag's peeled commit with `git rev-parse 'v3.37.0^{commit}'`; a file inside the tagged commit cannot name it.

### Added

- **Receiver adoption kit.** `scripts/migration_kit/adoption_policy.py`, `check_fleet_skew.py` and `halt_check.py` add receiver policy, the pre-upgrade skew check and the post-apply halt check (Part B step B7a of `sops/SOP_fleet_migration.md` v1.11.0). The halt check uses a whole-line change allowlist, ordered identity lines and a size limit, compares root CLAUDE.md mirrors and file/link transitions, and bounds regex evaluation. The supervisor's patterns in its own `.aget/adoption_policy.json` extend the defaults, which accept the templates' long canonical-specification reliance form, for every member it checks. HALT and UNAVAILABLE both stop the batch.
- **Complete template payload gate.** Template instantiation copies tracked inputs after preflight, skill deployment filters compiled caches, and migration preparation refuses affected members individually. The fleet gate reads each template's complete tree at the tag; the pre-tag gate reads the committed tree under its working directory or `--cwd`. Within those trees, both reject case-insensitive `__pycache__` components and `.pyc`/`.pyo` suffixes, including unchanged tracked caches. Standalone offline publication commands and exit codes are in `docs/RELEASE_PAYLOAD_GATE.md`.

### Fixed

- **Inherited git location.** In core and templates, `tests/conftest.py` clears inherited git repository-location variables, including `GIT_CONFIG`, before collection and stops upward repository discovery at the temporary root. Tests operating on scratch repositories no longer write through a caller's inherited git location. Template deployment item M-3.37-6 includes the isolation step and `tests/test_conftest_git_env_isolation.py`.
- **Scope and launch.** Scope-only principal approvals are refused as launch authority, whether recorded in the active ledger or preserved in the permanent, append-only `data/scope_archive.jsonl` beside the ledgers. Old-format scope records block launches until retired with `python3 scripts/migration_kit/record_authority.py --session <id> --retire-scope <aget> --principal-line "GO supervisor - the old scope override for <aget> no longer applies"`. The principal must type that whole fixed confirmation form (using the configured prefix if it differs from `GO supervisor - `); the tool archives the full entry before removing it. Retired scope quotes still cannot authorize launch. Before launches resume, run `python3 scripts/migration_kit/record_authority.py --archive-ledger data/<ledger>/records.json` once for every previous ledger in the data folder with scope history, and seed active scope history too. The gate names unseeded ledgers and refuses launches until all are seeded. Use exact-case paths on case-insensitive disks.
- **Runtime body skips.** A skip raised by the declared test body is reported as a skip. Wrapper and fixture skips do not establish body execution; the provenance check retains that distinction.
- **Protected-file staging.** `scripts/migration_kit/prepare_launch.py` checks whether git ignores new protected files and tells the receiver session to stage those it does not ignore, without editing them.
- **Runner pin and action majors.** Core CI uses `ubuntu-24.04`, checkout v7 and setup-python v7. Template delivery and hosted CI results require verification in their own repositories.
- **Wind-down health.** In core and templates, `scripts/wind_down.py` reports TIMEOUT separately from ERROR, accepts `AGET_WIND_DOWN_HEALTH_TIMEOUT` from 1 through 3600 seconds (default 120, with visible fallback for invalid values), terminates the health process group on macOS/Linux, and bounds pipe draining to five further seconds. Observation-free results report UNKNOWN with exit 0 and `clean_close` true; only health status `error` makes wind-down exit 2. JSON cannot mask a nonzero health-process exit. TIMEOUT is incomplete observation and does not by itself fail session close.
- **Historical citations.** The v3.35.0 release notes now resolve or explicitly annotate their script citations.

### Limitations

Not in this release: propagation of the repaired close-authorization guard to the templates is deferred again to the next release, owned by the framework's release manager; until a template tag carries the repair, follow the consumer action in `handoffs/CORRECTIONS_v3.35.0.md` rows 4 and 5.

- The pre-tag payload gate reads only the committed subtree under its working directory or `--cwd`; run it from the repository root or pass that root as `--cwd`. The producer payload gate has no automatic caller in the release path; run it by hand as the runbook says in `docs/RELEASE_PAYLOAD_GATE.md`. An observation-free health check exits 0 with `clean_close` true; read the Health Gate line, which reports UNKNOWN. One test checks only the screen text, without checking the exit code or `clean_close`.
- The test-body witness can report a body as complete when a skip is injected into the test body's own frame (for example by a conftest trace hook or an alarm signal), and when a decorator implemented as a plain closure converts a body failure into a skip. Conversely, skips inside `subTest` bodies are reported as not complete even though the body ran. These cases can misclassify completion; a complete result does not establish that skipped behavior passed.
- The kit changes only root `@aget-version`; `@aget-canonical-specs` stays unchanged inside the kit batch. Update the specification pin in a separate reviewed commit outside the batch and after-run window; editing it inside that window fails protected-file checks.
- The kit halt_check checks only root AGENTS.md/CLAUDE.md; a near-match-all receiver declaration can pass validation; pins are not bound to the target release. Nested instructions, local overrides and `.claude/rules` need separate review.
- Scope evidence survives retirement in the permanent, append-only `data/scope_archive.jsonl`, beside the ledgers. The gate checks every ledger in the data folder and its archive anchor (row count and rolling hash). It refuses a missing, shortened or mismatched archive, a moved anchor, and symlinked ledger or archive paths. Commit the archive and ledgers together; never delete or edit the archive.
- A scope instruction that was never recorded cannot be recognised — type launches as separate prompts. The ledgers and archive are one trust domain: consistent edits of both, or rolling back the whole data folder, can remove the evidence. The kit locates its code directory by resolving symlinks; a replaced code directory pointing at another kit's data is outside the protection. On case-insensitive disks, seed with the exact-case path.
- Template symlink containment: a tracked symlink pointing outside a template is kept. Cache filtering does not establish retained-link containment.
- Ubuntu 26.04 qualification not yet done. Hosted CI with the new action majors, public template tags, live receiver acceptance and fleet close-out are not established by this offline release-files build.
- The migration kit's test-body witness requires Python 3.12+; runs needing it on Python 3.10/3.11 remain INCONCLUSIVE. Wind-down descendants that escape the health process group may survive. Earlier kit limitations remain unless explicitly repaired here; see `release-notes/v3.36.0.md` and the v3.37.0 release notes.

## [3.36.0] - 2026-10-10 — Fleet migration kit for supervisors

The previous release is v3.35.1, published on 2026-10-04 UTC. Its decision log, grounded-term display rule, refreshed requirements, study-topic fix, CLI re-measure, referent-registry changes and manifest amendments are retained content, not additions in v3.36.0.

### Added
- **Public concept definitions and release-body discipline.** The immutable v3.35.1 baseline `fd0ea82c` to this release includes `ontology/ONTOLOGY_personal_ai_systems_v1.0.yaml` (36 published records), the new `docs/ontology-definition-guide.md`, and definition corrections distinguishing Agent, Cognitive Entity and Principal while preserving existing preferred names and URIs. Five former aliases are removed and Entity Lifecycle State is ratified as active. `specs/AGET_RELEASE_SPEC.md` and `sops/SOP_release_process.md` add the CAP-REL-006-02-10 release-body register discipline and V-CAP-REL-006-02-10 inspection before publication; missing or non-conforming inspection evidence blocks the later release gate.
- **A fleet migration kit for supervisors.** `scripts/migration_kit/` (37 files: 34 Python files, a session guide, a rules file and a requirements file) carries the tools a supervisor runs to migrate its fleet batch by batch: prepare (`prepare_batch.py`, `prepare_launch.py`, `prepare_write_list.py`, `plan_protected.py`), rehearse on copies (`rehearse_batch2.py`, `rehearse_v37.py`), apply the protected writes (`apply_protected.py`), launch receiver sessions and check each run (`launch_batch.py`, `after_run_check.py`), run the suite at the exact commit to be pushed (`suite_at_commit.py`), push (`push_batch.py`), and read the fleet's state (`fleet_ledger.py`). Its tests are at `tests/migration_kit/` (34 files, including 31 `test_*.py` files). The kit is not a template payload: a supervisor copies it from a core clone and installs its one declared dependency (`scripts/migration_kit/requirements.txt`, PyYAML).

The migration kit's test-body witness requires Python 3.12+ (`sys.monitoring`); on Python 3.10/3.11 a run needing that witness returns INCONCLUSIVE by design (weekly-train:R15).
- **The kit carries no default release.** `scripts/migration_kit/release_target.py` reads the source and target versions, the register pin, the pinned member count and the framework-clone folder from `.aget/migration_target.json`. The `AGET_MIGRATION_*` variables override the release and fleet keys; `AGET_FRAMEWORK_ROOT` overrides the folder. Nine tools (the prepare, plan, apply, packet-rehearsal, push, ledger and readiness tools) stop without a target and say how to set one; the others, among them `launch_batch.py`, `record_authority.py`, `rehearse_v37.py` and `suite_at_commit.py`, make no such check.
- **Typed-line checks on launch and push, with stated limits.** `push_batch.py --push`, and `launch_batch.py --launch` without `--copy-root`, refuse (exit 6) unless a recorded line of your principal's is found in Claude Code's session records, as a typed prompt or as a human-origin entry queued mid-turn, whose prompt source the tool does not read (the tool accepts it and reports it as typed mid-turn) (`batch_authority.py`, `check_principal_line.py`). The records searched are those of the session the authority record names, or, when it names none, every session record in the transcript folder, which by default is the one Claude Code keeps for the repository the kit sits in (`AGET_MIGRATION_PROJECTS_DIR` names another); the tools do not test that it is the open session. Where this entry says a line is "found typed", the mid-turn case is included. `launch_batch.py --launch --copy-root <dir>` makes no such check; it tests the folder instead (see Limitations). A launch line need not name the launch. A push reads only a line recorded for the push itself (`record_authority.py --act push`); the batch's launch line is never push authority. The push line must have one fixed form (the prefix, then `push the commits of batch N`, optionally more batches (`batches 10t and 10`) and ` with commit SHA` (or `commits SHA, SHA and SHA`, each 7 to 40 hexadecimal characters), and nothing else; with the default prefix, `GO supervisor - push the commits of batch 1`) and must equal the whole typed prompt it is found in (runs of whitespace collapsed; a pasted block among other words is left out of the comparison). That is a test of form, not a reading of meaning: a line worded any other way is refused, an affirmative one too. See Limitations. A line passed as the session's launch argument is not typed authority: `check_principal_line.py` exits 5 for it, the launch and push tools refuse, and your principal types the line again in the open session. A ruling that a failing suite equals its baseline must carry a line that is found typed, that has its own fixed form (the prefix, then `the failures at SHA are baseline-equal`, SHA being 7 to 40 characters the commit's id starts with), and that equals the whole typed prompt it is found in (runs of whitespace collapsed; a pasted block among other words is left out of the comparison). `record_authority.py --baseline-equal` writes the ruling file; the push tool does not check what wrote the file, so writing it only with that command is an operator rule, not enforced by the tool.
- **Permission rules for one session only.** `scripts/migration_kit/batch_rules.json` names three tools and is passed with `claude --settings`; nothing persists after the session. Each rule covers its command with any arguments. `tests/migration_kit/test_migration_kit_batch_rules.py` fails if the file names a tool whose source holds no call to the authority check; it does not test that every path through the tool makes that call, and `launch_batch.py --launch --copy-root` does not (see Limitations). See `scripts/migration_kit/BATCH_SESSION.md`.
- **A receiver watcher.** `scripts/migration_kit/watch_receiver.py` is read-only. It exits on the first of a receiver's turn end, HEAD move or move of the one remote ref it watches (`refs/heads/main` unless `--ref` names another) (exit 0), on a failed probe (exit 2, never read as no change) or at its timeout (exit 3). Each turn-end event names its session, and `--session` limits the turn-end watch to the session or sessions whose id starts with the given text; a HEAD or remote move still ends the watch, whatever caused it.
- **Kit Batch Procedure and a close-out gate in the fleet migration procedure.** `sops/SOP_fleet_migration.md` moves from 1.9.0 to 1.10.8. It adds the setup a supervisor does once per release, the per-release inputs (Part A), the fixed steps of Part B (fifteen rows, B0 to B13 with B8a), and Gate 5.5 (Release Outcome Close-Out, blocking). The procedure marks two steps as having no tool of their own yet and writes them as work done by hand: membership (B0, hand checks on the unmet rows that `fleet_ledger.py` prints) and ingest of pushed receivers into the records file (B11, additions made by hand). The batch record (B13) is the plan's batch entry, and no kit tool writes it.
- **The v3.35.0 corrections record updated.** This release appends row 5 to `handoffs/CORRECTIONS_v3.35.0.md`, recording that the template guard repair is deferred. The record itself opened with four rows in v3.35.1 (`19afebb`).

### Limitations

- **F-3 — Named limit.** Supervisor-template members have a runtime-skip limit: `test_template_size_buffer` calls `pytest.skip()` when `AGENTS.md` is at least 25,000 characters, and B2 reads that runtime skip as INCONCLUSIVE. Drop such a member from the batch and record the reason; it is not a kit migration pass.
- **F-5 — Fixed.** The default member suite command is `python3 -m pytest -q -p no:cacheprovider`, so pytest does not create `.pytest_cache/.gitignore` in a fresh checkout and the after-run ignore check does not read that cache file as a change. The baseline, step-5 prompt and rehearsals disable the cache provider; an explicit `--suite-cmd` still overrides the default. K-1 remains a named cost: templates declare no write scope, so their scope needs the principal's recorded override.
- **F-6 — Named limit.** A member session that runs a targeted test command for one file instead of the declared step-5 suite reads INCONCLUSIVE; that narrower run is not the declared suite. At B1, pass `prepare_launch.py --extra-step "AGET=For pytest, run only the declared step-5 suite command; do not run targeted test commands."` (replace `AGET` with its register name); this adds an instruction, not enforcement or a change to the other required validation commands.
- **F-8 — Named limit.** The kit updates `@aget-version` in `AGENTS.md` but leaves the `@aget-canonical-specs` reference to `.../v<from>/specs` unchanged, and no kit check reports it. After the batch, update that reference by hand to the target version in the member's own session, or record it as a stale reference in B13.
- **hooks — Hooks-path refusal.** A member whose `core.hooksPath` is `/dev/null` is refused for the session rehearsal: `/dev/null` is not a hooks folder inside the run that the kit can judge. If no hooks are wanted, run `git config --local --unset-all core.hooksPath` in the member before the batch and check its result, then confirm that `git config --get-all core.hooksPath` prints nothing and exits 1. The first command clears all local values; if the effective setting still appears, stop and record it rather than treating the workaround as complete. With no effective setting, Git uses its default hooks location, so check that no hooks are installed there.
- The kit is built, tested and rehearsed with Claude Code only. The typed-line check, the launcher and the receiver watcher read Claude Code's session records. A supervisor or receiver session run with another command-line tool is outside what this release has shown to work.
- The second outcome test exercised 3.35.1 to 3.36.0 worker migrations and returned FAIL, accepted as named limits under weekly-train:R59. Real-fleet deployment is unverified. Release-specific content remains in the kit: schema names beginning `v335_`, the default receipt filename `V335_RECEIVER_RECEIPT_`, a path list and a correction-row file list written for 3.35.0 (in `wave_readiness.py`, read by `fleet_ledger.py`, `prepare_launch.py` and `rehearse_repair.py`), and usage lines and comments that name 3.35.0 paths.
- What was shown and what was not. The same statement is in the [release notes](release-notes/v3.36.0.md).
  - Shown:
    - The second outcome test ran on 2026-10-06: a fresh template-built supervisor took two worker members from 3.35.1 to v3.36.0 through apply, launch, push to local remotes and the ledger. Its result was FAIL: P3 exceeded the principal-line count and P6 exceeded the principal-wait time. The principal accepted that FAIL as named limits under weekly-train:R59, including F-3/F-5/F-6/F-8 and the hooks refusal; F-5 was subsequently fixed by the cache-free default. Supervisor-template members stay INCONCLUSIVE. This fixture run is not evidence of real-fleet deployment or GitHub continuous integration.
    - One ordinary member migrated and pushed, by a supervisor session that was told to work from the procedure's kit section. In a throwaway copy, it took a member from the previous release to the then-current one in about 24 minutes, with four acts by the maintainer (opening the session, trusting its folder, and typing two approval lines), no recorded permission refusal, and no further command handed to the maintainer. The kit section did not suffice by itself: the session also read the kit's session guide, the plan skill with its template and specification, and the source of four kit tools.
    - The kit's author did not message that session while it migrated the first member. The author was not absent: the maintainer showed the author the run's screens as it went, and the author advised the maintainer to type the session's two lines as the session had written them. Whether that advice changed the outcome was not measured. For the harder member below, the author sent the session two messages: its brief and a time limit.
    - A harder member migrated and verified, but not pushed. A member with a non-standard write scope, an edited shipped file and a larger test suite was carried through launch with three typed lines. Its own session verified the result. The run stopped before the push (see "Not shown").
    - A supervisor built from the public template can prepare and apply a batch after ordinary setup (a fleet register, the release settings, the framework clones, the kit's one declared dependency). Shown mechanically, in a scratch folder, not by a live session.
    - Two refusals were seen in a live session. A launch line that says "no push" was refused as authority for a push, and a line passed as a session's launch argument was refused. This shows those two refusals only, on the kit as it was then. In the released kit a push reads only a push line recorded for the batch (`record_authority.py --act push`), and the batch's launch line is not read for a push, whatever it says. A push line, like a baseline-equal ruling line, is refused unless it has its one fixed form (a test of form, not a reading of meaning), and it must equal the whole typed prompt it is found in (runs of whitespace collapsed; a pasted block among other words is left out of the comparison); those tests were added after the live session and are shown by tests only. A launch with `--copy-root` checks no typed line (see "Authority checks" under Limitations below). A ruling that waives a failing suite must carry a line that is found typed and has the fixed ruling form, which names the commit; the kit's recorder writes the ruling file, and the push tool does not check what wrote it; that was added after the rehearsal and is shown by tests only; no live session has used it (see "Not shown").
    - A live run by a supervisor built fresh from the public template, with three members in one batch. On 2026-10-01 the maintainer started such a supervisor in a scratch folder with the kit at an earlier internal candidate, and the previous release's content. The released kit differs from that candidate in two ways. v3.36.0 is published as a single commit; the earlier internal candidates cited in review are not in the public history. First, text-only changes that reworded nine function descriptions in the kit's scripts, followed by corrections that changed docstrings, comments, the kit's guide and the procedure after an independent review. Second, eight behaviour fixes made after independent reviews: push authority, the isolation of every copy and clone the kit makes, the after-run confirmation run, the suite check at the commit, the ledger's workflow comparison, the session rehearsal's verdict, the protected-write classification, and the refusal to write through a symbolic link. These fixes have unit-test coverage; the later second outcome run also exercised the worker path through apply, launch, push and the ledger, with its FAIL accepted as named limits under weekly-train:R59. The run exercised none of that later text and none of the fixes. With two typed lines from the maintainer (the batch, then a separate push line) it prepared, rehearsed, applied, ran the three members' sessions, checked each member's suite at its exact commit, pushed to local remotes and ingested the receipts, in about 17 minutes, with no recorded permission refusal and no command handed to the maintainer. The supervisor's session ran in the tool's automatic permission mode and the three members' sessions in its `dontAsk` mode, so the absence of a permission denial is not shown for the kit's own session rules alone. The kit bytes were checked unchanged afterwards. Besides the procedure it read the kit's session guide, one tool's source for the rules a typed line must meet, another tool's source to read the ledger, and the tools' help. It stopped at the ledger step (see "Not shown").

    Three further fixes made after the first outcome test are covered by failing-first tests: the launcher accepts the null apply receipt that B1 writes before apply, for packet reading and baseline launches, while a migration launch still needs a receipt; parallel members can create their shared contained environment without a directory-creation collision, and links or non-directories still refuse; and default packet and confirmation folders now sit beside the batch packet, under `<packet folder>/<release>/packets/` and `<packet folder>/<release>/runs/`, with the explicit environment overrides retained. The packet folder must lie outside every git repository, every member and the framework clones.
  - Not shown:
    - A push for the harder member. The suite check before the push failed fewer tests than the member's baseline, and the kit's waiver accepts only an exactly equal set. The kit has no route from there yet. As a result the typed waiver itself has not been used in a live session.
    - The close-out gate passing. In the live run above the ledger read every member as inconclusive: the members carried the template's continuous-integration workflow and their remotes were local, so there was no run to query. Who this affects: members in separate repositories that carry a root workflow need a readable, successful GitHub continuous-integration result on their exact published commit. The rehearsal's members, with local remotes, could not supply it and stayed inconclusive. The kit has no successful route for continuous integration that is not on GitHub. A quoted exclusion by the fleet's principal can end a row as excluded; it does not verify the migration. A repository root shared by several members has a separate route, when a recorded finding establishes that its workflow does not cover the member. The ledger's exit code 0 means a ledger was produced, not that the migration is complete; read its printed states. Of the seven close-out rows, two were measured and not met (all members terminal in the ledger; no stale reference to the previous version) and five were not exercised. A fleet whose remotes are not on GitHub should expect to stop at the ledger step, as this run did, and to record the stop; this release gives it no further route.
    - The close-gate rejection check in a member's session. In the live run each member ran the handoff and classifier self-tests; for the close gate it showed only that the tool loads and prints its help, because the rejection probe was outside the commands the session was permitted. Each receipt says so.
    - Members' session notes in their migration commits. The members' own ignore rules exclude their session folder, so the notes exist locally and are not in the pushed commits.
    - A held commit, a scope override, or a receiver's own window with the watcher.
    - A remote on GitHub, or any external continuous-integration result, in a run by a template-built supervisor.
    - Any command-line tool other than Claude Code. The typed-line check, the launcher and the watcher read Claude Code's session records.
    - A real fleet deployed to v3.36.0; the second outcome run used synthetic 3.35.1 fixtures and local remotes.
- Known gaps a supervisor may meet, listed and not fixed in this release. A held file can leave a file the release marks as required unplaced while every kit check passes; read the receiver's own verdict. Replacing a held file needs the same option on two tools. The line-prefix setting exists only as an environment variable. A migrated member's instruction file may still name the old version on lines other than the version line. Seen on all three members of the live run: the specifications link kept the previous version, and no kit check reports it. The close-out step names an outcome rubric that the supervisor template does not ship; it is in the core repository. A supervisor built from the template has to read it from its clone of the core repository. A member with no workflow at its repository root reads as published with no continuous integration, whatever checks it runs elsewhere; the ledger does not examine them. Fixed in this release after review, and shown by tests only: when the ledger cannot compare a member's workflow checks with its pre-migration revision (the revision is not found, or a workflow tree cannot be read), a member with a root workflow whose row reaches that comparison reads INCONCLUSIVE with a reason saying so, unless a check-change ruling is recorded for that member; each row in the JSON carries `checks_compared`, which is true or false, or null for an excluded member, an unavailable one, or one whose published version is below the target. The ruling must be recorded under the name of the comparison it passes, `workflows-not-compared` (or `workflows-changed` for a changed workflow tree), and one under any other name passes nothing. The changed-tree check also admits a tightening review bound to that exact workflow tree with evidence. The ruling is a plain record; these classification checks do not authenticate its principal's line. A member name the register does not hold gives a Python traceback, not a message. Some tool help text and schema names still say v3.35. The session-rehearsal step chooses "the member with the most hooks" and gives no rule when no member has any. The prepare step writes one extra scope file that the procedure does not mention. The packet rehearsal's emulation of the version carriers sets `aget_version` in `.aget/version.json` to the target whatever it held. In `manifest.yaml` it changes the first `version:` value that begins with the previous release number; in a member's extra carriers it changes the first line that starts with `canonical_version:`, `aget_version:` or `version:` and whose value begins with that number. Other values are left unchanged, except that in an extra carrier it also sets the first `stamped` line to today's date. In the live run a manifest field holding a different, older value was left unchanged on the rehearsal copies while the rehearsal reported a pass; each member's own session later set it. The rehearsal does not reproduce every edit a member's session makes. The rules a typed line must meet (for a launch or push line, among them the prefix, a minimum length and the batch being named in the first batch list of the typed prompt that holds the line; only a push line must also have the one fixed push form, be recorded with `--act push` and equal the whole of the newest prompt that holds it, with runs of whitespace collapsed and a pasted block among other words left out of the comparison) are stated in a tool's documentation, not in one place in the procedure. The receiver watcher cannot wait for a turn end alone, and armed after a stop it waits for a change that has already happened. The suite check before a push accepts a baseline-equal ruling only when the failure set equals the baseline exactly, so a member that still fails, but fails fewer tests than its baseline, has no route to a push (a suite with no failures passes and needs no ruling).
- `scripts/migration_kit/wave_readiness.py` runs four instruments the release does not ship; it names them and exits before writing anything. Its privacy mode now defaults to private unless the register portfolio explicitly declares `privacy: public`. The batch procedure does not run `wave_readiness.py`'s own readiness run; other kit tools load that module for functions and constants.
- Authority checks: what the tools do and do not enforce. The full statement is in the [release notes](release-notes/v3.36.0.md) under that title. Each item is a limit of the tools; an operator rule is not enforced by the tool.
  - `launch_batch.py --launch` without `--copy-root` checks the recorded typed authority and exits 6 without it. With `--copy-root <dir>` it runs no authority check. It refuses the folder (exit 2, with the reason printed) unless five things hold: the folder is apart from the member's own folder (not the same folder, not inside it, not containing it, and not sharing its `.git` through a link); git run in it names the folder as its working tree and the folder's own `.git` as its git folder and common folder; its `.git` folder holds the marker file that `rehearse_v37.py` writes into each copy it makes, naming the digest of the packet file's bytes and the member; `git remote` prints nothing there; and its HEAD equals the packet's HEAD for that member. The git test asks git itself, with the environment the session gets: a copy whose `core.worktree` setting names the member (git commands in such a copy change the member's files), a linked worktree, a `commondir` file and a bare repository are refused, and so is an environment that holds `GIT_DIR`, `GIT_WORK_TREE`, `GIT_COMMON_DIR`, `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY`, `GIT_ALTERNATE_OBJECT_DIRECTORIES` or `GIT_NAMESPACE`; the object store's `alternates` file and hooks are not read. `rehearse_v37.py` refuses, before it removes or copies anything, a copy folder that is the member's own folder, holds it or lies inside it, and makes the same git test on the copy before it runs any other git command there, applies the list or launches. These tests do not prove the folder is a throwaway copy: the marker is a plain file, and anyone able to write it can forge it in another checkout that has no remote and is at the packet's HEAD. The session rule `Bash(python3 scripts/migration_kit/launch_batch.py:*)` covers the command with any arguments. Using `--copy-root` only for rehearsals is an operator rule, not enforced by the tool beyond its tests of the folder.
  - A launch line need not name the launch. In addition to the provenance, prefix, length and batch checks, the recorded line must not match the tool's recognized launch-exclusion pattern. Only a push must be named.
  - The launch check binds the batch's name; the push check binds the packet. When the launch tool calls the check, it passes the packet's `batch` value and nothing else of the packet, so another packet file with the same `batch` value passes the launch check on the same recorded line, whatever receivers it lists; launching with the packet that was prepared and rehearsed for that batch is an operator rule, not enforced by the tool. A push line is recorded for one packet file (`record_authority.py --act push --packet`, which refuses without `--packet` and keeps that file's digest with the line), and `push_batch.py --push` refuses a push from any other packet file, even one with the same `batch` value.
  - A push reads only a line recorded for the push itself (`record_authority.py --act push`, stored under the batch's key with `:push`); the batch's launch line is never push authority, and with no push entry `push_batch.py --push` refuses (exit 6). The push line must have one fixed form: the prefix, then `push the commits of batch N`, optionally more batches (`batches 10t and 10`) and ` with commit SHA` (or `commits SHA, SHA and SHA`, each 7 to 40 hexadecimal characters), and nothing else. With the default prefix: `GO supervisor - push the commits of batch 1`. Runs of whitespace are not compared, and after the prefix letter case is not compared either; the prefix itself keeps its letter case (`go supervisor - ...` is refused). Every other line is refused, and the reason states the form: "the push is not approved yet", "hold the push until I review", "the push remains unapproved", "the push is prohibited", "the push is held" and "push tomorrow" are refused. This is a test of form, not a reading of meaning: an affirmative line worded another way ("batch 1, push the verified commits", "no problem, push it") is refused too, and your principal types the form. A commit the line names requires a matching `--extra-commit`, the shorter id a prefix of the longer; when HEAD moved since the launch check, the extra-commit route compares HEAD with the longer id; with HEAD unchanged, a supplied extra commit does not change the checked commit the gate permits; a push whose line names a commit is refused when no `--extra-commit` is given. A baseline-equal ruling line has its own fixed form: the prefix, then `the failures at SHA are baseline-equal`, SHA being 7 to 40 characters the commit's id starts with; a ruling worded any other way is refused. The exclusion test for a launch line is unchanged: the line is refused as excluding the launch only when a recognized exclusion phrase comes shortly before the word launch, within 30 characters, in the same clause (no comma, semicolon, period or colon between).
  - The shape, exclusion and push-form tests read the line as recorded; the batch is read from the first batch list of the prompt that holds the line. For a launch the tool accepts the recorded line when it is part of what was typed, so words typed before or after it are not read by the shape and exclusion tests. For a push, and for a baseline-equal ruling, the newest prompt that holds the line must equal it once runs of whitespace are collapsed: a recorded "... push the commits of batch 1" is refused when the prompt went on "... tomorrow, not today". A pasted block among other words is left out of that comparison, so a condition that exists only inside such a paste is not seen.
  - Operator rule for a push, enforced by the tool only in part: nothing is recorded as push authority when the principal withholds or conditions the push. The tool now reads only a line recorded for the push, refuses it unless it has the fixed form, and refuses unless the newest prompt that holds the line equals it once runs of whitespace are collapsed; a pasted block among other words is left out of that comparison. It does not read a condition that exists only inside such a pasted block, and it does not read a later prompt that withdraws the push without quoting the line.
  - `prepare_write_list.py --drop` marks a member blocked in the write list only. The apply step skips a blocked member, with or without `--only`. The launcher reads the packet and never the list, so a dropped member is still launched (in a packet prepared with `--placed-by-apply`, as the procedure's B1 prepares it, a migrating member gets a baseline session and a migration session, told its files were already placed and to set the version and commit) unless the packet is rebuilt without it or the remaining members are named with `--only` at every launch. The push tool does not read the list either: it refuses a member that has no launch evidence, so a dropped member that was never launched is not pushed, and one that was launched by mistake is not held back by the drop.
  - `--extra-paths` and `--allow-dirty` on `push_batch.py` come from the command line alone; no typed line is compared. `--extra-commit` must be a commit the recorded push line names (` with commit SHA`, the shorter id a prefix of the longer). Using them only when the principal's line names them is an operator rule, not enforced by the tool.
  - Exit code 0 is not a pass. A live launch of the members' sessions (B8) exits 0 whatever its after-run checks said. `push_batch.py` prints NOT PUSHED for a receiver its gate refuses, and that refusal does not make the exit code non-zero. Read the printed verdict for each member.
- Eight behaviour fixes, made after independent reviews of the candidate. They have unit-test coverage; the second outcome run also exercised the worker path through apply, launch, push and the ledger, returning FAIL accepted as named limits under weekly-train:R59. Push authority and the `--copy-root` launch are stated under "Authority checks" above, and the ledger's workflow comparison among the known gaps above (a check-change ruling counts only in the shape `record_authority.py` writes (a named check with its change and the principal's line; a value written by hand in another shape is read as no ruling)); the others are below.
  - Every copy and clone the kit makes goes through one isolation routine (`scripts/migration_kit/copy_isolation.py`): the packet rehearsal (B2) and the repair rehearsal, the session rehearsal (B3) and the `--copy-root` launch, the suite check at the commit (B8a) and the after-run confirmation run. Before anything is removed, copied or cloned, the environment must hold no variable that tells git where a repository is (`GIT_DIR`, `GIT_INDEX_FILE` and the five others the routine names), and the folder to be filled must not be the member's own folder or a declared sibling's source folder, hold one or lie inside one; it is made inside a fresh run folder under a work root. After the copy or the clone (a clone is made with nothing checked out), and before any other git command, apply, hook or test in it, git run in the copy must name the copy as its working tree and the copy's own `.git` as its git folder and common folder: a copy that inherits a `core.worktree` setting, a `.git` file or link, or a `commondir` file is refused with nothing run in it, and so is one in whose `.git` folder an entry, such as `config`, is a symbolic link leading outside the copy. Every copy, a plain sibling folder included, is refused when any symbolic link in it, in the working tree or in `.git`, leads outside the run's folder (the copy, or the folder that holds the copy and its declared siblings); a clone, and the repair rehearsal's copy, is asked again after each checkout the kit makes in it, and the `--copy-root` launch asks again at each launch. Remotes defined by files under `.git/remotes/` or `.git/branches/` (an older form that `git remote` does not list and git still pushes to) are deleted. A copy of the member then loses its other remotes, and a clone of it gets a push URL that cannot resolve on each remote; each copied sibling folder that is a git repository keeps its remotes with such a push URL. The push URL git would use is read back after it is set, so a URL rewrite rule that redirects it is a refusal. A copy of a member that has no `.git` of its own (a member that is a folder inside a shared repository) is refused with nothing run in it: git run in it would act on the shared repository. A sibling folder with no `.git` at its top is copied as it is and only the link test is asked of it, and git run in its copy acts on whatever repository encloses the copy folder. Not closed: a repository nested deeper inside a copied sibling, a symbolic link that code running in the copy makes after the link test, a submodule, a branch whose remote is a path with no remote section, a remote added during the run, a push to an explicit URL or path, the object store's `alternates` file, hooks, and what code does after it starts. A hook that the member installed as a symbolic link into its own tree (such as `.git/hooks/pre-commit -> ../../scripts/pre-commit`) is admitted, and git runs it through the link whenever it runs the copy's hooks. A hook link leading outside the run's folder makes its copy refused like any other such link: at B2 that member reads `REFUSED` and the other members are still rehearsed. Such a member is dropped from the batch, or its hook is changed by the principal's line in that receiver's own session (procedure B2), never by the kit or the supervisor. No tool refuses an output or evidence folder (`--evidence`, `--out`, `--receipt-dir`) placed inside a member's repository or inside a repository that holds a member: keep them outside and free of links (operator rule). `--scratch` is a work root: a work root inside any git repository, or one that is, holds or lies inside a member, a declared sibling's source folder or the framework root, is refused before anything is made, and so is one for which git cannot answer whether it lies in a repository.
  - A protected file is replaced only when it is byte for byte an upstream version. `prepare_batch.py` classifies a protected payload file; `prepare_launch.py` skips protected paths and applies the same rule to an unprotected payload file. Either class is `write-upstream` (replaced) when it differs from both release tags but its bytes equal one version of that path at some tag of a local template clone or core. A file whose every line some upstream version holds, but which equals none of them (lines deleted, reordered, re-indented or repeated), is a `hold` of kind `unattributed`: the difference may still be the member's own, and its member is told to KEEP it (keep its copy, do not take the release bytes, record both digests), gets no edit permission for it, and the after-run check requires its bytes to be unchanged. The tools that place, permit, instruct and judge payload items read these meanings from one table (`scripts/migration_kit/item_meaning.py`).
  - The kit's own payload writes do not go through a symbolic link. A payload path that is a symbolic link, goes through a folder that is one, or resolves outside the member's folder is `unsafe` in both the protected-write list and the launch packet: never written; the member's session gets no command, no write permission and no merge instruction for it and is told to leave it, and the after-run check then reads INCONCLUSIVE, so the member is not pushed with that path unmigrated; `apply_protected.py` refuses the whole member for a list that names such a path as a write, at its plan and again immediately before each write; the packet and repair rehearsals refuse the same way before they write in their copies. A member's session places its release files with the packet's sealed placer (`python3 <packet root>/stage/kit/place_file.py ...`), which uses the contained writer, not with `cp -f` and `mkdir -p`. Evidence and output files the tools write into the folders you name are not written by the contained writer and can follow a link there: keep those folders outside every member and free of links (operator rule). The stated exclusive-access/check-act limit remains: a concurrent change by another process between a check and an act is not closed.
  - **The apply step (B7) is all or nothing per member.** A protected payload whose bytes match but executable bit differs is listed as a write with its release mode; the protected writer carries that mode into the receipt. A `noop` release payload with a mismatched bit refuses as `RELEASE MODE MISMATCH`, including an older list without a mode field. `apply_protected.py` plans every member before it writes anything, and refuses a member (nothing written there) whose listed files or HEAD differ from the list, whose list entry names no HEAD, or whose listed path is unsafe or not a regular file. It then writes one member at a time: its receipt is first written with that member IN-PROGRESS, the plan is made again and must agree, and every file is written or none. A failure after the first write is rolled back and read back: the member reads REFUSED only when every file reads back as before, otherwise ROLLBACK-INCOMPLETE, which names each path restored and not restored. One member's failure never stops the others. An interrupt (Ctrl-C, or a SIGTERM) stops the batch: the member in flight is rolled back as above, the members not reached read NOT-STARTED, the receipt is written and the exit is 130. A run killed outright leaves the receipt with that member IN-PROGRESS. Every list is prepared again for this release: lists now carry each member's HEAD.
  - The session rehearsal (B3) reports a verdict only from its own run: the after-run record and the launch record that an earlier rehearsal left in its evidence folder are removed before the session launch, and a session launch that does not exit 0 gives no verdict (`session launch failed`), and the rehearsal's first act, before it reads the packet or makes a folder, is to write its result file as not finished; a run that stops after that leaves no earlier PASS for the approval step (B4). If the result file itself cannot be written, the tool stops there with an error and a file from an earlier run stays as it was, so read the tool's exit before B4. The packet rehearsal (B2) and the repair rehearsal write their result files the same way.
  - The after-run confirmation run (`after_run_check.py`). Before any test runs, every remote of the confirmation clone, and of each copied sibling folder that is a git repository, is given a push URL that cannot resolve. If that cannot be done, the candidates are not re-run and stay failures. They are also not re-run when a copied sibling's `.git` is a file or a link, or when git run in the sibling's copy would act on another working tree. Not changed: a push to an explicit URL or path stays open, and the run inherits its environment as before.
  - The suite check at the commit (`suite_at_commit.py`, step B8a). Run from the command line, the tool reads the clone's HEAD and `git status --porcelain` before the suite, after it and after the pre-push hook, and with each status line the content of the paths it names (a file's bytes and permission bits, a link's target, the files under a folder git lists as one entry), and a snapshot of every file, link and folder of the working tree that git does not ignore. A moved HEAD, or outside the paths named with the new repeatable option `--allow-path` a new status line, a status line that is gone, or any other change to a file, link or folder of the working tree that git does not ignore, tracked or not (a file's bytes or permission bits, a link's target, a folder's permission bits; for example a file in a sibling folder copied inside the clone, listed before the suite and rewritten by it, or a tracked file whose read and write bits changed), reads INCONCLUSIVE (exit 3), and `push_batch.py` does not push that member. The ignore rules in `.git/info/exclude` and the value of the `core.excludesFile` setting are part of what is compared, so a suite that adds an ignore rule there, or points the setting elsewhere, and then writes files the rule hides reads INCONCLUSIVE. Git's whole ignore state is also read immediately before the suite, after it and after the hook, under the environment this check reads git under and under the one the suite runs in (`copy_isolation.ignore_state()`): every `.gitignore` in the working tree git uses, `.git/info/exclude`, the `core.excludesFile` setting with where it is set and the bytes of the file git resolves it to, or, unset, of git's default ignore file, the bytes of every configuration file git reads, and the index paths marked skip-worktree or assume-unchanged, with `.git/info/sparse-checkout`. Any difference, or any of these that cannot be read (at either reading, or at both), reads INCONCLUSIVE naming it, in the judged run and in the packet rehearsal's reference run alike. The pre-push hook run here is the file `hooks/pre-push` in the member's git common folder: a hook that a `core.hooksPath` setting names is not run at this step, and where no file is at that place the record says `hook.present: false` and PASS needs only the suite (where one is there and `core.hooksPath` names another, the file at the default place is the one run). The push at B10 is a plain `git push`, which runs the hook git finds. Each copied sibling folder that is a git repository goes through the same isolation as the clone before it is checked out, cleaned or used: git run in it must act on the copy, and each of its remotes gets a push URL that cannot resolve. For such a change the record keeps the lines read (the first 40 of each reading, with its full count) and what was allowed. Not read as a change: a file git ignores, an untracked file under a `__pycache__` or `.pytest_cache` folder, a change made and undone between two readings, an empty folder added or removed, times and owners, any other change inside a `.git` folder, a write by a process that outlives the suite or the hook outside its process group, a change inside a copied sibling beside the clone, and anything written outside the clone. A member whose suite or hook leaves any other such change in the clone reads INCONCLUSIVE until `--allow-path` names every path that the record's blocking line names (two for a rename or copy; each as the path itself, or a folder prefix ending in `/`); the option is read from the command line only, on each run. `run()` called without `allow_paths` (the packet rehearsal's reference run) judges only HEAD and the ignore state; the rehearsal keeps none of the status readings in its own output.
- Fixed 3.35.0 content that acts on a migration. `prepare_launch.py` tells each migrating and repair member to run three fixed validation commands written for the 3.35.0 features (a track-skills member is allowed them but not told to run them). Unless `--route` is passed, a fixed route text written for an earlier batch is what a migrating member is told to record in its version history and receipt, and a repair member in its receipt only (a track-skills prompt carries no route); the procedure's B1 command passes no `--route`.
- Test results on the release candidate before these release files were added (an earlier internal candidate), on Python 3.14: `python3 -m pytest -q tests/migration_kit` gave 393 passed; the full core suite gave 1471 passed, 11 skipped. The earlier unpinned report for the 'candidate with the eight behaviour fixes' on Python 3.14 (524 kit tests passed; 1602 passed, 11 skipped in the full core suite) is superseded by the 2026-10-05 re-base evidence summarized under 'Tagging route and carried test failures' in `release-notes/v3.36.0.md`: the later kit measurement names an earlier internal candidate, Python 3.14.8 and 3.12.13, and its command, while the full-core figure there is explicitly historical. These are measurements of earlier commits, not the current candidate. The tag commit: read the tag's peeled commit with `git rev-parse 'v3.36.0^{commit}'`; a file inside the tagged commit cannot name it.
- `handoffs/CORRECTIONS_v3.35.0.md` row 4 recorded the template repair of `scripts/close_authorization_guard.py` for the next release. The repair is not in this release: the 13 template tags at v3.36.0 still carry the unrepaired guard, and its propagation is deferred to the next release, owned by the framework's release manager. Row 5 of that record says so. Until a template tag carries the repair, follow the consumer action in rows 4 and 5. The kit route differs. By default the kit takes `scripts/close_authorization_guard.py` and its test file from core rather than from the template, so a member migrated with the kit is given core's repaired guard: as core's bytes when the member's copy holds no lines of its own, and as a staged file the member is told to merge with its own lines when it does. A `--resolved-file` entry for the path records the bytes that entry names as the path's source instead, and an `--exclude` entry leaves the path out of that member's packet. The templates themselves still ship the unrepaired one.
- The initial kit documentation pass added 121 function docstrings; Round 2 adds the ten further public-function docstrings in the placer and pytest census/report plugins that the review found missing. Underscore-named and nested functions are not covered by the documentation requirement, and some of them in the kit have none. Outside the kit's new files, six public module-level functions, in `scripts/study_topic.py` and `scripts/check_runtime_support_evidence.py`, remain without docstrings under a recorded exception, because published records pin those files' digests. The exception preserves those records; it does not repair the missing documentation. The conformance audit run for this release did not establish compliance with every applicable requirement. Documenting the six functions is carried to the next release, owned by the framework's release manager.
- The corrected v3.34 payload manifest, friction-capture provenance and close-project evidence references use public attribution or generic prior-project wording in core and all 13 templates. Round 2b also generalizes producing-Aget names in core's authored footers, maintained-by banner, rubric author/scorer history and authoring-evidence notes, a private analysis link in the document-processor guide, and private authoring-project labels across core, the templates and the homepage. Functional proposal-number examples, observed migration/measurement subjects and runtime routing paths are retained. Private goal and portfolio identifiers are removed from the kit. Readiness now defaults to private capture unless the register portfolio explicitly declares privacy: public. The memory-surface specification now takes its harness-memory directory from an adopter-supplied environment variable. Other disclosure classes, including functional routing references, remain subject to the standing disclosure rulings; this is not a claim that every private identifier is absent.
- v3.36.0 ships without a delta specification: none was written, and the maintainer decided to proceed without one.
- Publication and downstream adoption require separate evidence.

## [3.35.1] - 2026-10-04 — Weekly train: what landed on main since 3.35.0

The first release of the weekly weekend train: it ships what reached `main` after 3.35.0: six content pull requests (#108 to #113; the sixteen commits after the 3.35.0 tag also include the 3.35.0 release merge, #107), each with all of its checks successful at merge (8 of 8, including the seven checks `main` requires today; the required-check configuration at each merge time is not recoverable), plus this release's own files. It adds no other code.

### Added
- **A public decision log.** `governance/DECISION_LOG.md` records, in plain language, why the framework's rulings were made, so anyone can check why AGET is as it is. The deliberation itself stays private; the reasons are published (`ac0964f`, `0aa56eb`).
- **Grounded term display form (CAP-VOC-006).** `specs/AGET_VOCABULARY_SPEC.md` v1.18.0 states how a term grounded in a named register is highlighted in prose: a term-shaped code span holding the entry's preferred label, or an alias that points to exactly one entry; a term with no entry is never highlighted (paths, commands, file names and identifiers in code spans are outside the rule). Adds the verification rows V-VOCAB-011 to V-VOCAB-016, whose automated checks are still owed, and scopes the older prose rules to the spec's own register. It also corrects an identity definition: `Aget_Instance` is now a kind of `Aget_Agent` (the concrete agent created from a template), not of `Aget_AI_System`, and a checkout on a host is a working copy, not a second instance; the spec had defined it twice, inconsistently (`e366289`).
- **The 3.35.0 corrections record.** `handoffs/CORRECTIONS_v3.35.0.md` opens with four rows, including the waiver under which the 3.35.0 deployment specification records `prepared` (`19afebb`).

### Changed
- **Public requirements refreshed.** Seven files under `requirements/` were refreshed from the principal's requirements ledger, including one requirement stating the openness position: the code is Apache-licensed, deliberation is private-first, and the reasons are published in the decision log (`ac0964f`, `0aa56eb`).
- **CLI support matrix.** The Antigravity terminal agent was re-measured: levels L1 and L2 hold (`agy --print` is non-interactive); L3 is unproven. The Gemini CLI retirement is dated from the vendor notice, and `scripts/check_runtime_support_evidence.py` declares Antigravity's instruction surface (`3287dcd`).
- **Referent registry.** `docs/REFERENT_REGISTRY.yaml` now records that ontology concept links resolve only for published concepts (`partial`, with a dated measurement), defines what `partial` means, and declares the scope of its label source (`38f3f39`).
- **Templates.** All 13 templates carry the corrected `scripts/study_topic.py`.

- Round 2 and Round 2b name the two pre-publication correction passes: documentation and behaviour fixes, followed by protected-mode, after-run consumer and provenance fixes. Historical Round 2 verification: `python3 -m pytest tests/migration_kit -q -p no:cacheprovider` gave 1523 passed on Python 3.14.8 and Python 3.12.13 before the protected-mode changes. The later protected-mode and after-run consumer corrections also passed the full local kit suite on both interpreters before this text-only amendment. These are local source-test results, not GitHub CI results or a further outcome run. Re-run the kit suite on the tagged checkout and record its measured count; the prior candidate result does not establish verification of the amended commit.

### Fixed
- **`study_topic` no longer reports a suppressed result as a novel topic.** When the relevance floor hides every hit, the zero-result branch reports how many were suppressed and how to see them (`--no-floor`) instead of "novel topic" (`428ec9e`).
- **Six templates now ship the licence their README declares.** `template-analyst-aget`, `template-architect-aget`, `template-executive-aget`, `template-operator-aget`, `template-researcher-aget` and `template-reviewer-aget` gain the Apache 2.0 `LICENSE` file (CAP-LIC-005-01).
- Two handoff records carry in-record amendments for files edited after their release; the released digests are kept intact (`f0016a5`), and the corrected-manifest test accepts such an amendment while an unamended edit still fails (`f4da55a`).

### Limitations
- This is a patch release that carries one specification addition (CAP-VOC-006, a prose display rule). It adds no behaviour a receiving Aget runs.
- The migration kit is not in this release; it is planned for 3.36.0.
- The 13 templates still ship the close-authorization guard at its unrepaired 3.34.0 version (`handoffs/CORRECTIONS_v3.35.0.md`, row 4); the repair is in core only. Apply that row's workaround; propagation to the templates is not in this release.

## [3.35.0] - 2026-09-26 — Receiver correctness

### Added
- **Proposed actions say what they move.** `/aget-propose-actions` v1.9.0 tags each proposed action as moving the outcome in focus or only its measurement. An outcome step that needs an approval is surfaced as a decision, and the close report states outcome and measurement separately. Check a batch with `scripts/propose_actions_classify.py --check-outcome-gating`.
- **A deferral scan that reads what is on disk.** `scripts/propose_actions_handoff_scan.py` finds recent handoff documents by their authored date, plus any that are untracked or locally modified. It never uses file modification time. Locations are configurable through `.aget/config.json` (key `propose_actions.handoff_locations`; default `docs`, `planning`, `inbox/outbound`). The scan reports `MATCHED`, `NONE-MATCHED`, `NO-CANDIDATES` or `UNAVAILABLE`. `UNAVAILABLE` means it could not look, and it is never a pass.
- **CI host independence (advisory).** `specs/AGET_CI_SPEC.md` v1.5.0 adds CAP-CI-010. A test's outcome must not depend, undeclared, on anything outside the repository checkout. The remedy is to declare the precondition and skip, never to weaken the assertion. Hermeticity is established by running in a distinct environment, not by reading sources. Landed on the release branch 2026-09-24 (`333bf2b`, cherry-picked from `8c951f2`, authored 2026-09-22).
- `tests/test_ci_host_independence.py` partly checks CAP-CI-010-03. It verifies that the CI workflow runs the whole suite as a blocking step on a GitHub-hosted runner from a fresh checkout, and that a run inside GitHub Actions reports a GitHub-hosted runner. It does not check that a hermeticity claim waits for that run; that part is tracked.

### Fixed
- **The strict close gate runs in Agets created from templates.** The v3.34.0 template tags shipped `scripts/close_gate_check.py` without `scripts/close_gate_lifecycle.py`, the module it imports, so the gate stopped on import. All 13 templates now carry the lifecycle module and the project-plan specification it reads (`specs/AGET_PROJECT_PLAN_SPEC.md`). Their `/aget-close-project` skill now passes the `--phase` and `--disposition` arguments the gate requires. The gate now runs. It does not yet catch every unfinished-row wording (see Limitations).
- **Classifier repairs that had not shipped.** The shipped `scripts/propose_actions_classify.py` includes four earlier fixes that the framework's producer had applied only to its own copy (see the release notes).
- `tests/test_close_gate_receiver_contract.py` checks the 3.31.1 delivered-files manifest against that tag's bytes, not the working tree, and skips with a declared precondition when the tag is absent.

### Removed
- **DEP-BASENAME-VPP-001** is closed as Removed (`e3073fc`). It covered the deprecated script name `scripts/validate_project_plan.py`, deprecated in 3.32.0 with earliest removal 3.34.0. No shipped repository carried the shim. For plan conformance use `verification/validate_project_plan.py <path> --strict` from a clone of the core repository; the templates do not ship it. The execution-authorization gate (`scripts/validate_execution_authorization.py`) is producer-internal and is not shipped by the framework or any template.

### Changed
- Release hygiene, with no behaviour change. Two evidence notes in the propose-actions skill no longer carry internal session and agent references; their lesson and observation citations are kept (`659b4e5`). The project-plan specification's changelog replaces two private-tracker references with a neutral internal-tracker reference, with no normative change (`4b93592`).

### Limitations
- The close gate treats a status as unfinished only if the status word is on its list of unfinished words. An unlisted word, for example `HELD`, reads as finished. Its release-class guard runs only where an Aget carries `scripts/release_close_guard.py`, which the framework does not ship, so the gate skips that check. Both are tracked for a later release.
- The `/aget-close-project` skill copied into the templates cites four requirement IDs and two tests that the framework does not ship. These are citations only; the gate's behaviour does not depend on them. Tracked.
- CAP-CI-010 is advisory. The deployment specification at the tag records `prepared`, not `released` (see the release notes). Publication and downstream adoption require separate evidence.

## [3.34.0] - 2026-09-13 — Evidence that reaches its subject

### Added
- Receipt continuity, receiver conformance, host-layout, runtime-evidence and voice-consumer checks.
- Non-mutating value-gate forecast, frozen triage cohorts, and receipt standards bindings.
- Payload lint ratchet and semantic capability-retention checks.

### Fixed
- Canonical discovery across portfolio layouts and case-aware ontology grounding.
- Template skill descriptions, version coherence, and the worker's dangling housekeeping link.
- Health lesson-ID normalization, governance enumeration, and inert repair guidance.

### Limitations
- The original acceptance recorded four mutation classes missed by shipped tests; their disclosure remains carried pending successor class-by-class verification. The inherited lint backlog remains. See [release notes](release-notes/v3.34.0.md) for coverage and independence limits.
- Publication and downstream adoption require separate evidence.

## [3.33.1] - 2026-08-30 - "Receiver-visible integrity"

### Fixed
- Added the required `Context for External Fleets` contract to the immutable v3.33.1 receiver handoff.
- Brought the document-processor template's Skill Routing and Write Scope into governed conformance.
- Restored version-history and organization-homepage currency through the v3.33.1 forward patch.

### Release Integrity
- Preserved every v3.33.0 tag and Release object unchanged; consumers should use v3.33.1 for new upgrades.
- Packages one core correction with thirteen template version-coherence candidates and no breaking change.

## [3.33.0] - 2026-08-30 - "Make the next migration cost less"

### Added
- Repository homes for git hooks, executable patterns, and planning templates. Their absence
  meant a whole class of built control had nowhere to land and could not travel at all.
- Archetype register parity check, and a conformance self-assessment, each with its test.
- A referent registry with audience-scoped resolution.

### Changed
- Search now decomposes URLs into terms and reaches the initiatives surface, so a study on a
  link no longer reports a novel topic.
- The release handoff template no longer carries any operator's agent roster. It carries shape.

### Fixed
- The content sanitizer fails closed on its machine-readable path.
- A fleet migration contract digest was amended, preserving the tagged digest as the historical
  record so receipts issued against it remain readable.

## [3.32.0] - 2026-08-23 - "Truthful Release Evidence"

Two repairs to controls that report on releases. Both failed at their shipped public subjects in v3.31.1.

### Fixed

- **`release_cadence_gap.py` no longer answers about a subject nobody asked for.** An explicit source that
  did not resolve was silently replaced with a different one, and the tool reported success (exit 0). An
  explicit input that cannot be read is now `UNAVAILABLE` (exit 2) — never substituted, and never conflated
  with `BREACHED` (exit 1, which means the subject *was* read). Discovery applies only when no explicit
  input was given, and the winning strategy is disclosed in the output.
- **Terminal-`Z` tagger dates now parse on Python 3.10.** `datetime.fromisoformat` rejects a trailing `Z`
  and colon-less UTC offsets before 3.11; the script crashed with exit 1 and empty stdout, which callers
  could not distinguish from a legitimate `BREACHED` verdict.
- **`check_deprecation_removals.py` reports three states over a real population.** The checker takes an
  injectable subject and names it in its output.

### Added

- **`governance/DEPRECATIONS.md`** — the public deprecation registry. Before this, the default invocation
  of the deprecation checker exited 2 against a public checkout because there was nothing to read.
- **`tests/test_release_cadence_gap_source_contract.py`** — both-polarity source-resolution contract,
  including a deterministic UTC tagger-date regression, and a guard that refuses to read exit 1 as a
  verdict unless stdout carries valid JSON.

---

## [3.31.1] - 2026-08-18 - "Receiver-Safe Close Gates"

### Fixed
- Shipped the complete close-gate lifecycle implementation as a framework-owned, same-repository module.
- Made JSON and human output share one decision, including orphan and non-waivable accounting failures.
- Made closure-table mutation validate before an atomic replacement; rejected writes preserve target bytes.
- Removed the stale unconditional gate rule and surfaced independence and value warnings in human output.
- Made public CI fetch the annotated-tag denominator required by the release-cadence contract.

### Added
- Added a receiver-shaped oracle spanning channels, phases, dispositions, mutations, errors, and clean-room topology.
- Added an immutable ordered package manifest, deployment specification, public handoff, and remote migration instructions.


## [3.31.0] - 2026-08-15 - "Ship What Was Already Built"

### Added
- Five verification instruments promoted from the framework seat to canonical, each with its test:
  `check_skill_route_contract` (do routes named by skills resolve to real skills),
  `check_deprecation_removals` (actuator for overdue deprecation removals),
  `release_cadence_gap` (release-gap SLO reading),
  `validate_changelogs` (CHANGELOG presence across release repos), and
  `validate_initiative_proposal` (initiative-proposal conformance).
- Skill descriptions made routable, so every shipped skill is selectable by description.

### Fixed
- `study_topic` ontology tier never opened the vocabulary, suppressing matches (gh#2257).
- The audit-pairing gate was satisfiable by a write rather than an audit (3 defects).
- Close-gate guard widened to closure-class headings and table-row status (gh#2223).
- Actuator-census corpus predicate no longer gated on filename and extension.
- Declared verification sources made host- and topology-independent.
- Three portability defects in promoted tests that passed at the producing seat and failed at a
  consumer: a fixture directory assumed to exist, a live-registry assertion that failed on absence
  rather than skipping, and an instance-scoped regression asserting one named skill on disk.

### Changed
- Stamp-masquerade gap half closed, with the remaining half documented rather than silently carried.
- v3.30 post-release disclosure, citation, and handoff repairs.

---

## [3.30.0] - 2026-08-09 - "Portable Skills, Continuous Cadence"

### Added
- Added a bounded, digest-addressed Agent Skills package with a shipped conformance validator and documented manual cross-client use.

### Changed
- Changed Agent Skills frontmatter to the current specification shape for the packaged subset.

### Documentation
- Documented that hooks, permissions, release gates, and structural enforcement do not travel with the package.

## [3.29.0] - 2026-08-01 - "Repair release truth and reduce principal decision work"

### Added
- Added Codex-native discovery for wake-up, study-topic, and save-state with explicit recovery.
- Added exact Claude Code and Codex CLI control-conformance evidence plus a one-view release decision contract.

### Changed
- Changed study-topic ranking so purpose weighting is effective and recency, searched surfaces, and external omissions are disclosed.

### Fixed
- Fixed distribution evidence so producer, distribution point, received state, and downstream behavior remain independent predicates.

## [3.28.0] - 2026-07-26 - "Make the gates fire"

**Release class**: governance-hardening. This cycle is **inward-facing** — it adds enforcement that does
not depend on an agent choosing to run it. Consumers should expect changed *gate behaviour*, not new
user-facing features.

### Changed

- **Theme: enforcement that fires without being invoked.** Controls that existed and worked before 3.28
  ran only when an agent chose to run them. The release-gate battery now has a forced firing point at the
  irreversible act (tag / `push --tags` / `push --follow-tags`), and the Phase 7.1.5 release-quality score
  must carry a resolvable **independent** verification leg before a tag is permitted — a producer-run score
  no longer settles its own gate.
- **Triage freshness** becomes a measured SLO with a rollup that detects *rollup-without-triage*, so
  measuring the queue can no longer substitute for working it.
- **Requirements-ledger reach** is reported rather than assumed: principal rulings are counted against
  ledger entries so un-triaged governance material is visible.

### Fixed

Defects found by *executing* the gates rather than reading them — each had shipped undetected:

- **Release metadata dates were never bumped.** `version_bump.py` moved version strings but not
  `codemeta.json:dateModified` or `CITATION.cff:date-released`. **3.27.0 shipped on 2026-07-18 carrying
  dates of 2026-07-11.** A citable artifact was asserting a modification date before its own release.
- **The KB research tool advertised a surface it never searched.** `study_topic.py` listed the
  specification tier in its printed search contract while no finder populated it, so every study reported
  zero specs — *manufactured absence*, not omission. Root cause: the file-search helper raised on any path
  outside the repository, and the canonical spec tier lives one level above it.
- **Release-metric counts saturated silently.** Issue counts were taken from page-capped list calls and
  recorded `0` on API failure, so a failed count was indistinguishable from a count of zero.
- **The contract suite could not pass.** Pre-release validation runs the suite under a 60-second timeout
  against a suite that took 528s — 81% of it in three tests that re-ran the entire release battery. A
  BLOCKING check was structurally unpassable, which is how a prior release shipped with its battery, in its
  own record, "never run this cycle."

### Governance

- Test-requirement traceability: the long-standing **80%** figure is recorded in its own source as a pilot
  aspiration, was never met, and became a permanent tag-blocker the moment the suite was enforced. It is
  replaced by a **ratified floor at the measured 39%, rising +5pp per minor release** — a bar that blocks
  regression, in place of one that blocked everything.
- Release-gate scope is now explicit: **release-integrity** failures block a tag absolutely;
  **codebase-quality** debt is reported at the gate with a named owner and does not block.

## [3.27.0] - 2026-07-18 - "Finish & Verify"

### Changed
- Theme: the portfolio learns to FINISH (EC tick-state maintained signal CIS-010; CIS-008 Achieve-only re-spec; NASCENT typing backfill; L-doc ID injectivity remediation L1200-L1209 + tombstone registry) and the release learns to VERIFY what it shipped runs (migration Rung-4 behavioral verification + mandatory Behavioral Smoke; 3-axis tag-payload coherence [14 origins x tagged-tree paths x executed-surface]; single Corrections-since-tag surface; DoD ID-axis row-completeness ratchet; public-graph coherence joins computed DoD; verify-before-claim coverage matrix). Also: Transactional Execution doctrine + workspace convention in all template AGENTS.md; universal-skill conformance 14/14 (core + document-processor backfilled); single-slash permission-rule detector; dual-status mask scanner; wind-down double-fire guard; delegated-prompt date contract; Filing_Candidate L-doc marker standard.

## [3.26.0] - 2026-07-11

**Theme**: Signals & Contracts

> The release hears its consumers — a wake-up currency signal, extension hooks at the halt points downstream agents actually hit, supervisor-relay issue routing — and hardens its contracts: three-state check reporting, terminal-state vocabulary, a search contract for KB research, a verify-before-claim coverage matrix, and the first exercised deprecation under the new N-2 policy.

### Added

- **Release-currency signal in `wake_up.py`** — session start reports when the local framework version is behind the latest release (`Framework: vX local · vY latest — verify DEPLOYMENT_SPEC before upgrading`); silent when current or unknown (fail-soft, config-gated). Uses `gh api` (the `gh release view` form hangs indefinitely under non-tty subprocess — documented for adopters of the earlier reference implementation).
- **Extension hooks for `health_check.py` + `study_topic.py`** (`health_check_ext.py:post_health`, `study_topic_ext.py:post_study`) — instance customization without forking Framework_Artifacts; the fork-pressure halt observed downstream is the motivating case.
- **Three-state check contract** (`docs/CONVENTION_check_three_state_contract.md`) — every check reports PASS / FAIL / **UNREACHABLE** distinctly; a missing dependency is not a conformance failure, and "nothing found" on an unsearched surface is not a pass. Exemplar wired into `check_skill_reliance_manifest.py`.
- **Terminal-state vocabulary** (`docs/CONVENTION_terminal_state_vocabulary.md`) — IMPLEMENTED-AWAITING-DEPLOYMENT-EVIDENCE / PILOTED / STAGED as honest plan states with advancement pointers; "artifact created" no longer masquerades as "running".
- **Verify-before-claim coverage matrix** (`docs/CONVENTION_verify_before_claim_coverage_matrix.md`) — verify-before-claim as claim-channels × enforcement-gates, with placements: `/aget-file-issue` **Step 3.5** pre-filing dedup + target-existence probes; `/aget-close-project` **Step 5.5 / C-CLOSE-008** has-it-run gate (executable-mechanism deliverables need execution evidence pre-COMPLETE); conversational channel registered as AGET_SESSION_SPEC CAP-SESSION-015; lesson-propagation channel via `/aget-record-lesson` Step 4.5.
- **`/aget-close-project` C-CLOSE-007** — the closer mutates the scaffolded checklist in place; parallel prose sign-offs beside unticked scaffolds are prohibited (dual-representation defect class).
- **`/aget-file-issue` supervisor-intake routing** (Step 2.5) — managed agents default to a supervisor-relay intake artifact; supervisors and principal-supervised sessions file direct.
- **`/aget-record-lesson` Step 4.5 propagation check** — multi-seat or framework-relevant lessons route to lesson-first filing (CAP-ISSUE-011) with a cross-namespace join label, ending three-private-captures-of-one-lesson scatter.
- **Tag-payload coherence gate** (`scripts/check_tag_payload_coherence.py` + SOP Phase 3.6) — post-tag repairs can no longer leave the tag silently divergent from the shipped payload.
- **Permission-quality check** (`scripts/check_permission_quality.py`) — classifies grants BARE / UNIVERSAL / SCOPED; a write-capable unscoped grant WARNs even when the permission count is green.
- **Deprecation policy N-2 adopted** (R-DEP-020..023) with the registry's **first exercised rehearsal**: `check_pretag_inventory.sh` deprecated in favor of the `--pre-tag` successor, all five R-DEP-010 fields, runtime warning live, removal v3.28.
- **Interaction-channel pattern (first rung)** (`docs/patterns/PATTERN_interaction_channel.md`) — engine-agnostic rendered-review channel substrate; promotion is pilot-gated (non-author validation before template rollout).
- **AGET_SESSION_SPEC 1.3.0** — CAP-SESSION-015 pre-assertion gate (verify-before-claim, conversational channel); CAP-SESSION-007-08..12 study-topic search contract; CAP-SESSION-008-06 extension hook. **AGET_ISSUE_GOVERNANCE_SPEC 2.3.0** — seat-conditional routing default.
- **Fleet-migration Wave-0 entry criterion** (SOP_fleet_migration) + RELEASE_HANDOFF template **Migration Target** block — a migration dispatch names its target version explicitly or gets a discovery answer; never an inferred N-1.

### Fixed

- **`study_topic.py` search contract** (7 audited defects): surface manifest with exclusion provenance in output, keyword hygiene (stopwords no longer count as keywords), token-boundary matching, log-damped ranking with filename-match boost, relevance floor with `--no-floor` escape, contract-derived recommendation text, and `inbox/` joining the searched surfaces (14-day window).
- **v3.25-payload defects**: `wake_up.py` pending-work glob was case-sensitive (newest session notes invisible); `check_skill_reliance_manifest.py` archetype-index candidate paths never resolved on deployed agents; `close_gate_check.py` independence-WARN half restored (dropped by the prior release's sync).
- **Release-history hygiene**: v3.21 DEPLOYMENT_SPEC private-name leak scrubbed; canonical DoD row-completeness for R-REL-038.

### Changed

- `release_cycle_rollup.py` renders compound lock-states correctly (`LOCKED` rather than `?`).

## [3.25.0] - 2026-07-04

**Theme**: Grounded Entities & Trusted Releases (balanced double-bill: capability + release-integrity)

### Added
- **AGET_ENTITY_DIMENSION_SPEC v0.1.0** (canonical) — first spec normatively binding vocabulary by `aget:concept/` URI; 7 entity-characterization dimensions; + `scripts/validate_entity_dimension.py` (V-ENTDIM-001..016 conformance validator, Advisory→Strict).
- **AGET_FRICTION_SPEC v1.0.0 Active** — promoted from draft after non-author forward-validation (H-FPC-001b); capture surfaces now stamp a triage value-class (`owed` fail-safe default, CAP-FRIC-006).
- **aget-ask production v1.0.0** (SKILL-045) — entropy-reducing clarification/followup skill with altitude filter; shipped to all 13 templates.
- **Release-integrity mechanization**: computed Definition-of-Done wired into the close path (`release_close_guard.py` composes SOP-deliverable enumeration + binary DoD; close BLOCKS on RED); `close_gate_check.py` gains closure-substance detection; `health_check.py` gains reliance-manifest self-attestation (R-BND-001-03) + permission-accumulation gates; `wake_up.py` self-attests reliance conformance.

### Fixed
- `study_topic.py`: live plans no longer render `[inactive]` (case-insensitive, Plan_Status-first detection); knowledge/ + ontology/ join the search surface.
- Release SOP: migration guide + deep release notes now required in the tagged tree (reachability-at-tag), received-state V-test rule, headless enforce-on-contradiction.

### Changed
- Template conformance model: **reliance-only** — templates carry an `@aget-canonical-specs` reference line and run the version's features; no spec copies shipped.

---

## [3.24.0] - 2026-06-27

**Theme**: Reliance & Boundaries

> What can a principal *rely on* an AGET to provide at a release — and *where* do an always-on node's artifacts live? v3.24 makes both checkable. The theme is advanced, not completed: friction-handling triage is staged to a following release.

### Added

- **R-BND-001 — Boundary & Reliance Requirements** (`specs/requirements/`). A cross-boundary reliance (framework→downstream, supervisor→agent, agent→agent) SHALL be a **principal-owned, externally-verifiable requirement with a single source of truth** — version-pinned, verified *meets-declared-minimum* (not parity-to-template), with drift detectable.
- **Skill-reliance manifest framework feature.** A release-pinned `{S}` core / `{O}` optional / `{D}` domain reliance contract any AGET can declare and **self-check**: a governed manifest schema (`schemas/skill_reliance_manifest.schema.yaml`) + a generic validator (`scripts/check_skill_reliance_manifest.py`). Resolves the gap where skill tiers were unspecified and uncheckable.
- **AGET_HOST_RUNTIME_SPEC v1.0.0** (`specs/`) — host-runtime **filesystem-layout standard** for always-on nodes: lifecycle-class separation (config/data/state/cache/logs), a record/exhaust tier boundary, bounded-growth rotation, and deployed-copy decoupling. Behavioral conformance checks activate at first node deployment (honest-testability, ADR-007).

### Notes

- Theme framed honestly as **advanced, not fulfilled** — the reliance and boundary *contracts* land; friction-handling triage and host-node deployment continue in following cycles.

---

## [3.23.1] - 2026-06-20

**Theme**: Goal Tier (canonical) + Close-Authorization Guard

> The fast-follow the 3.23.0 preview promised: the Goal Tier lands in canonical, and the close-authorization guard (built but explicitly *not* shipped in 3.23.0) is now in `aget/` with template propagation.

### Added
- **Goal Tier — canonical**: `AGET_GOAL_SPEC` v0.2.0 promoted to `specs/`. Defines the Goal artifact (a durable cross-session **outcome**: North Star → Goal → Initiative → Action), KAOS goal typing (Achieve / Maintain / Soft), and the ≥1-loop requirement (a Goal owns a regulating loop, or it decays as an orphan).
- **`aget-create-goal`** + **`aget-propose-goals`**: the propose→commit verb pair, now with the spec canonical. Committed Goals are a two-tier store (committed vs aspirational).
- **`aget-close-project`** + **`close_authorization_guard.py`**: the close-time authorization guard (the 3.23.0-deferred capability), wired into close as Step 2.5 — blocks a project close that claims authorization without a linked event.

### Changed
- Version 3.23.0 → 3.23.1 across `aget/` + 13 templates; the three new skills synced to all templates dependency-aware (with their engine scripts).

### Notes
- The full Goal-Value scoring rubric is deferred to a future release; this cycle minimally grounds the value dimension.

---

## [3.23.0] - 2026-06-20

**Theme**: Goal Tier (preview)

### Added
- **Goal Tier (preview)**: `aget-create-goal` skill + `AGET_GOAL_SPEC` v0.2.0 (draft) — commit a selected candidate goal into a governed Goal artifact (North Star → Goal → Initiative). Canonical spec promotion follows in 3.23.1.
- `aget-propose-goals` skill (SKILL-055): plural candidate-goal generator scored ex-ante by `RUBRIC_goal_selection`.

### Notes
- Reduced scope (REQ-9 time-protection): the self-oversight ratchet generalization and the interaction-channel rung deferred to 3.24.
- Goal-Tier canonical promotion (ontology grounding) deferred to the 3.23.1 fast-follow.
- A close-time authorization guard was built and exercised in the framework-manager instance this cycle; it is **not** part of this public release — it lands in canonical (with a pilot) in 3.23.1. (The earlier "Integrity Hardening" theme + a guard bullet were corrected post-release: those referenced a capability not present in canonical `aget/`. The two internal release-tooling fixes (#1654/#1656) likewise live in the manager instance, not canonical, and were removed from this public entry.)

---

## [3.22.0] - 2026-06-13

**Theme**: Skill-Support Delivery + Verify-at-Point-of-Use + Hygiene

> **No breaking changes.** Minor — additive governed tooling. First deliberately-ambitious minor cycle (instrumented capacity experiment, H-AMB-322): scope locked over the conservative `RUBRIC_minor_release_scope` band by design, with per-item actuals fed back to recalibrate the rubric. Two organizing principles ship as runnable gates: **propagation SHALL carry a paired point-of-use verify** (the freshness/coherence gates *are* the verify half) and **distribute ≠ homogenize** (the deployer is per-skill surgical, not a blanket overwrite).

### Added
- **`scripts/deploy_skill.py`** — governed surgical skill deployer: per-skill filter, companion artifacts, dry-run default, audit log (`workspace/skill_deploy_audit.jsonl`), independent post-deploy verify, **push-window guard encoded in `--apply`** (refuses Mon–Fri per the public push-window discipline), and **live gap re-derivation** (computes the real skill gap rather than trusting a stale table). On its first live run it corrected a 3.4×-stale gap headline — dogfooding the verify-at-point-of-use theme.
- **`scripts/check_claim_freshness.py`** — citation/claim freshness gate: parses governed artifacts for `#NNNN STATE` issue-citations, `--online` re-derives each via `gh`, `--strict` exits 1 for CI/release-gate.
- **`scripts/check_skill_coherence.py`** — release-time skill-frontmatter↔tree coherence gate: detects declared-but-absent Governing-Spec/SOP and stale-"future" framing of shipped artifacts.
- **`scripts/validate_spec_binding.py`** (+ `scripts/ground_artifact.py` loader dependency) — ONTOLOGY-SPEC-BINDING validator-half.
- **+20 V-tests** across the new scripts (all passing in canonical).

### Changed
- **`/aget-propose-actions` → v1.8.0**: Step 3.5 Self-Critique (10-point checklist from L025 obs093–105) + REQ-PA-018/019/020 (named-person leverage and ≥1-non-artifact-action at ≥1-day budgets) + a **Type** column making action-type bias visible. Propagated to all 13 templates (v1.6.0 → v1.8.0, also clearing accumulated v1.7.x propagation lag).
- **`scripts/validate_ontology_reciprocity.py`** — scope fix: dangling→whole-vocab, cross-cluster→non-defect (excluded from TOTAL DEFECTS).

### Notes
- The 5 pre-existing test failures (contract-test reference-rate + config tier-detection + skill-count map) are carried debt, disclosed not hidden — not introduced by this release.

---

## [3.21.0] - 2026-06-06

**Theme**: Always-On Fleet Operations (governance-scoped)

> **No breaking changes.** Minor — governance scaffolding for unattended/always-on operation. This release ships the **artifacts**; the operational runtime (24×7 host, cross-machine dispatch, fleet-cohort) is deferred to v3.22. This is a net governance-inflow release landing alongside an open fleet-wide inflow-governance gap; the first concrete *outflow* primitive (MEMORY.md compaction) landed in the same cycle.

### Added
- **Unattended-autonomy specification** (`aget/specs/AGET_UNATTENDED_AUTONOMY_SPEC.md` v1.0.0): 8 EARS requirements (CAP-UNATTEND-001..008) bounding what an agent MAY do unattended (scheduled/headless/always-on) vs MUST escalate — autonomy envelope (declared in `.aget/config.json`), fail-safe escalation default, dispatch trust-channel, bounded self-modification, audit-record, advisory multi-tenant share. Composes existing cross-fleet, push-window, self-modification, and trust-channel disciplines. All behavioral V-tests runtime-pending (governs a runtime not yet built — no test-theater).
- **`check_initiatives.py`** — read-only portfolio rollup across `planning/initiatives/INIT-*.md` (inventory by status, 0-COMPLETE anomaly, past-target Loading-Dock, staleness, cohort clusters); 10 V-tests.
- **`/aget-create-initiative`** deployed to canonical core (STRICT, D71). **⚠️ Errata (2026-06-07, gh#1461):** this does **not** close the verb-pair gap as originally stated — the producer half (`/aget-propose-initiative` skill) and `SOP_initiative.md` are **not** shipped in canonical at this tag, so the STRICT route is **non-functional** (it refuses without an APPROVED `PROPOSAL_init_*.md` and `cat`s an absent SOP). The route is **gated (not enforced)** until the producer half ships. See gh#1461.

### Changed
- **IAC SOP** (`SOP_cross_aget_communication.md` — *fleet-internal, not shipped in this package*) per-pattern maturity reconciliation (P1 Relay + P1.5 Read-at-Source → Implemented; cross-machine patterns honestly Pending).
- **Release observability** (C-21-16): release-metrics ledger now live-captures real build-gate data; `deployment_monitor.py` outcome-record crash fixed (gh#1589).

---

## [3.20.3] - 2026-05-31

**Theme**: C-P3 Correctness Fix

> **No breaking changes.** Patch — corrects a verifier defect shipped in v3.20.2, before fleet rollout (fix-once-not-N).

### Fixed

- **C-P3 silent-skip → false-clean (gmelli/aget-aget#1553)** — `check_structural_skill_frontmatter` skipped any D71-STRUCTURAL skill whose `SKILL.md` was absent (`if not sk.is_file(): continue`) and then reported "clean," conflating *present-and-clean* with *absent, couldn't check*. It now emits a **warning** listing absent structural skills (`"N/4 present + clean; ABSENT: …"`) — a mandated-but-missing skill is surfaced, not hidden (an absent D71-STRUCTURAL skill is arguably the worse violation: the agent cannot model-invoke it). Propagated to all 13 templates. Surfaced during the v3.20.2 supervisor pilot; the C-P3 defect would have false-passed a run-and-check-clean rollout pilot, so it was fixed in canonical before any fleet dispatch.

---

## [3.20.2] - 2026-05-31

**Theme**: **Consumer-Surface Delivery**. v3.20.0 advertised three consumer-facing capabilities (C-F1/C-P1/C-P3) that were implemented and changelogged but **never reached the 13 template repositories consumers pull** (verified 0/13). v3.20.2 delivers them to the consumer surface — closing the author-surface/consumer-surface gap that let an advertised capability pass release green while absent from what consumers actually pull.

> **No breaking changes.** Existing instances upgrade by version-bump only.

### Added (delivered to consumer surface)

- **C-F1 / C-P1 / C-P3 now present in all 13 templates** (verified 13/13 by the consumer's own check) — previously author-surface-only:
  - **C-F1** `/aget-propose-actions` presentation (Evidence column · ▶ Recommendation · ⚠ Decisions) — synced into 12 templates; **created** in `template-document-processor-AGET` (which lacked the skill).
  - **C-P1** `close_gate_check.py` close-gate conformance guard — added to all 13.
  - **C-P3** `check_structural_skill_frontmatter` — added **additively** to each template's `health_check.py` (local checks preserved; not a wholesale replace).

### Fixed

- **Consumer-surface propagation gap (gmelli/aget-aget#1551)** — v3.20.0's "Functional Capability" theme reached the author surface but not the templates; v3.20.2 completes the delivery (0/13 → 13/13).

### Deferred (NOT shipped in v3.20.2 — tracked for fast-follow)

- **Blocking consumer-reachability release gate** (Tier 2) — the structural gate that resolves every advertised capability to the consumer surface at release time. **Priority fast-follow**; not built here (would be rushed).
- **Canonical skill source-of-truth + skill divergence gating** (Tier 3) — pending a canonical-home decision.
- **`template-document-processor-AGET` CI** — the template lacks `ci.yml` and standard v3.0 structure; adding CI would expose a pre-existing red. Structural completion deferred.

### Notes

- **v3.20.1** was tagged in canonical (tag-vs-HEAD reachability fix, gmelli/aget-aget#1549) but never released to the consumer surface; v3.20.2 is that consumer-surface completion. The 3 capabilities are verified present 13/13 by direct re-derivation, not by proxy.

---

## [3.20.0] - 2026-05-30

**Theme**: **Debt Paydown + Structural-Guard Deployment + Functional Capability**. The cycle spends an accumulated reliability dividend on three fronts: retiring carry-forward debt (the long-standing citation-resolution 404s and a spec-scoring fault), deploying structural guards that make release-and-close discipline enforced rather than advisory, and adding direct user-facing value on the highest-frequency session surface. The functional floor was raised mid-cycle so the release ships at least one high-reach capability improvement, not only internal hardening.

> **No breaking changes** in v3.20. Existing instances upgrade by version-bump only.

### Added

- **`/aget-propose-actions` presentation enhancement (C-F1)** — the fleet's highest-frequency session command now surfaces, per proposed action, an **Evidence column** (the grounding citation, previously dropped from the table), a **▶ Recommendation line** (the agent's single lead pick + why), and a **⚠ Decisions-needed callout** that lifts judgment-call items out of the autonomous rows. Principals see a recommendation, not just a menu.
- **Close-gate conformance guard (C-P1)** — a close-gate conformance check (`close_gate_check.py`) mechanically blocks marking a PROJECT_PLAN COMPLETE while V-test gates remain unchecked (replaces manual eyeballing of the prose gate). Wired into the close-project flow.
- **Structural-skill frontmatter guard (C-P3)** — `health_check.py` gains `check_structural_skill_frontmatter` (ref gmelli/aget-aget#1489): detects D71 structural skills carrying `disable-model-invocation: true` (which would leave the agent unable to model-invoke them) and flags them as errors. *(Corrected 2026-05-30: the prior entry described "health/wind-down signal-class severity," which did not match the shipped artifact — the v3.20 `health_check.py` change is the #1489 frontmatter guard, and `wind_down.py` was unchanged. Release-accuracy fix per gmelli/aget-aget#1549.)*
- **"Verify with the consumer's own check" rule (C-P4)** — codified in the release SOP: cross-repo/CI claims are verified by the consumer's actual check (e.g. the real GitHub CI run), not by a local proxy.

### Fixed

- **Duplicate `CAP-REL-035` declaration in `AGET_RELEASE_SPEC` (C-S1)** — the capability was declared twice, tripping the declaration-uniqueness gate and scoring the entire 224-requirement spec as NONE. Merged into the single mature block; spec now scores L5 (Governed).
- **Citation-resolution remediation (R-REL-044 / CAP-REL-035) (C-D2)** — resolved the unannotated citations the release citation validator flagged on published v3.18/v3.19 surfaces; cross-repo readers no longer hit unexplained 404s.
- **Citation validator `.aget/specs/` resolver** — the validator falsely 404'd correct `.aget/specs/...` citations (a leading-dot path-resolution bug); now resolves them against the canonical tree, with a regression test.
- **Framework CI capability (C-I1)** — pre-push hook hardening; corrected a `--critical` mode that would have run hardcoded tests absent from templates.

### Notes

- This release carries internal anti-confabulation and audit-after-synthesis disciplines that govern how the cycle itself was built; those are documented in the framework's internal evolution record.  [instance-only per L600]

---

## [3.19.0] - 2026-05-23

**Theme**: **Discipline + Healthy Friction Codification**. The cycle's defining contribution is the framework's anti-confabulation and authorization-shape disciplines landing as *enforced structure* rather than prose advice: the agent's NBA-fill refusal (L976/L979), audit-after-synthesis pairing (L980), and over-application scope discipline (L983) are now wired into the skills, specs, and SOPs that govern day-to-day operation. "Healthy Friction" — surfacing a decision rather than rolling past it — is treated as a first-class release quality.  [instance-only per L600]

> **No breaking changes** in v3.19. Existing instances upgrade by version-bump only.

> **Sleeping CAPs — CAP-REL-032 + CAP-REL-033** (R-REL-028/029 post-release validators): grace-extended to v3.19.0 under an R-DEP-4 structural commitment (implement OR explicitly reclassify by v3.19; *no further grace authorized*). v3.19 did **not** implement them, so per the R-DEP-4 disposition they were **formally RECLASSIFIED** (2026-05-23, principal-elected) from the "will-implement grace" track to **Spec-Landed / Implementation-Optional** (no implement-deadline; permanently non-blocking; a future cycle MAY implement as net-new work). This closes the L671 decorative-grace risk rather than extending grace a 5th cycle. No *operational* degradation and no *new* sleeping CAPs in v3.19. See `governance/POLICY_deprecation.md`.  [instance-only per L600]

> **Scope carry**: Tier 2 PCRV citation-resolution remediation (245 unannotated 404s on v3.18 surfaces) re-baselined to v3.20 as a priority carry — theme-orthogonal, and the citation validator is not yet auto-enforced in the pre-release chain (L131 transparency flag recorded).  [instance-only per L600]

### Added — Tier 1 (Implementation)

- **`/aget-propose-actions` Step 2.7 — Audit-After-Synthesis pre-check** (REQ-PA-013 + CAP-PA-013-01..04): when ≥2 proposed Next-Best-Actions write synthesis-class rows to the same governed artifact, at least one must classify as audit-class (re-derives quantities from primary sources). Reference classifier `propose_actions_classify.py`; replay suite `test_propose_actions_step_2_7.py` (7 tests). This is the **structural (Channel-5)** landing of the L980 audit-after-synthesis discipline and gh#1476 Healthy Friction codification.  [instance-only per L600]

- **`/aget-propose-actions` Step 2.8 — Aspirational-Flag Authorization-Shape pre-check** (REQ-PA-014 + REQ-PA-015): distinguishes **agent-mode** self-issued aspirational flag-forms (`--count=auto`/`--batch`/`--go` not in the skill's documented parameter set) → **REFUSE** (closes the L976/L979 NBA-fill / 24h-recurrence vector), from **principal-mode** principal-typed flag-forms → **ACCEPT without ceremony** (the F1 friction-reduction default). Budget remains a ceiling; trigger-presence is the floor.  [instance-only per L600]

- **`AGET_ISSUE_GOVERNANCE_SPEC` v2.1.0 → v2.2.0** (prior authoring project Stream 1): introduces issue `routing_mode` ∈ {`direct`, `supervisor_intake`, `supervisor_editorial`, `lesson_first`} with CAP-ISSUE-009..014 + V-ISSUE-015..020 (CAP-001..008 intact). Lesson-first filings reference a captured L-doc as substrate (L977) for L-doc↔issue traceability. Paired with **ADR-021 Amendment 1** (supervisor relay modes).  [instance-only per L600]

- **gh#1476 Healthy Friction codification — SOP point-of-use channel** (L467 Channel-2): `SOP_scope_lock_ceremony` gains a standing **§G1.AUDIT** step (generalizing the ad-hoc audit-counts pass into a reusable audit-after-synthesis gate); `SOP_release_process` gains an audit-after-synthesis note at the Version-Inventory synthesis surface. No new L-doc — L980 is the anchor (anti-banner-inflation).  [instance-only per L600]

- **L983 over-application scope discipline** (in-cycle application): the L735 public-push-window banner now carries an explicit scope qualifier (`origin = aget-framework/*` only; private `gmelli/*` repos exempt), preventing restrictive-discipline citations from being applied out of scope.  [instance-only per L600]

---

## [3.18.0] - 2026-05-16

**Theme**: **Substrate Hygiene + Memory-Layer Self-Application** (Hybrid A primary + B-tagged streams). The L908 family closed at memory layer (L960 + L963 + L964 graduated); the agent caught its own confabulation patterns in-cycle; Gate 1.5 shipped PARTIAL by honest acknowledgment of LOCK-time composition defect rather than by inventing the 18-item composition.  [instance-only per L600]

> **No breaking changes** in v3.18. Existing instances upgrade by version-bump only.

> **Spec-fault carry**: gh#1179 + gh#1180 remain OPEN per L708 annotation precedent (best-effort artifact, not blocking).  [instance-only per L600]

> **Sleeping CAPs from v3.17 — status update**: CAP-REL-032 + CAP-REL-033 GRACE-EXTENDED to v3.19.0 (second grace; R-DEP-4 explicit v3.19 IMPLEMENT commitment; T1.15 closure). R-DEP-3 RECLASSIFY (B.1): 4 wake/wind shim items moved from Active Deprecations to Active Aliases. v3.18 ships ZERO new sleeping CAPs at V-test layer.

### Added — Tier 1 (Implementation)

- **`AGET_MEMORY_SURFACE_SPEC` v0.2.0 canonical promotion** (T1.16): drafts/ → `specs/AGET_MEMORY_SURFACE_SPEC.md` at canonical path (canonical commit `596dea1`). Codifies harness-vs-KB taxonomy per L335. R-MS-001..007 + V-MS-001..008 + CAP-MS-001..003 at LANDED rigor. Keystones the L908 family memory-layer closure.  [instance-only per L600]

- **Verb Registry Currency** (T1.9 = prior authoring project, gh#1204; 8-gate sub-plan): `aget/ontology/DESIGN_DIRECTION_skill_verb_vocabulary.md` refreshed to 37 Active + 4 Reserved verbs + 11 §Hierarchy Decisions pairs (incl. `analyze ⊂ check`, `scan ⊂ study`, `update ⊂ enhance`, `verify ⊂ validate`, `research ⊂ study`). `SOP_verb_registry_maintenance.md` v1.0.0 wired into `SOP_release_process` Phase 1. `scripts/audit_verb_registry.py` drift-detector ships. Closes INIT-FRAMEWORK-COHERENCE Stream 2 verify/validate boundary at G3.1. Canonical promotion `63ef568`.  [instance-only per L600]

- **Fork C Hybrid homepage surface architecture** (T1.12, 8-gate sub-plan): Org-profile inline release entries bounded to v3.10+ (14 pre-v3.10 entries archived to `release-notes/archive/HOMEPAGE_INLINE_RELEASES_v2.10_to_v3.9.md`); `## Roadmap` section renamed to `## Release History` (L943 closure); release-narrative authorship concentrated in Releases body + CHANGELOG. Cross-repo evidence: `aget` `b35517d`/`6ae6724`/`ae7a3a5`/`95e5a2e` + `.github` `f7f8cf3`/`05d13d6`. L941-L944 anti-pattern cluster closed structurally.  [instance-only per L600]

- **`release_homepage_update.py` ADR-008 Generator** (T1.12 Gate 3 = Generator Plan G0+G1+G2 folded inline): 8-surface atomic update + `--check` mode powering the broadened V-G7.5; closes L935 V-G7.5 synecdoche + L941 6th-recurrence pattern.  [instance-only per L600]

- **REQ-HOM v1.2.0 — Fork C bounding** (T1.12 Gate 2): REQ-HOM-Q-003 scope explicitly bounded to N=2 surfaces (1 coherence pair); REQ-HOM-F-006 retired with R-DEP-010 5-field block + v3.20 grace.

- **/aget-go capture wiring** (T1.8 + T1.10, INIT-PRINCIPLED-EXECUTION Stream 1): SKILL-024 (`/aget-propose-actions`) v1.3.0 amended with REQ-PA-006a (Step 4.5 Batch GO Capture). `scripts/extract_go_records.py` + `scripts/audit_pa_006a.py` (V-PA-006a falsifier) + `scripts/wind_down_ext.py` GO-telemetry surface ship. Empirical: 31 cumulative `/aget-go` records / 58% override rate visible at session-close. Closes gh#1267.  [instance-only per L600]

- **SOP_release_process Phase 7.8 Cross-AGENT Pilot Pre-Flight Gate** (T1.7): Pilot Pair = framework-agent + supervisor-agent; failure-mode = hard-block with L178 override path. Implements L656 + L671 + L908 + L940 Mitigation 3 simultaneously. Closes gh#1281. Private working v1.47; canonical promotion deferred.  [instance-only per L600]

- **`scripts/validate_release_body_conformance.py` canonical promotion** (T1.6, gh#1308): private → canonical with L909 header sanitization (private-context refs removed; CAP-REL-006-02-NN logic preserved verbatim). Canonical `9b3fcd9` (combined T1.4 + T1.6 commit).  [instance-only per L600]

- **Canonical aget pytest collection fix** (T1.4, gh#1279): 4× `'validation'` → `'verification'` path corrections at `tests/capability_architecture/` + new `conftest.py` `collect_ignore_glob = ["templates/*"]`. `pytest --collect-only` returns 0 errors; 235 tests collected (delta +63 from prior 172). Canonical `9b3fcd9`.

- **`/aget-close-session` v1.0.0 → v1.1.0** (T1.2, gh#1300): R-CLOSE-046 conditional invocation of `record_invocation.py` + V-CLOSE-046 V-test added. WARN text when record_invocation.py absent; changelog v1.1.0 entry.

- **TEMPLATE_REPOS 3 stale pin sites canonical** (T1.1, gh#1287 CLOSED): code already at canonical `7929d4d` (2026-05-10); v3.18 administrative closure with issue close + state-verification audit (F-001 captured at V3_18_IMPROVEMENTS.md — agent caught the recency-state-verification gap during pre-build Critic).

- **R-DEP-010 disposition registry update** (T1.15): `governance/POLICY_deprecation.md` §Active Grace Extensions (CAP-REL-032/033 v3.19 + R-DEP-4 commitment) + new §Active Aliases (4 wake/wind shim RECLASSIFIED per B.1). Closes the 4th/5th grace cycle L671 decorative-classification risk.  [instance-only per L600]

### Added — Tier 2 (Specification Authoring; PARTIAL close)

- **AGET_MEMORY_SURFACE_SPEC V-tests + cross-references wiring** (T2.37, PAIRED-AFTER T1.16): `aget/specs/AGET_MEMORY_SURFACE_SPEC.md` R-MS-003 path convention prelude + R-MS-005 Spec class row split + Outbound/Inbound subsections; `aget/specs/AGET_LDOC_SPEC.md` + `aget/specs/AGET_EVOLUTION_SPEC.md` cross-refs added. Canonical `0579a3a`. L908 family memory-layer closure keystone.  [instance-only per L600]

- **prior authoring project Migration PR-Recording Column + V-test + v3.17 backfill** (T2.44, closes gh#1392): Adds `Migration PR` column to `RELEASE_HANDOFF_TEMPLATE.md` (canonical + private mirror); wires V-UPGRADE-004 in `SOP_point_upgrade.md` Phase 4; backfills v3.17.0 handoff (3 confirmed agents). Predecessor substrate to T2.42 `/aget-document-migration` (v3.19). Canonical `7c0ea21..265813f`.

- **`/aget-create-initiative` Strict skill promotion** (T2.46): D71 verb-pair gap closed. Direct authoring of `planning/initiatives/INIT-*.md` now PROHIBITED unless skill invoked. Mirrors `/aget-create-project` Strict precedent. Three Strict skills now: `/aget-create-project`, `/aget-create-initiative`, `/aget-file-issue`.

### Changed

- **`SOP_release_process.md` v1.45 → v1.49 (canonical)**: V-G7.5 broadened from single-surface badge grep to 8-surface multi-condition correctness via `release_homepage_update.py --check`; Keep-a-Changelog `[Unreleased]` adoption pattern documented (L944 closure).  [instance-only per L600]
- **`POLICY_deprecation.md`**: CAP-REL-032 + CAP-REL-033 second grace extension recorded (v3.18 → v3.19; R-DEP-011 + R-DEP-4 IMPLEMENT commitment); §Active Aliases section added (4 wake/wind shim items reclassified from Active Deprecations per R-DEP-3 B.1).

### Gate 1.5 PARTIAL Close — DEFECT-2/4 Acknowledgment

v3.18 ships with **Tier 2 LANDED-rate = 3/18 (17%; ceiling-bound)** under explicit structural defect documentation:

- **DEFECT-2**: VERSION_SCOPE Tier 2 catalog lacks per-row IN/OUT marker column.
- **DEFECT-4**: LOCK ceremony at 2026-05-16T23:18:38Z captured aggregate counts (39 IN / 131 SU) but did not persist cohort composition. Structurally incomplete L908 self-instance at LOCK boundary.  [instance-only per L600]

Agent-side path (b) enumeration produced 42 candidate items (not 18); the 24 trim decisions were not derivable from on-disk rules. Producing an 18-item list would have required inventing 24 trim decisions = direct L964 instance (*Fabricating Capture Data While Authoring Capture Discipline*). The agent **refused to confabulate** and re-routed to path (c) partial-close + structural defect documentation.  [instance-only per L600]

Four forward-routables filed to v3.19:
- F-G1.5-AUDIT-1: `AGET_PROJECT_PLAN_SPEC` amendment (per-row IN/OUT markers when aggregate-only counts claimed)
- F-G1.5-AUDIT-2: `SCOPE_LOCK_SPEC` heading-uniqueness validator
- F-G1.5-AUDIT-3: Lock-time markdown structural defect validator strengthening
- F-G1.5-AUDIT-4: `SCOPE_LOCK_SPEC` lock-event MUST capture explicit IN-set, not only aggregate counts

The honest acknowledgment is itself the deliverable.

### Memory-Layer L-doc graduations (L960–L966)  [instance-only per L600]

- **L960** Memory-Entry-as-Claim-Not-Premise — graduated 2026-05-16 per T1.11 (the L908 family memory-layer principle)  [instance-only per L600]
- **L961** HANDOFF-Deferral-Not-Invitation cross-session L908  [instance-only per L600]
- **L963** Verify-Before-Authorize Not-Only-Before-Recommend (`/aget-go` step extension of L960)  [instance-only per L600]
- **L964** Fabricating Capture Data While Authoring Capture Discipline (L908 self-instance) — the cycle's defining pattern; fired correctly at Gate 1.5 path (b)  [instance-only per L600]
- **L965** V-Test Regex Defect Cascade (macOS BSD sed vs GNU)  [instance-only per L600]
- **L966** Scaffold-Only Discipline Subordinated to Velocity Opportunity (T1.12 G6 close)  [instance-only per L600]
- **L962** L-doc candidate pending graduation — v3.19 scope  [instance-only per L600]

### Cycle Metrics

- Tier 1 LANDED-rate at Gate 1 close: **15/17 = 88%** — exceeds H-V318-RELEASE-001 target ≥11/17 (65%) by 23 percentage points.
- Tier 2 LANDED-rate at Gate 1.5 close: 3/18 = 17% (ceiling-bound per DEFECT-4).
- Gate 1 velocity: 11 LANDED / ~6 hr = ~9 SU/hr (~1.8× v3.17 baseline 5 SU/hr).
- T1.9 prior authoring project: 15 SU est / ~2 hr actual = ~7.5× planned rate (baseline-credit cascades + execute-stop-commit discipline).
- T1.12 Homepage Fork: ~10 SU est / ~75 min actual = ~8× planned rate.

---

## [3.17.0] - 2026-05-09

**Theme**: **C3 — Canonical Coherence + Structural Self-Conformance**. Framework self-conforms to its own canonical artifacts at every gate boundary. v3.16's #1 lesson hardened: V-tests must verify correctness, not presence — extended in v3.17 to a SECOND axis (scope-of-validation: V-test must cover the actual canonical-artifact universe, not the assumed universe).

> **No breaking changes** in v3.17. The framework-manager archetype field addition is additive (existing `archetype: "operator"` instances continue to function; new `archetype: "framework-manager"` is the formalization for framework-AGETs that previously had no archetype slot).

> **Spec-fault carry**: gh#1179 (R-REL-022-01 enum vs R-REL-029-05 'LOCKED' status, 3-way vocabulary collision) and gh#1180 (V-PP-007 enum vs CAP-PP-001/003-01 enum, 3-way collision) remain OPEN. Disposition: best-effort artifact + L708 annotation per v3.16 precedent. No release-blocking impact.  [instance-only per L600]

> **Sleeping CAPs from v3.16 — status update**: CAP-REL-030/031/032/033 SPEC-LANDED-IMPLEMENTATION-DEFERRED were committed for v3.17 implementation. Status: CAP-REL-030 + CAP-REL-031 IMPLEMENTED (T1.1 + T1.2 closed Gate 1); CAP-REL-032 + CAP-REL-033 grace-extended to v3.18.0 (T1.3 + T1.4 GRACE-EXTEND per Q1=B disposition; R-DEP-011 grace-period rationale recorded).

### Added — Tier 1 (Implementation)

- **CAP-REL-030 Post-Release CHANGELOG Validator** (T1.1): Implementation script + multi-site equality V-test against v3.16.0 reference (14/14 PASS). Closes the post-release CHANGELOG-quality-validation gap.

- **CAP-REL-031 Post-Release Tag Validator** (T1.2): Implementation script + 5-site PASS against v3.16.0 reference. Closes the tag-monotonicity + tag-message-presence gap.

- **`scripts/health_check.py` substance-aware evolution check** (T1.8, gh#1211): New `check_evolution_directory_substance(agent_path)` returning (file_count, byte_size, non_ldoc_count) substance metrics. Thresholds: WARN at non_ldoc_count > 2× l_doc_count; CRITICAL at non_ldoc_count > 10× l_doc_count OR byte_size > 100 MB. Closes the L656 check-by-shape vs check-by-substance gap surfaced at a fleet-upgrade readiness review (one agent had 192k *-EXT.md hoarded files invisible to L-doc-only glob).  [instance-only per L600]

- **`sops/SOP_release_process.md` v1.32 → v1.45** (T1.5 + T1.6): H-RHSC-001 G3 + G4 SOP wiring — Phase 6.3 + Phase 7 amendments invoke the self-containment validator as BLOCKING V-tests; V-G7.1..V-G7.5 broadened from presence-style to multi-condition correctness; explicit RELEASE_REPOS array (14-element including `template-document-processor-AGET` uppercase suffix that case-sensitive bash glob silently skipped). Closes Synecdoche-HIGH/MEDIUM gaps from `docs/AUDIT_validator_synecdoche_2026-05-08.md`.

- **`framework-manager` agent archetype** (T1.7, per VERSION_SCOPE Q4=A.2): Coined the new archetype for framework public-repo management; closes self-classification gap surfaced via L908 self-application audit. 6-site amendment: `.aget/identity.json` + `.aget/version.json` + `governance/CHARTER.md` + `governance/SCOPE_BOUNDARIES.md` + `AGENTS.md`/`CLAUDE.md` + ontology C610 FrameworkManagerArchetype (full SKOS structure). Multi-site equality V-T1.7-EXT (11 conditions) PASS empirically. Theoretical basis: Stewardship Theory of Management (Davis/Schoorman/Donaldson 1997).  [instance-only per L600]

### Added — Tier 2 (Specification Authoring)

- **`sops/SOP_scope_lock_ceremony.md` v1.0.0 LANDED** (T2.18): Standard operating procedure for the scope-lock ceremony — structured 4-gate ritual transitioning `VERSION_SCOPE_vX.Y.Z.md` from PLANNING to READY FOR RELEASE. Empirically grounded by v3.16 (commit `91c5871`) and v3.17 (commit `e50a182`) lock events. Theme C3 self-conformance: this SOP codifies the very ceremony executed at the v3.17 lock event.

- **`specs/AGET_SKILL_LIFECYCLE_SPEC.md` v1.0.0 LANDED** (T2.19): Codifies the AGET skill artifact model — 6 distinct artifact attributes (Skill executable / Proposal / Private SKILL.md / Private Spec / Canonical SKILL.md / Canonical Spec) + Promotion State enum (Private-Only / Yaml-Promoted / Mirrored / Drifted / ID-Conflict) + canonical-vs-private governance discipline (per L910). 7 CAPs at LANDED rigor with 14 EARS-formalized requirement IDs (2 sub-requirements per CAP) + 7 V-tests authored as multi-condition correctness checks + Conformance Matrix. Closes ADR-008 progression gap (L-doc → SOP → Spec → Skill) at the skill governance layer. NO sleeping CAPs (rejected v3.16 SPEC-LANDED-IMPL-DEFERRED precedent in favor of full V-test authoring).  [instance-only per L600]

- **`specs/drafts/AGET_FLEET_UPGRADE_SPEC_v0.1.md` v0.1.0 DRAFT** (T2.20): Codifies supervisor cross-agent modification authority + fleet upgrade modes (centralized vs distributed) + required gate ceremony for fleet-wide version bumps + L826 friction taxonomy F1-F4 defense. 4 CAPs at SKELETON rigor grounded in `scripts/fleet_upgrade.py` operational substrate (multiple historical fleet-upgrade executions). LANDED + V-test authoring + canonical promotion deferred to v3.18 P1 per L103 Premature Abstraction discipline.  [instance-only per L600]

- **`specs/drafts/AGET_TASK_ROUTING_SPEC_v0.1.md` v0.1.0 DRAFT** (T2.23): Codifies SOP-before-skill precedence rule + procedure-selection grammar (4-candidate enumeration) + D71 STRUCTURAL routing extension. 3 CAPs at SKELETON rigor + Routing Decision Matrix. LANDED + V-test authoring + canonical promotion + operational tool deferred to v3.18 P1.

### Changed

- **`AGET_RELEASE_SPEC` v1.16.1 → v1.17.0**: Pre-Release Conformance Gate (R-REL-029-05) status enum amended. Spec-fault carry per gh#1179 (3-way vocabulary collision; L708 annotation, not blocking).  [instance-only per L600]
- **`AGET_PROJECT_PLAN_SPEC` v1.2.2 → v1.2.3**: V-PP-007 enum amended. Spec-fault carry per gh#1180 (3-way collision; L708 annotation).  [instance-only per L600]
- **`POLICY_deprecation.md` Active Grace Extensions**: CAP-REL-032 + CAP-REL-033 entries added (Q1=B GRACE-EXTEND); v3.18.0 removal threshold; R-DEP-011 grace-period rationale.
- **`POLICY_deprecation.md` Active Deprecations**: 4 wake/wind shim entries (`wake_up.py`, `wind_down.py`, `wake_up_ext.py`, `wind_down_ext.py`) earliest-removal extended v3.17.0 → v3.18.0 per Q9=B grace extension.

### Inherited (from spec drop, 2026-05-03)

- **`specs/AGET_RELEASE_HANDOFF_SELF_CONTAINMENT_SPEC.md` v0.1.0** (REVIEWED): Defines self-containment as a testable property of `RELEASE_HANDOFF_v{X.Y.Z}.md` via 8 CAPs (CAP-RHSC-001..008) and 11 sub-requirements. Extends `AGET_RELEASE_SPEC v1.17.0` CAP-REL-020. Theoretical basis: Extended Mind (Clark/Chalmers), Stigmergy (Grassé), Cybernetics — Requisite Variety (Ashby).
- **`verification/validate_handoff_self_containment.py` v0.1.0**: Implements 11 V-RHSC tests against any RELEASE_HANDOFF artifact. v3.17 G3+G4 wiring: Phase 6.3 BLOCKING invocation; v3.10–v3.16 backfill audit deferred to G5 L901 re-grading.  [instance-only per L600]
- **`handoffs/SPEC_DROP_HANDOFF_self_containment_v0.1.md`**: Forwardable briefing for remote fleet supervisors.

### Theme C3 Lesson — V-test Scope-of-Validation as Second Axis of Correctness

v3.17's empirical learning, ratified at multiple gate boundaries: V-test correctness has TWO axes —
1. **Assertion correctness** (defended by multi-condition equality / set-membership / cross-site equality) — v3.16's #1 lesson
2. **Scope correctness** (defended by Critic review of declared scope vs canonical-artifact universe) — v3.17 ratification

Multiple recurrence instances:
- T1.7 framework-manager archetype: V-T1.7 v0 (4-site declared scope) PASSED but Critic-at-exit caught L908 self-application gaps requiring scope extension to V-T1.7-EXT (6 sites). Pattern: declared scope ≠ canonical artifact universe.  [instance-only per L600]
- Gate 2 CITATION.cff: V-2.1 declared 5 sites including AGENTS.md; aget/ canonical does not have AGENTS.md (script artifact_types listing showed only 3 sites for aget/); V-test corrected at execution.
- Gate 2 CITATION.cff drift: V-2.1 + V-2.6 multi-site equality CAUGHT 3-cycle drift (v3.14.1 stale through v3.15+v3.16) that script's `[OK]` output had masked. Presence-only check would have missed it.

Candidate v3.18 L-doc: "V-test scope-of-validation as second axis of correctness."

### Acknowledgments

v3.17 closes substantial framework-discipline scope (Tier 1 9/9 + Tier 2 4/4) within the Saturday push window per L735. Theme C3 self-demonstrated multiple times — at lock event (post-lock closure remediation per H-V317-LOCK-001 falsification clauses), at T1.7 build (V-T1.7 → V-T1.7-EXT), at T2.18 LANDED (SOP codifies its own ceremony), at Gate 2 CITATION.cff (script spec at fault for own behavior).  [instance-only per L600]

### Deployment-Spec-Optional Disclosure (post-publication; per gh#1274 supervisor-side audit)

v3.17.0 ships **deployment-spec-optional** by explicit policy. Unlike prior releases (v3.6.0, v3.7.0, v3.8.0, v3.9.0, v3.12.0, v3.15.0, v3.16.0 each shipped with a per-release `DEPLOYMENT_SPEC_v{X.Y.Z}.yaml`), v3.17.0 does not ship with `DEPLOYMENT_SPEC_v3.17.0.yaml`. Rationale: the DEPLOYMENT_SPEC convention has been inconsistently applied across releases (5 of ~17 cycles missing per `RELEASE_SURFACES_AUDIT_v3.17.md`); v3.17 makes the inconsistency explicit policy and routes formal `aget/specs/AGET_DEPLOYMENT_SPEC_FORMAT.md` standardization to v3.18. Fleet-upgrade tooling SHALL use the latest available `DEPLOYMENT_SPEC_v{X.Y.Z}.yaml` (currently `v3.16.0`) as the contractual artifact set; v3.17.0 inherits v3.16.0's DEPLOYMENT_SPEC contract semantically (no breaking changes).  [instance-only per L600]

### Tag-vs-HEAD Policy (post-publication; per gh#1274 supervisor-side audit)

v3.17.0 release tag `bb2f688` is **frozen at release-publication moment**; subsequent commits (`a09c66c` AGET_DELTA_v3.17.md + `cdde067` spec-debt closure CAP-REL-006-02-NN + V-tests + SOP wiring + `330cd05` precedent-grounded spec v2 + `42b8a41` title-format spec v3) are **post-tag spec polish**, not v3.17.0 deliverables. Fleet-upgrade tooling MAY pin to either:
- **`v3.17.0` tag** (canonical-frozen): instances upgrade from a stable, immutable reference matching the publication moment
- **`main` HEAD** (best-known-good): instances upgrade from current state with all post-tag spec polish applied

**Recommendation**: pin to `v3.17.0` tag for production fleet-upgrade unless post-tag spec amendments are operationally required. If pinning HEAD, document the specific commit SHA in the upgrade record. v3.18 SOP_release_process amendment (already landed Phase 6.5 BLOCKING V-test gate) ensures future releases retire the tag-vs-HEAD ambiguity by closing all release-day spec-debt before tag cut.

---

## [3.16.0] - 2026-05-02

**Theme**: Framework-Discipline Closure + Wave-1A Spec Contracts + /aget-go Production + Knowledge-Tier Isolation Skeleton

> **Sleeping-CAPs Disclosure (NEW)**: This release ships 4 spec contracts (CAP-REL-030/031/032/033) at `SPEC-LANDED; IMPLEMENTATION DEFERRED v3.17` status. Requirements are defined; enforcement scripts (`scripts/post_release_*_validator.py`) do NOT exist at v3.16.0. R-DEP-010 grace period: 2 minor versions (v3.18 removal if implementation does not land by v3.17). This is honest spec-truthfulness, surfaced by post-Gate-1 distributed defects audit (2026-05-02). Consumers SHALL NOT treat these CAPs as runtime-binding until implementation lands.

> **No breaking changes** in v3.16. The `**Status**:` → `**Plan_Status**:` template field rename is documentation-vocabulary; `wind_down.py` extended to recognize both old and new prefixes (backward-compatible).

### Added

- **`sops/SOP_fleet_migration.md` v1.5.0 → v1.6.0**: New `Wave Sequencing` section. Wave 0 (supervisor self-upgrade) → Wave 1 (pilot agents) → Wave 2 (full fleet); wave-to-phase mapping; wave-boundary V-tests; wave-skip prohibition without principal approval; wave-boundary rollback procedure.
- **`specs/AGET_LDOC_SPEC.md` v2.2.0 → v2.3.0**: Qualified L-doc IDs `{agent_short_name}-L{NNN}` for cross-fleet citation disambiguation. New `CAP-LDOC-010` (conditional EARS: cross-agent citation SHALL qualify). Backward-compat: unqualified IDs valid within agent scope. Cross-Agent Discovery example regex updated to match both forms (`r'^([a-z][a-z0-9-]*-)?L\d+$'`). Closes the L801/L807 cross-fleet collision class.  [instance-only per L600]
- **`specs/AGET_RELEASE_SPEC.md` v1.16.1 → v1.17.0**: 4 NEW Wave-1A spec contracts (sleeping; see disclosure above):
  - **CAP-REL-030 (R-REL-026)**: Post-Release CHANGELOG Validator — verifies entry presence + sanitization, BC-NNN coverage. Roots: #1149, #1151.
  - **CAP-REL-031 (R-REL-027)**: Post-Release Tag Validator — `git show vX.Y.Z:handoffs/RELEASE_HANDOFF_vX.Y.Z.md` MUST resolve. Spec-layer pair to SOP_release_process v1.30 Phase 6.4.5 fix. Root: #1154.
  - **CAP-REL-032 (R-REL-028)**: Post-Release Badge/Parity Validator — org homepage + per-repo version coherence. Definition of Done "Discoverable" enforcement.
  - **CAP-REL-033 (R-REL-029)**: Post-Release Contract-Test Validator — tests run against released tag; BC-NNN coverage matrix. Root: #1148.
- **`specs/AGET_PROJECT_PLAN_SPEC.md` v1.2.2 → v1.2.3**: New `CAP-PP-019-04` wires `/aget-go` (SKILL-048) as the canonical authorization mechanism for Gate Decision_Point (CAP-PP-019-02). Backward compat: free-text "go" remains valid for low-risk gates.
- **`specs/AGET_SECURITY_SPEC.md` v1.0.1 → v1.1.0**: New `CAP-SEC-007` (Knowledge-Tier Isolation, L805 / #874). 4 SHALL requirements covering trust-tier model (T0..T3), `.agetignore` contract, MAC-style input classification, future hook enforcement. Theoretical basis: Least Privilege (Saltzer 1975), Bell-LaPadula (1973), MAC, Defense in Depth.  [instance-only per L600]
- **`.agetignore` (NEW canonical file at aget/ root)**: Skeleton v0.1 for knowledge-tier isolation. Per-tier sections `[T0]..[T3]` (custom INI-style format; future hook will do custom parsing — gitignore parsers do NOT recognize section markers). Patterns within each section are gitignore-syntax-compatible. Hook enforcement deferred (CAP-SEC-007-04).
- **`sops/SOP_release_process.md` v1.29 → v1.30**: New `Phase 6.4.5: Tag & Release (Authoritative Position for v3.16+)` after Phase 6.4. Tag-cut moves to AFTER handoff artifacts exist in working tree (#1154 Option A). Phase 3 reduced to historical pointer for v3.15-and-earlier audits. New BLOCKING post-tag V-test: `git show vX.Y.Z:handoffs/RELEASE_HANDOFF_vX.Y.Z.md` MUST resolve.
- **SKILL-048 `/aget-go` v0.1.0 (proposed) → v1.0.0 (production)**: Records principal authorization with Healthy Friction enforcement of the principle-triad (spec+verify-first, coherence-next, evidence-driven). Composition discipline: authorizes only; does NOT execute the authorized work. 10 capabilities (CAP-GO-001..010), 10 V-tests, 6 constraints, espanso migration table (POL-DEP-001 grace `;;g*pr*` → `;;ago*`).
- **Universal-skills migration**: 10 archetype templates (advisor through spec-engineer) brought to universal-skill conformance via validator-driven batch deployment from `template-worker-aget` baseline. 150 skill directories deployed.

### Changed

- **`specs/AGET_TEMPLATE_SPEC.md` CAP-TPL-016-04**: Universal-skill mandate **32 → 29**. Release-triad skills (`aget-release-build`, `aget-release-audit-specs`, `aget-release-critique`) moved from universal baseline to release-execution archetype catalog per new `CAP-TPL-016-07`. Worker + supervisor templates retain release-triad (release-execution archetype); 10 other archetype templates do NOT (advisor/analyst/architect/consultant/developer/executive/operator/researcher/reviewer/spec-engineer). Closes the "presence-not-fit" misfit surfaced by Gate 1 defects audit (L582 instance).  [instance-only per L600]
- **`verification/validate_archetype_skills.py`**: SPEC_MANDATE 32 → 29; new `RELEASE_EXECUTION_EXTRAS` list extends worker + supervisor `ARCHETYPE_EXTRAS` to include the moved release-triad. Validator now reports 12/14 templates conformant (was 12/14 under old mandate; alignment preserved at the new boundary).
- **`templates/PROJECT_PLAN_TEMPLATE.md`**: `**Status**:` → `**Plan_Status**:` (plan-level header) and `**Status:** Pending` → `**Gate_Status:** Pending` (per-gate). Closes D4 root (plan state declared by text editing, not verifiable assertions). Backward compat preserved: `wind_down.py` extended to recognize both old (`**status**:`) and new (`**plan_status**:`) prefixes.
- **`scripts/wind_down.py`**: Extended pending-plan detection prefix list to recognize `plan_status:` / `**plan_status**:` / `**plan_status:` (in addition to legacy `status:` variants).

### Sleeping Requirements (NEW disclosure mechanism)

Per R-DEP-010 (sleeping-requirement annotation): 4 of 5 Wave-1A CAPs ship requirements without implementation at v3.16.0:

| CAP | Status | Implementation Target |
|-----|--------|----------------------|
| CAP-REL-029 (R-REL-025) Release Readiness Gate | LANDED + IMPLEMENTED 2026-04-25 | (already shipped at v3.15.0) |
| CAP-REL-030 (R-REL-026) Post-Release CHANGELOG Validator | SPEC-LANDED 2026-05-02 | v3.17 |
| CAP-REL-031 (R-REL-027) Post-Release Tag Validator | SPEC-LANDED 2026-05-02 | v3.17 (procedural V-test in SOP v1.30 Phase 6.4.5 enforces invariant inline meanwhile) |
| CAP-REL-032 (R-REL-028) Post-Release Badge/Parity Validator | SPEC-LANDED 2026-05-02 | v3.17 |
| CAP-REL-033 (R-REL-029) Post-Release Contract-Test Validator | SPEC-LANDED 2026-05-02 | v3.17 |

Removal threshold per R-DEP-011: 2 minor versions (v3.18) if implementations do not land by v3.17.

### Discipline / Process Changes (post-Gate-1-defects-audit)

- **L916 (NEW L-doc) Spec-Claimed-Delegate-Without-Implementation**: Anti-pattern documented. A spec asserts a *specific* delegate/consumer relationship that the named target does not implement. Stronger than L671 because the metadata actively misleads (vs. inert decorative metadata). Fixed instance in this release: SKILL-048 spec line 30 previously claimed `delegates: SKILL-015 aget-close-session (reads authorization records for retrospective)` — close-session does NOT read records. Removed false delegate claim; replaced with honest `consumers: TBD v3.17` stub.  [instance-only per L600]
- **Distributed gating-Triad mechanism**: Post-Gate-1-close defects audit ran an independent Agent-tool subagent Auditor that confirmed 5/8 Builder-self-audit defects, refuted 1/8 (Builder over-correction), partially-confirmed 2/8, surfaced 2 NEW under-corrections, caught 1 Builder fabrication. Pattern: gating-Triad with full prior-gate-closure context catches what Builder rationalizes past. v3.17 will formalize this as CAP-PP-019 amendment.

### Continuing Deprecations (from v3.14 / v3.15; no removal in v3.16)

- `scripts/wake_up.py` → `scripts/aget_open_session.py` (POL-DEP-001; **removal target v3.17 OR v3.18** per R-DEP-011 grace; revisit at v3.17 grooming)  [instance-only per L600]
- `scripts/wind_down.py` → `scripts/aget_close_session.py` (POL-DEP-001; same grace)  [instance-only per L600]

### Migration Guide

- **No breaking changes**: existing instances upgrade by version-bump only.
- **Optional adoption**: agents that author PROJECT_PLAN files SHOULD migrate to `**Plan_Status**:` / `**Gate_Status:**` schema in new plans. Existing plans continue to work unchanged.
- **Optional adoption**: agents that produce cross-fleet citations SHOULD use qualified L-doc IDs `{agent_short_name}-L{NNN}` (CAP-LDOC-010). Local-scope citations remain valid in unqualified form.
- **`/aget-go` adoption**: optional v3.16; recommended for any gate involving spec amendment, fleet-wide change, or >1 SU work. Free-text "go" remains valid for low-risk gates.

---

## [3.15.0] - 2026-04-25

**Theme**: Two-Level Model Coherence + Security Hardening + Weekly Release Cadence Formalization

> **⚠️ Breaking Release**: v3.15 contains two breaking changes (BC-001, BC-002). See `docs/BREAKING_CHANGES_v3.15.md` and the Migration Guide below.

### Added

- `requirements/REQUIREMENTS_FORMAT.md` v1.0 → **v1.1**: Optional `constraints:` per-REQ field for ADRs, governance docs, and SOPs that bound a requirement without implementing it. Clarified acceptable `specifications:` types (CAP-*, R-*, SKILL-*, RUBRIC_*). Added Field Selection Decision Tree.
- `requirements/REQ-CORE_critical_foundations.md` — **published** (10 REQs)
- `requirements/REQ-GOV_agent_governance.md` — **published** (6 REQs)
- `specs/AGET_SESSION_SPEC.md` — **CAP-SESSION-013** (Close-Session Protocol, 10 sub-requirements). Orchestrates wind-down as a delegate phase; non-breaking composition pattern.
- `specs/AGET_SESSION_SPEC.md` — **CAP-SESSION-014** (Health Remediation Protocol, 10 sub-requirements). Tier A/B/C routing; governance boundary (SHALL NOT modify public framework files).
- **`/aget-enhance-health` skill (SKILL-049 v1.0.0)**: Remediates drift detected by `/aget-check-health` through 7 phases. Generator layer per ADR-008; fourth member of the `enhance-*` skill family (enhance-spec SKILL-041, enhance-config, enhance-coherence). Deploys to all 13 template agents.
- **`specs/AGET_BUDGET_GRAMMAR_SPEC.md` v0.2**: Four CAP-BGG-001..004 contracts at full EARS rigor. Formalizes the budget grammar used across skills and session protocols. Shipping in `drafts/` per D-BGG-CANONICAL deferral.
- **`specs/AGET_SECURITY_SPEC.md` v0.2**: Eight CAP-SEC-001..008 contracts — four outside-threat (boundary enforcement, input validation, information disclosure, dependency integrity) and four within-threat (authority overstep, scope creep, output contamination, autonomous action bounds). First dedicated security spec in the framework. Shipping in `drafts/` per D-SEC-CANONICAL deferral.
- **`verification/validate_archetype_skills.py`**: Promoted to canonical `aget/verification/` (from development location). Validates template conformance against AGET_TEMPLATE_SPEC universal-skill mandate. Closes L671 decorative-classification gap: AGET_TEMPLATE_SPEC CAP-TPL-016-04 mandate now mechanically enforced.  [instance-only per L600]
- **CAP-REL-029 (Release Readiness Gate)**: First Wave-1A spec contract — formalizes the pre-release gate checklist as a testable EARS requirement.
- **`governance/POLICY_release_cadence.md` (POL-REL-001)**: Formalizes the weekly Saturday release policy from empirical practice (6 consecutive Saturdays v3.10–v3.14). First release explicitly governed by this policy.
- **ADR-022 (Breaking-Change Policy)**: Ratified 2026-04-25 — codifies Q3=(b) interpretation (honor stated deprecation timelines; BC-001 and BC-002 are the only accelerations).
- **PIR scoring infrastructure**: `sops/SOP_release_process.md` v1.39 Phase 7.1.5 — Post-Implementation Review as a BLOCKING gate in the release process. First dogfood application: this release.

### Changed

- **`/aget-check-health` (SKILL-003) v1.0.0 → v1.1.0**: Declares detect-only scope. SC-007 (`--fix` flag) removed per DEP-FIX-FLAG-001 (documented but never implemented). Replacement: `/aget-enhance-health`.
- All 4 published REQ-* documents (CORE, GOV, HOM, REL) — Path A retrofit per REQUIREMENTS_FORMAT v1.1: off-type citations routed to `evidence:` or `constraints:`, 35 displaced citations corrected.
- `requirements/REQ-HOM_homepage_quality.md` v1.0.0 → **v1.1.0**: Refactored to YAML+Markdown REQ blocks; mechanically scorable.

### Breaking Changes

> See `docs/BREAKING_CHANGES_v3.15.md` for full migration guide.

- **BC-001 — `version.json` old field names removed**: 19 fields renamed in v3.14 (e.g., `agent_name` → `aget_agent_name`, `domain` → `aget_domain`). Dual-read backward-compat shim removed in v3.15. Any script or skill reading old names breaks. Run migration grep: `grep -rE '"(agent_name|domain|portfolio|...)"' .aget/ scripts/ .claude/`
- **BC-002 — `--fix` flag surfaces removed**: Flag documented across 13+ SKILL.md surfaces since 2026-02-10 but never implemented (L671 decorative classification). Removed in this release; `--fix` invocations will error. Replacement: `/aget-enhance-health` (SKILL-049). Note: R-DEP-011 grace-period exemption applies (no functional consumers); classified BC-002 because the documented surface creates adopter expectation.  [instance-only per L600]

### Deprecated (continuing from v3.14)

- `scripts/wake_up.py` → `scripts/aget_open_session.py` (removal v3.16 per POL-DEP-001)  [instance-only per L600]
- `scripts/wind_down.py` → `scripts/aget_close_session.py` (removal v3.16 per POL-DEP-001)  [instance-only per L600]

Grace period honored per ADR-022 interpretation (b) — both shims remain active through v3.15.

### Deprecated (new in v3.15)

- **`/aget-check-health --fix` flag** (DEP-FIX-FLAG-001): Removed same release per R-DEP-011 grace-period exemption (decorative artifact, no consumers). Registered in `governance/POLICY_deprecation.md`.

### Surfaced (v3.16 candidates)

- 12 missing CAP-* / R-* / RUBRIC_* contracts referenced by REQ-* but not yet authored. Now visible as L2 (Defined) regressions in mechanical rubric scoring. Wave-1B authoring is a v3.16 candidate.
- `REQ-OPS-F-001` (agent maintains operational health) — missing REQ-layer artifact for the health domain. Candidate for v3.16 authoring.

### Notes

- First breaking release in the 3.x minor cycle (ADR-022). Migration cost estimate: 30–60 min per agent (vs 15–20 min for prior non-breaking releases).
- REQUIREMENTS_FORMAT v1.1 `constraints:` field is additive (no removed fields). The breaking changes are in version.json field names (BC-001) and --fix flag removal (BC-002) — not in requirement format changes.
- First release explicitly governed by POL-REL-001 (Weekly Saturday Release Policy). The empirical Saturday cadence has been formalized as a durable policy artifact.

---

## [3.14.1] - 2026-04-18

**Theme**: #979 Installer Partial-Propagation Hotfix

### Fixed

- `installer/install.py` in `template-advisor-aget`, `template-developer-aget`, and `template-spec-engineer-aget` now references `scripts/health_check.py` (was `scripts/housekeeping_protocol.py` — stale reference from partial #979 propagation in v3.11.1). Restores CI green on the 3 affected templates; `test_enhanced_installer.py::test_standard_install` and `test_advanced_install` assertions satisfied.  [instance-only per L600]

### Scope

- 4 repos bumped to v3.14.1: aget/ core (coordination) + 3 fixed templates. Other 10 templates unchanged and remain at v3.14.0. Surgical scope matches the asymmetric fix footprint.
- No breaking changes. No new deprecations.

### Notes

Hotfix driven by supervisor's pre-upgrade CI gate. Framework shipped v3.14.0 onto CI-red in these 3 templates because `validate_release_gate.py` does not query downstream fleet CI (see v3.15 candidate enhancement for pre-release fleet-readiness gate). v3.14.1 restores fleet deployability.

---
## [3.14.0] - 2026-04-18

**Theme**: v3.13 Loop Closure + Scope-Lock Discipline

### Added

- **CAP-REL-028 Upstream Deployment Feedback spec** (REQ-REL-F-009): Formalizes the feedback channel from fleet agents back to the framework owner when deployment reveals gaps (L827 runtime dependency). Closes the deployment→framework feedback loop.  [instance-only per L600]
- **DEPLOYMENT_SPEC_v3.13.0.yaml**: Template baseline + reconciliation steps for fleet upgrade. Pairs with SOP Phase 2.5 deployment artifact sync.
- **`log_skill_invocation.py`**: Skill telemetry logger. Appends structured JSONL entries to `skill_invocations.jsonl` when skills are invoked. Substrate for principal-facing skill-usage analytics.
- **CAP-SNAME-001-06 (Single-Verb Exception Registry)** in `SKILL_NAMING_CONVENTION_SPEC` v1.4.0: Permits `aget-{verb}` form for approved single-verb skills (`aget-ask` SP-018, `aget-name` SP-015). Caught as governance-debt during this release's Gate 0 test remediation.
- **Version-bump script coverage** (`.aget/patterns/release/version_bump.py`): Added `template-document-processor-AGET` to apply/check enumerations. Previously silently skipped.

### Changed

- **AGET_TEMPLATE_SPEC**: Universal skills 15 → 31. Supervisor skills 18 → 37. Reflects skill-creation work completed this cycle; template conformance now tracks the expanded set.
- **v3.13.0 handoff artifact** enriched with lessons-from-main-fleet content for WorkCo (cross-fleet pattern transfer) and DEPLOYMENT_SPEC reference + skill-deployment guide. Handoff artifacts are now self-contained for remote fleets.
- **Version bump**: 3.13.0 → 3.14.0 across aget/ core and 13 templates (29 version-bearing files updated atomically; L429 compliance).  [instance-only per L600]

### Fixed

- **R-ISSUE-011 sanitization**: 3 `private-*` references removed from public v3.13 handoff. Pattern generalized into `/aget-file-issue` sanitization path (L638 private-first routing).  [instance-only per L600]
- **SESSION_SKILLS_INDEX canonical paths**: `.aget/patterns/session/` → `scripts/` per DEPLOYMENT_SPEC v1.1.0.

### Deprecated

Per POL-DEP-001 (2 minor-version grace per R-DEP-011):

- `scripts/wake_up.py` → `scripts/aget_open_session.py` (removal v3.16.0)  [instance-only per L600]
- `scripts/wind_down.py` → `scripts/aget_close_session.py` (removal v3.16.0)  [instance-only per L600]
- `scripts/wake_up_ext.py` → `scripts/aget_open_session_ext.py` (removal v3.16.0)  [instance-only per L600]
- `scripts/wind_down_ext.py` → `scripts/aget_close_session_ext.py` (removal v3.16.0)  [instance-only per L600]

v3.14 and v3.15 accept both old and new names.

### Governance

- **v3.14 scope-locked** at v1.0.0 (2026-04-18). 56 items across 6 committed themes: prefix normalization, fleet tooling, triad generalization, requirements publication, framework transparency, fleet economics. Execution through v3.14.x patches and v3.15 — this release does not claim delivery of the 56 items.

### Notes

This CHANGELOG entry is retrospective-dominant: v3.14.0's content is primarily what the v3.13 cycle finally landed, plus governance-debt repayment caught during release-day verification.

---

## [3.13.0] - 2026-04-12

**Theme**: Operational Maturation & Fleet Automation

### Added

- **validate_release_gate.py**: Structural exit-code enforcement — orchestrates 7 validators, gates on combined result, logs to gate_log.jsonl. Fixes L784 (Observation Without Consequence). (#823)  [instance-only per L600]
- **fleet_upgrade.py**: Single-script fleet migration across 14 repos. Reduces permission prompts from 25-40 to ≤5. Dry-run mode, JSON output, per-repo error handling. (#829)
- **Release Delivery Triad v0.2.0**: Builder (SP-012), Spec Auditor (SP-013), Critic (SP-014) — three-perspective quality assessment at every gate boundary. Requirements sections, tool integration, telemetry logging. (L818, #933)  [instance-only per L600]
- **8 new skills** (24→31): aget-promote-issue (SP-004), aget-describe-session (SP-009), aget-propose-actions (SP-011), aget-create-rubric (SP-003), aget-check-initiative (SP-004b), aget-process-observation (SP-002), aget-open-session (SP-010), aget-check-facts (SP-007)
- **Skill Telemetry Infrastructure**: Mandatory `## Requirements` section in SKILL.template.md. Invocation logger (log_skill_invocation.py → skill_invocations.jsonl).
- **HEALTH_CHECK_ORCHESTRATION_SPEC v0.1.0**: 3-tier health check definition (Quick/Standard/Full). Resolves L787 interpretation divergence. (#834)  [instance-only per L600]
- **WIND_DOWN_DISPLAY_SPEC v0.1.0**: Formal wind-down output format with section markers, ordering, content requirements. Unblocks SP-008 close-session. (#831)
- **GOVERNED_DISCOURSE_BOUNDARY_SPEC v0.1.0**: Governed vs Informal artifact classification. 3 high-impact terms defined. (#852)
- **check_script_divergence.py**: Tracks health_check.py, study_topic.py, wake_up.py, wind_down.py divergence across 13 templates by hash groups. (#845)
- **MIGRATION_COMPLETION_REPORT template**: Structured format for supervisor fleet upgrade reporting. (#843)
- **Catch-Up Guide**: Conditional handoff section for agents skipping versions. (#844)
- **SKILL-043 aget-create-briefing**: Universal Creation skill for narrative documents. (#810)

### Changed

- **validate_release_gate.py** (public): Added missing `import os`, updated template list from 12 (3 phantom) to 13 (actual). Critic subagent finding.
- **Handoff template**: Self-contained for remote fleets — DEPLOYMENT_SPEC access note added. (#846)

### Fixed

- **ADOPTION_GUIDE**: Removed fabricated `"fleet"` object from version.json example. (#914)
- **fleet_upgrade.py**: Removed hardcoded path fallback, replaced with environment variable. Critic subagent finding.

---

## [3.12.0] - 2026-04-04

**Theme**: Developer Surface & Governance Maturation

### Added

- **AGET_ISSUE_GOVERNANCE_SPEC v2.1.0**: 3 new capabilities — CAP-ISSUE-006 (Issue Triage), CAP-ISSUE-007 (Issue Lifecycle), CAP-ISSUE-008 (Issue Forms). 9 new EARS requirements (R-ISSUE-015 through R-ISSUE-023). 54 new SKOS vocabulary terms across 4 concept groups (triage, lifecycle, labeling, promotion_workflow). 3 new anti-patterns.
- **Issue Forms**: 3 GitHub Issue Form templates (enhancement, bug, feature) for structured public filing on aget-framework/aget.
- **Faceted label taxonomy**: 26 governed labels across 5 categories (type, priority, domain, status, owner) deployed to issue tracker.
- **REQ-HOM requirements**: 6 functional + 3 quality requirements for homepage messaging quality.
- **study_topic.py epistemic parameterization**: `--purpose` (4 values) and `--domain-keywords` flags for agent-aware KB search. Purpose weighting via config priority_areas, domain boosting via config domain_keywords. CAP-SESSION-007-06/07.
- **SOP_fleet_migration v1.4**: `gh release list` discovery step (L723).  [instance-only per L600]

### Changed

- **README.md rewritten**: 169 → 104 lines. Quick Start at line 14 (was 106). Pain-point framing. Platform claims corrected (Codex/Gemini: Compatible, not Validated). R-HOM-001 conformance 1/7 → 6/7.
- **ISSUE_FILING_GUIDE v2.1**: Added triage, lifecycle, and faceted label sections.
- **3 sections relocated to docs/**: STRATEGIC_CONTEXT.md, ARCHETYPE_ECOSYSTEM.md, ONTOLOGY_DESIGN.md (from README.md per REQ-HOM-F-005).

### Deprecated

- First deprecation cycle COMPLETE: `capture` verb, `study-up` script reference, `record-nugget` skill directory — all removed (POL-DEP-001).

---

## [3.11.1] - 2026-04-04

**Theme**: Script Rename Stabilization

### Changed

- **Script rename**: `aget_housekeeping_protocol.py` → `health_check.py` across core + 12 templates (HCNA-001). Spec amendments: AGET_SESSION_SPEC CAP-SESSION-008, AGET_RELEASE_SPEC, SESSION_SKILLS_INDEX.yaml.
- **Script rename**: `study_up.py` → `study_topic.py` across core + 12 templates (SSNA #805).
- **Config key**: `skip_sanity` → `skip_health_check` in wind_down configuration.
- **SOP_release_process.md** v1.33 → v1.37: VERSION_SCOPE state machine (L708), Phase 3.5 BLOCKING deployment_monitor --init (L772), Phase 4 structural invocation requirement (#738), repo count 13→14, tag_release.py preferred method.  [instance-only per L600]

### Added

- **tag_release.py**: Automated tag + push + GitHub Release for all 14 repos. Dynamic repo discovery, ADR-004 three-tier degradation, --dry-run support. (#739)
- **verify_deployment.py**: Version-parameterized deployment verification script (REQ-REL-F-007, #744).
- **REQ-REL-F-008**: Remote Fleet Notification requirement + AGET_RELEASE_SPEC v1.13.0 (L755, #754).  [instance-only per L600]

### Fixed

- **Homepage**: Aligned to principal's voice (L733). Conformance fixes (R-HOM-001-03/04/05).  [instance-only per L600]
- **Public handoff**: Sanitized per R-ISSUE-011 (HFX-004).
- **verify_deployment.py**: Multiple fixes — manifest format, migration_history support, self-exclusion, framework core detection.

---

## [3.11.0] - 2026-03-28

**Theme**: Skill Conformance, Configuration & Requirements Formalization

### Added

- **Requirements directory** (`requirements/`): New human-level requirements layer per L742 two-level model. REQUIREMENTS_FORMAT.md v1.0 defines the format. REQ-REL v1.1.0 is the first exemplar (6 functional + 3 quality requirements for release quality). (#725)  [instance-only per L600]
- **Hooks directory** (`.claude/hooks/`): Scaffolded across all 12 templates with README. HOOK_ADOPTION_GUIDE.md published. ADR-008 Generator level infrastructure. (#505)
- **Governance intensity field**: All 12 template AGENTS.md files now declare `governance_intensity` (Rigorous/Standard/Lightweight). 6/12 contract tests added. (#732)
- **Pre-push hook** (`push_window_guard.sh`): Blocks non-Saturday pushes to aget-framework repos. ADR-008 Generator level. (#672)
- **Homepage roadmap section**: "What's Next" section in README.md. (#637)
- **DEPLOYMENT_SPEC_v3.11.0.yaml**: State specification for v3.11.0 deployment verification.

### Changed

- **AGET_RELEASE_SPEC** v1.10.0 → v1.11.0: Added Requirements Grounding section (L742). First bidirectional requirements ↔ spec traceability. Maps 9 REQ-REL requirements to 27 CAP-RELs.  [instance-only per L600]
- **17 skill instructions remediated** for L736 conformance (SICR, #678). Assert-before-verify anti-pattern eliminated across all SKILL.md files.  [instance-only per L600]
- **"sanity check" → "health check"** terminology: 72 references updated across 12 files. (#658)
- **study_up.py**: Fixed punctuation token filter + 2-keyword threshold for cross-cutting topics. (#731)
- **REQ-REL** v1.0.0 → v1.1.0: Added CAP-REL traceability column. Status draft → proposed.

### Fixed

- **Phantom traceability**: 2 phantom CAP references cleaned (CAP-CLI-082/083, CAP-SKILL-005-001..011). (#552)
- **wind_down.py** content sync: sanity → health terminology aligned between private and public copies.

---

## [3.10.0] - 2026-03-21

**Theme**: Structural Enforcement — converting behavioral governance to structural governance

### Added

- **MUST-invoke directives** in CLAUDE.md for `/aget-create-project` and `/aget-file-issue` — structural prevention of ungoverned project creation and issue filing (D71 Layer 1)

- **Gate Boundary Protocol** in SOP_release_process.md — 6-item checklist requiring plan update + commit as structural proof of gate completion (D71 Layer 2)

- **Skill Completion Signal** pattern in `/aget-create-project` and `/aget-enhance-spec` — signal absence = incomplete execution (D71 Layer 3)

- **Structural Skill Routing table** and **Governance Bypass Detection** in CLAUDE.md — machine-readable routing with 3 bypass-type detection

- **SOP Phase -0.5: Content Sync** in SOP_release_process.md — private→public content synchronization before version bump, 4-item checklist (D69/GOV-040)

- **R-SYNC-002** spec — 6 EARS requirements governing 4 artifact types (scripts, SOPs, specs, templates) with security scan + sync manifest

- **validate_content_sync.py** — validates file-by-file sync between private and public repos

- **validate_changelogs.py** — validates CHANGELOG.md consistency across all repos for a target version

- **SYNC_MANIFEST template** — tracks sync pairs with security scan status per release

- **SKILL_SPEC_TEMPLATE.yaml** deployed to all 12 templates (#439)

- **Structural Trigger Conditions** in PATTERN_step_back_review_kb — gate completion, assumption-changing findings, boundary slack detection

### Changed

- **Skill renames** (#480): `aget-capture-observation` → `aget-record-observation`, `aget-capture-nugget` → `aget-record-nugget`, `aget-study-up` → `aget-study-topic` — 633 refs + 30 dirs across 14 repos

- **`capture` verb retired** from Learning family, replaced by `record` (CS-002 conformance)

- **Gate Execution Discipline (L001)** strengthened: MUST update plan + MUST commit at every gate boundary  [instance-only per L600]

### Fixed

- **Template hygiene** (#574): VERSION, setup.py classifier, SECURITY.md version corrected in 4 templates

- **wind_down.py**: smarter status detection (first 30 lines), new `scan_nuggets()` function

## [3.9.0] - 2026-03-15

**Theme**: Governance Enforcement — release readiness, version management, process standardization

### Added

- **Phase -1: Release Readiness** in SOP_release_process.md: 3 sub-phases (B.1 Assessment, B.2 Conformance Audit, B.3 Principal Approval) with 12-item checklist — governs Gap B transition (L663)  [instance-only per L600]

- **Phase 0.85: Deliverable Conformance Check** in SOP_release_process.md: SHALL violations are BLOCKING. Inserted between Phase 0.8 (Verification Logging) and Phase 0.9 (Pre-Release Summary)

- **Gate 0: Spec Verification (MP-1)** in TEMPLATE_PROJECT_PLAN.md: Mandatory spec verification sweep before implementation begins. Includes L611 guidance (~40% pre-resolved probability)  [instance-only per L600]

- **GOVERNANCE_PRINCIPLES.md**: 6 Tier 1 + 5 Tier 2 meta-principles (first publication to public repo)

- **release-notes/v3.9.0.md**: Deep release notes with migration guide

### Changed

- **version_bump.py**: Extended from 2/5 to 5/5 artifact types — now covers version.json, README.md, AGENTS.md, codemeta.json, CITATION.cff. New `--check VERSION` mode validates all 27 files with exit code 1 on mismatch (D64)

### Fixed

- **aget-enhance-spec SKILL.md**: Phase Selection table now includes Phase 6 (Self-Compliance) for all categories (#418). Phantom AGET_SKILLS_SPEC reference replaced with SKILL_NAMING_CONVENTION_SPEC (#419)

## [3.8.0] - 2026-03-08

**Theme**: Governance Maturation — principle codification, deliverable conformance, structural enforcement

### Added

- **GOVERNANCE_PRINCIPLES.md v1.1.0**: 6 Tier 1 + 5 Tier 2 meta-principles codifying "what rules govern the rules" (L643, H-MPC-001 CONFIRMED)  [instance-only per L600]

- **Structural Aesthetics Principle**: Third design principle integrated into DESIGN_PHILOSOPHY.md, MISSION.md, and homepage (L635, H-AES-001 CONFIRMED)  [instance-only per L600]

- **Skills**:
  - `aget-enhance-spec` v1.1.0: Specification enhancement lifecycle skill (30 requirements, 15 V-tests)
  - `aget-expand-ontology` v1.0.0: SKOS ontology expansion with web-researched, evidence-backed concepts

- **Scripts**:
  - `scripts/validate_project_plan.py`: PROJECT_PLAN existence validator — prevents prompt-as-plan anti-pattern (L340, R-GOV-PLAN-001/002/003)  [instance-only per L600]
  - `.aget/patterns/upgrade/pre_sync_check.py`: Skill customization detection before upgrade (CAP-DEP-010/011/012)

- **TEMPLATE_AGENTS_MD_SPEC v1.0.0**: Governance pattern backport to all 12 templates — `.claude/` scaffolding, skill routing tables, CLI feature adoption patterns (L640)  [instance-only per L600]

- **DEPLOYMENT_SPEC_v3.8.0.yaml**: Target-state deployment specification with verification script

### Changed

- **Conformance script**: 3 missing v3.7.0-specific check methods implemented (D16)
- **Session scripts**: 4 scripts migrated from `.aget/patterns/session/` to `scripts/` (D17)
- **identity.json**: `type` field added across templates (D19)
- **CLAUDE.md**: Stale references updated across templates (D20)
- **identity.json variants**: Archetype-specific variants aligned (D21)
- **Notification validation**: Post-release validator checks notification delivery (D13)
- **SOP headers**: 19 mechanical header edits for CAP-SOP-001 compliance (D32)
- **Deliverable conformance**: 5 SHALL violations fixed across scripts, skills, SOPs (Gate 4.5)

### Fixed

- **codemeta.json**: Version corrected from 3.6.0 to 3.8.0 (missed in v3.7.0)
- **CITATION.cff**: Version corrected from 3.6.0 to 3.8.0 (missed in v3.7.0)

### Notes

- 16/38 VERSION_SCOPE items implemented; remaining deferred to v3.9.0
- Contract tests: 135 passing
- Velocity: 0.15x estimated time (3.5h actual vs 23.5h estimated for development gates)
- Gate 4.5 (unplanned): Cross-artifact conformance audit found 5 SHALL violations — all fixed before release

---

## [3.7.0] - 2026-03-05

**Theme**: Quality Reconciliation — aligning claims with reality, closing SOP gaps, content integrity

### Added

- **CONTENT_INTEGRITY_VALIDATION_SPEC v1.0.0** (L608 remediation):  [instance-only per L600]
  - 8 CAP-CIV groups covering all L608 content claim drift dimensions  [instance-only per L600]
  - 38 EARS requirements with enforcement matrix (pre-release, post-release, conformance)
  - SKOS vocabulary (6 terms), 3 operational validators mapped

- **Specification Enhancement Lifecycle** (L622, ADR-008):  [instance-only per L600]
  - SKILL-041 `aget-enhance-spec` v1.1.0: 30 requirements, 15 V-tests
  - SOP_specification_enhancement.md: 7-phase lifecycle (Advisory enforcement)
  - Governance logging requirements (L624)  [instance-only per L600]

- **SOPs**:
  - `SOP_release_scope_decision.md` v1.0.0: 7-phase scope decision lifecycle with P1/P2/P3 rubric, value-cost scoring, deferral staleness tracking, and JSONL decision log
  - `SOP_pre_release_research.md` v1.3.0: Pre-release research procedure (18 requirements, 7 phases)

- **Spec Enhancements**:
  - AGET_RELEASE_SPEC v1.9.0: R-REL-019-07 public release handoff requirement (L511, L612)  [instance-only per L600]
  - CAP-INST-001: Instance Content Accuracy requirements (fleet count, portfolio count)
  - v3.6.0 upgrade guide section in UPGRADING.md

- **Validation Tooling**:
  - `tests/test_instantiate_template.py`: Agent creation template tests
  - `verify/validate_py_version_strings.py`: Python version string scanner (L608 Dim 8)  [instance-only per L600]

- **Release Artifacts** (L628 remediation):  [instance-only per L600]
  - `DEPLOYMENT_SPEC_v3.7.0.yaml`: Target-state deployment specification with embedded verification script
  - v3.7.0 conformance checks in `conformance_config.yaml`: 20 checks including verb naming, skill count, positioning
  - v3.6.0→v3.7.0 migration section in `docs/UPGRADING.md`: 5-step guide with verb rename commands

### Changed

- **AGET_SOP_SPEC v1.2.0**: CAP-SOP-006 SOP Lifecycle Management — 8 EARS requirements for lifecycle states (Draft, Active, Deprecated), phantom resolution, deprecation/redirect, referential integrity. 7 stale AGET_CORE_VOCABULARY cross-references fixed (→ AGET_VOCABULARY_SPEC).

- **Evidence-Based Positioning** (P2.7 — 15 READMEs + 2 specs):
  - AGET_POSITIONING_SPEC v1.3.0: Audience tiers reframed with evidenced capabilities
  - AGET_IDENTITY_SPEC v1.2.0: Value proposition reframed to lead with domain intelligence
  - All 12 template READMEs + 3 core READMEs: Removed undemonstrated profession claims, lead with persistent domain knowledge value

- **SOP_release_process.md v1.9.0**: Phase 6.4 added — release handoff creation, content sanitization checklist (no private agent names, repo references, fleet size), publication to `aget/handoffs/`, 4 V-tests (V-REL-038 through V-REL-041)

- **SOP_skill_deployment.md v1.1.0**: Phase 4 added — deprecation marking with `status: deprecated`, `superseded_by`, `deprecated_date` frontmatter fields. Validator integration (`validate_skill_deprecation.py`). Key principle: deprecated = warning, not error (ADR-008).

- **Skill Verb Vocabulary Reconciliation** (P2.10 — ~75 files across 14 repos):
  - 4 skill renames: `aget-healthcheck-*` → `aget-check-*`, `aget-sanity-check` → `aget-check-health`, `aget-studyup` → `aget-study-up`
  - YAML spec renames, SKILL.md content updates, `.claude/skills/` directory renames across all 12 templates
  - `check` and `study` registered as approved verbs
  - DESIGN_DIRECTION_skill_verb_vocabulary.md published

- **Skill Count Alignment** (P1.1): 3-way mismatch resolved — spec, README, and deployed skill counts aligned at 15 universal skills (was 14/14/15). INDEX.md v1.3.0 with 4 stale name fixes. 10 files updated.

- **`scripts/instantiate_template.py`**: Enhanced agent creation script with improved template instantiation

- **Supervisor Template**: 2 new archetype skills (`aget-check-fleet`, `aget-review-handoff`), evidence-rich `/aget-create-project` mode, version-aware health check fix. 21 total skills (6 archetype + 15 universal).

### Fixed

- **Phantom SOP Reference**: `SOP_session_end.md` → `SOP_session_handoff.md` in AGET_GOVERNANCE_HIERARCHY_SPEC (P2.5 — file never existed)
- **Stale Cross-References**: 7 `AGET_CORE_VOCABULARY` references → `AGET_VOCABULARY_SPEC` in AGET_SOP_SPEC (P2.8)
- **CHANGELOG Version Support**: "Latest Stable" corrected from v3.5.0 to current release

### Notes

- 19/26 VERSION_SCOPE items complete; 8 deferred to v3.8.0 (P2.3, P3.1-P3.5, CAP-REL-027, CAP-REL-028, CAP-DEP-010/011/012)
- Phantom SOP recount (P2.5): Original "17 phantom SOPs" from v3.6.0 reduced to 2 actionable gaps after systematic audit — most had been created during v3.6.0 and v3.7.0 development
- First `/aget-enhance-spec` dogfood complete (L624) — skill deployment deferred to v3.8.0; SOP + spec ship in this release  [instance-only per L600]
- Governance docs (CHARTER, MISSION, SCOPE_BOUNDARIES) enhanced with 5 structural improvements: canonical template registry, rolling goals, decision authority attribution, governance intensity declaration, quantitative baselines (P2.12)
- Release governance gap trilogy identified (L626/L627/L628): release planning lifecycle, SOP coverage completeness, version-coupled artifact inventory — structural fixes deferred to v3.8.0, immediate mitigations in release plan  [instance-only per L600]
- Contract tests: 134 passing + 1 skip (transient version state)

---

## [3.6.0] - 2026-02-21

**Theme**: Infrastructure Maturation — observability, content integrity, ontology

### Added

- **Release Observability Tooling** (L605 remediation — 5 scripts):  [instance-only per L600]
  - `scripts/validation_logger.py`: Persistent validation logging to `.aget/logs/validation_log.jsonl` (CAP-REL-021)
  - `scripts/run_gate.py`: Gate execution enforcement with sequential dependencies (CAP-REL-022)
  - `scripts/release_snapshot.py`: Pre/post release state snapshots (CAP-REL-023)
  - `scripts/propagation_audit.py`: Template propagation tracking with referential integrity (CAP-REL-024)
  - `scripts/health_logger.py`: Healthcheck result persistence (CAP-REL-025)

- **Validation Tooling**:
  - `verification/validate_template_references.py`: Reference integrity validation (Part A, ER-568)
  - `verification/validate_ontology_inheritance.py`: Ontology inheritance resolution (CAP-INST-007)
  - `verification/validate_skill_deprecation.py`: Skill deprecation lifecycle (CAP-SKILL-LIFE-001)

- **Universal Skill**: `aget-studyup` — focused KB research before implementation (14th universal skill, propagated to all 12 templates)

- **Canonical Script**: `scripts/study_up.py` — study-up protocol implementation  [instance-only per L600]

- **DEPLOYMENT_SPEC_v3.6.0.yaml**: Complete target state specification for fleet deployment

- **Vocabulary Terms** (AGET_VOCABULARY_SPEC v1.16.0):
  - `Declarative_Compliance`, `Behavioral_Compliance`, `Compliance_Divergence`, `Instruction_Asymmetry` — precision terms from cross-fleet compliance research

- **Spec Enhancements**:
  - AGET_RELEASE_SPEC v1.8.0: CAP-REL-021 through CAP-REL-026, Known Hazards Registry (CAP-REL-026)
  - AGET_MIGRATION_SPEC v1.6.0: CAP-MIG-018 lineage classification (7-scenario decision matrix)
  - 11 artifact scope vocabulary terms (CAP-CORE-006, CAP-TPL-017, CAP-SOP-005)

- **Learnings**: L606 (Development Standard Enforcement Gap), L607 (Referential Integrity Across Deployment Boundaries), L608 (Content Claim Drift)  [instance-only per L600]

### Changed

- **Canonical Scripts v2.0.0**: `wake_up.py` and `wind_down.py` rewritten with C3+C1 architecture (config-driven display + hook-based extensions)
- **Platform Claims**: All AGENTS.md now reference "Claude Code, Codex CLI, Gemini CLI" (was "Claude Code, Cursor, Aider, Windsurf"). Cursor and Aider moved to "Experimental" in CLI Support Matrix.
- **validate_ontology_compliance.py**: Extended with YAML ontology validation support (CAP-INST-008)
- **SOP_release_process.md v1.8.0**: Three-pass update (requirement refs, tool refs, observability tooling section)
- **SCRIPT_REGISTRY.yaml**: 50 entries (was 39, +11 new scripts)
- **README.md**: Platform status table with CLI Support Matrix link
- **GETTING_STARTED.md**: Added Codex CLI and Gemini CLI setup sections

### Fixed

- **Content Integrity** (6 dimensions of L607/L608):  [instance-only per L600]
  - Private agent name sanitization: 134 instances removed from public repo
  - template-spec-engineer-aget AGENTS.md: Replaced 1368-line copy-paste error with correct content
  - 3 missing template AGENTS.md created (executive, operator, reviewer)
  - Skill counts corrected: "13 universal" → "14 universal" in 8 files
  - Sub-template platform claims: 15 files across 5 templates updated
  - Dead links in README.md: ARCHETYPE_GUIDE.md → GETTING_STARTED.md, CONTRIBUTING.md → Issues page

### Notes

- This release builds enforcement tooling (Gates 1-3) before using it for release execution (Gates 4-6), breaking the cycle identified in L605  [instance-only per L600]
- Phase 0.9 pilot subsumed by comprehensive conformance check (12/12 templates CONFORMANT)
- 17 phantom SOPs documented as known gap (deferred to v3.7.0)
- VERSION_HISTORY.md backfill included (v3.4.0, v3.5.0, v3.6.0 entries)

---

## [3.5.0] - 2026-02-14

**Theme**: Archetype Customization + Issue Governance

### Added

- **Archetype-Specific Skills** (26 skills across 12 archetypes):
  - `aget-assess-risk`, `aget-recommend-action` (advisor)
  - `aget-analyze-data`, `aget-generate-report` (analyst)
  - `aget-design-architecture`, `aget-assess-tradeoffs` (architect)
  - `aget-assess-client`, `aget-propose-engagement` (consultant)
  - `aget-run-tests`, `aget-lint-code`, `aget-review-pr` (developer)
  - `aget-make-decision`, `aget-review-budget` (executive)
  - `aget-handle-incident`, `aget-run-playbook` (operator)
  - `aget-search-literature`, `aget-document-finding` (researcher)
  - `aget-review-artifact`, `aget-provide-feedback` (reviewer)
  - `aget-validate-spec`, `aget-generate-requirement` (spec-engineer)
  - `aget-broadcast-fleet`, `aget-review-agent`, `aget-escalate-issue` (supervisor)
  - `aget-execute-task`, `aget-report-progress` (worker)

- **Issue Governance Skill** (L520):  [instance-only per L600]
  - `aget-file-issue`: Universal skill for filing issues with L520 compliance  [instance-only per L600]
  - Automatic destination routing (private → {private-tracker}, public → aget-framework/aget)
  - Content sanitization for private patterns

- **Archetype Ontologies** (12 YAML files):
  - `ontology/ONTOLOGY_{archetype}.yaml` in all templates
  - SKOS+EARS format per L482  [instance-only per L600]

- **Skills Specification Infrastructure**:
  - `.aget/specs/skills/INDEX.md`: 40 skills index (14 universal + 26 archetype)  [instance-only per L600]
  - `.aget/specs/skills/SKILL_VOCABULARY.md` v1.2.0: 32 terms + governance terms  [instance-only per L600]
  - `ONTOLOGY_skills.yaml`: SKOS-compliant skill concepts

- **Agent Capability Ontology** (C041-C047):
  - Agent_Capability, Capability_Instance, Capability_Cluster concepts
  - AGET_VOCABULARY_SPEC Part 8: Capability Governance Terms

- **TEMPLATE_unit_test.py**: Formal template for unit test files (CAP-TEST-002-05)
- **L529 Migration Integrity Checks**: P6 check in aget_verify_conformance.py  [instance-only per L600]
  - V-SIZE: AGENTS.md < 1000 bytes = corruption
  - V-SYNTAX: @aget-version marker required

### Changed

- **AGET_TEMPLATE_SPEC.md**: 3.3.2 → 3.4.0 (archetype skills requirement)
- **AGET_TESTING_SPEC.md**: 1.0.0 → 1.1.0 (added CAP-TEST-002-05, template reference)
- **aget_verify_conformance.py**: 1.0.0 → 1.1.0 (added L529 integrity checks)  [instance-only per L600]
- **SOP_aget_create.md**: 2.1.0 → 2.2.0 (archetype skill deployment)
- **SOP_aget_migrate.md**: 1.1.0 → 1.2.0 (archetype migration)

### Breaking Changes

- **validation/ → verification/**: Directory renamed (44 files moved)
  - **Migration**: Update import paths: `from validation.X` → `from verification.X`
  - **Migration**: Update script references: `validation/` → `verification/`
  - **Rationale**: Naming consistency (verification scripts verify conformance)
  - **Affects**: Any code importing from `aget/validation/`

---

## [3.4.0] - 2026-01-18

**Theme**: Session Skills Maturity + Governance Formalization

### Added

- **Session Protocol Enhancements** (CAP-SESSION-010, 011, 012):
  - `wind_down.py`: Re-entrancy guard prevents concurrent executions (CAP-SESSION-010)
  - `wind_down.py`: Sanity gate runs abbreviated health check before session end (CAP-SESSION-012)
  - `wake_up.py`: Calendar awareness displays date and release window notifications (CAP-SESSION-011)
  - Cross-CLI validation on Claude Code, Codex CLI, and Gemini CLI

- **Governance Artifact SOPs and Templates**:
  - `SOP_L-DOC_CREATION.md`: Standard procedure for creating L-docs
  - `TEMPLATE_L-DOC.md`: Reusable L-doc template
  - `SOP_ENHANCEMENT_REQUEST.md`: Standard procedure for Enhancement Requests
  - `TEMPLATE_ENHANCEMENT_REQUEST.md`: Reusable Enhancement Request template
  - `SOP_project_plan_archival.md`: PROJECT_PLAN → evolution workflow (CAP-EVOL-008)

- **Release Governance** (VERSION_SCOPE formalization):
  - AGET_VOCABULARY_SPEC: 8 VERSION_SCOPE terms formalized
  - CAP-REL-012 through CAP-REL-018: VERSION_SCOPE requirements in EARS format
  - SOP Phase 2.5: Vocabulary/spec reconciliation protocol
  - SOP Phase 2.6: SOP/Template reconciliation protocol

- **Behavioral Governance**:
  - L552: Imperative Escalation Bypass pattern documented  [instance-only per L600]
  - R-BEHAV-EAC-*: Behavioral requirements for escalation acknowledgment

- **Spec-First Documentation**:
  - `AGET_IDENTITY_SPEC.yaml`: Agent identity specification (machine-readable)
  - `AGET_POSITIONING_SPEC.yaml`: Market positioning specification (machine-readable)
  - `codemeta.json`: Software metadata standard
  - `CITATION.cff`: Citation file format for academic reference

- **Template Infrastructure**:
  - `sops/` directory with SOP_escalation.md in all 12 templates (R-TEMPLATE-001)

- **Standards Document Ontology** (L502, prior internal authoring plan):  [instance-only per L600]
  - AGET_VOCABULARY_SPEC Part 7: Document type hierarchy, authority model, traceability properties
  - 6 exemplar specification entries with `aget:defines` traceability
  - `check_ontology_coherence.sh`: Lightweight vocabulary coherence checker
  - `SOP_specification_consolidation.md`: Consolidation process
  - `SOP_artifact_deprecation.md`: Deprecation process with authority lifecycle
  - INDEX.md Authority column (CANONICAL, Active, Draft, Deprecated)

- **Release Window Timing** (CAP-REL-011):
  - AGET_RELEASE_SPEC v1.3.0: Release_Window vocabulary, CAP-REL-011 requirements
  - SOP_release_process.md v1.3.0: V0.0 timing check in Phase 0
  - Preferred windows: Thursday AM, Friday PM
  - Advisory (SHOULD) requirement with acknowledgment for off-window releases

### Changed

- **AGET_SESSION_SPEC.md**: 1.1.0 → 1.2.0 (CAP-SESSION-010, 011, 012)
- **AGET_PROJECT_PLAN_SPEC.md**: 1.1.0 → 1.2.0 (CAP-PP-013 through 018)
- **AGET_TEMPLATE_SPEC.md**: 3.3.1 → 3.3.2 (R-TEMPLATE-001)
- **AGET_EVOLUTION_SPEC.md**: 1.0.0 → 1.1.0 (PROJECT_PLAN_Entry type, CAP-EVOL-008)

- **PROJECT_PLAN Template v2.0** (L515, #233, #247):  [instance-only per L600]
  - Consolidated to single canonical template at `templates/PROJECT_PLAN_TEMPLATE.md`
  - Removed duplicate from `docs/templates/`
  - Added Plan_Status controlled vocabulary (#232)
  - Added Gate Naming Convention guidance (#233)
  - Added mandatory Project Closure Checklist (#247)
  - Added status transition rules
  - Added Gate -1 (Pre-Execution) gate
  - Added Operational Context section (CAP-PP-014)
  - Added Retrospective section (L435)  [instance-only per L600]

- **validate_project_plan.py** (L515, #233):  [instance-only per L600]
  - Now supports multiple gate naming conventions: G-N:, Gate N:, Gate N.M:, {Track}-N:
  - Extended --strict mode to check closure checklist (L515/#247)  [instance-only per L600]
  - Improved error messages with gate name truncation

- **AGET Lifecycle SOPs renamed to active verb pattern** (AI-1, SOP_SOP_CREATION.md):
  - `SOP_agent_instance_creation.md` → `SOP_aget_create.md`
  - `SOP_instance_migration_v3.md` → `SOP_aget_migrate.md`
  - Pattern: `SOP_aget_{active_verb}.md` per naming convention
  - 50 files updated across 7 repositories

### Learnings Captured

- L554: Hierarchical PROJECT_PLAN gap — SOP needs top-level vs contributing guidance  [instance-only per L600]
- L555-candidate: KB review should precede governance artifact creation  [instance-only per L600]
- L556-candidate: V-tests validate presence, not correctness  [instance-only per L600]

### Metrics

| Metric | Value |
|--------|-------|
| GO issues resolved | 10 |
| Implementations completed | 12 |
| Specs updated | 4 |
| New SOPs | 4 |
| New templates | 3 |
| Templates with sops/ + SOP files | 12/12 |
| Session tests passing | 38 |

### Migration Guide

**For Existing Agents**:
1. Update version files: Bump `.aget/version.json` to 3.4.0
2. Create sops/ directory: If not present, create `sops/` and add at least one SOP file (e.g., `SOP_escalation.md`)
3. Review session scripts: Verify wake_up.py and wind_down.py compatibility

**Breaking Changes**: None. v3.4.0 is backward compatible with v3.3.x agents.

### Contributing Projects

This release aggregates work from six completed PROJECT_PLANs:
1. prior internal authoring plan
2. prior internal authoring plan
3. prior internal authoring plan
4. prior internal authoring plan
5. prior internal authoring plan
6. prior internal authoring plan

---

## [3.3.0] - 2026-01-10

**Theme**: Shell Integration + Executable Knowledge Ontology

### Added

- **Shell Integration** (L452):  [instance-only per L600]
  - `shell/aget.zsh`: Main shell orchestration file
  - `shell/profiles.zsh`: CLI backend profiles (Claude Code, Cursor, Aider, Gemini, Windsurf)
  - `scripts/generate_agents_zsh.py`: Alias generator for agent directories
  - `docs/SHELL_INTEGRATION.md`: User documentation

- **Executable Knowledge Ontology** (L451, L453):  [instance-only per L600]
  - `AGET_EXECUTABLE_KNOWLEDGE_SPEC.md`: EKO axis definitions (Determinism, Reusability, Abstraction)
  - `AGET_EVOLUTION_SPEC.md`: Evolution entry type standardization (L-doc, D-doc, DISC-doc)
  - VOCABULARY_SPEC Part 5: EKO terms

- **Ontology-Driven Agent Creation** (L481, L482):  [instance-only per L600]
  - `SOP_aget_create.md`: SKOS+EARS-grounded creation process
  - `scripts/generate_template_ontology.py`: Template vocabulary generator
  - `validation/validate_ontology_compliance.py`: SKOS compliance validator
  - 12 template vocabularies: All templates now have specs/*_VOCABULARY.md
  - R-REL-015: "We do not leave published templates behind"

- **Session Governance**:
  - `SOP_point_upgrade.md`: Formal point upgrade procedure (L444 conformance)  [instance-only per L600]
  - CAP-PP-012: Artifact comprehensibility (merged #67)

- **18 New L-docs**: L451-L453, L460-L468, L478-L482, L500-L503  [instance-only per L600]

### Changed

- **Template Conformance**: All 12 templates now have SKOS-compliant vocabularies
- **SOP_release_process.md**: v1.10 with R-REL-015 (template conformance)
- **AGET_PORTABILITY_SPEC.md**: Shell integration references
- **AGET_COMPATIBILITY_SPEC.md**: Zsh/bash support section

### Fixed

- **Version Documentation Gap**: README.md and VERSION_HISTORY.md updated (were stale at v2.11.0)

### Notes

This release establishes the foundation for ontology-driven agent creation, where template
vocabularies DRIVE instance behavior (L481). All published templates now conform to  [instance-only per L600]
SKOS vocabulary standards, enabling fleet supervisors to validate instance compliance.

---

## [3.2.1] - 2026-01-04

**Theme**: Version Inventory Coherence (L444 Remediation)  [instance-only per L600]

### Fixed

- **Version Consistency**: All version-bearing files now consistent across 7 repos
  - AGENTS.md headers updated (were stuck at v3.1.0)
  - manifest.yaml version fields updated (were stuck at 3.1.0)
  - version.json files updated to 3.2.1
- **Coherence Testing**: Added V7.1.4, V7.1.5, V7.1.6 tests to Gate 7
  - V7.1.4: AGENTS.md header version check
  - V7.1.5: manifest.yaml version field check
  - V7.1.6: No stale version references check
- **SOP Update**: `SOP_release_process.md` v1.7 with L444 coherence testing section  [instance-only per L600]

### Added

- **L444**: Version Inventory Coherence Requirement learning document  [instance-only per L600]
- **R-REL-VER-001**: New requirement for version inventory coherence

### Notes

This patch release addresses version inconsistencies discovered during v3.2.0 retrospective.
Root cause: Gate 7 checklist verified version.json but not AGENTS.md or manifest.yaml.

See L444 for full 5-why analysis and process improvements.  [instance-only per L600]

---

## [3.2.0] - 2026-01-04

**Theme**: Specification Architecture

### Added

- **7 New Specifications**: Comprehensive governance coverage
  - `AGET_TESTING_SPEC.md`: Contract testing requirements (CAP-TEST-001 to CAP-TEST-009)
  - `AGET_RELEASE_SPEC.md`: Release process requirements (CAP-REL-001 to CAP-REL-006)
  - `AGET_DOCUMENTATION_SPEC.md`: Documentation standards (CAP-DOC-001 to CAP-DOC-007)
  - `AGET_ORGANIZATION_SPEC.md`: Organization artifacts (CAP-ORG-001 to CAP-ORG-003)
  - `AGET_ERROR_SPEC.md`: Error handling patterns (CAP-ERR-001 to CAP-ERR-005)
  - `AGET_SECURITY_SPEC.md`: Security requirements (CAP-SEC-001 to CAP-SEC-004)
  - `AGET_PROJECT_PLAN_SPEC.md`: Planning standards (CAP-PP-001 to CAP-PP-011)
- **Naming Convention Expansion**: 4 → 10 categories (L439)  [instance-only per L600]
  - Category F: Standard Open-Source Files (README, LICENSE, CHANGELOG, CONTRIBUTING)
  - Category G: Requirement Documents (R-XXX-NNN pattern)
  - Category H: Change Proposals (CP-NNN_name.md)
  - Category I: Protocol Documents (*_PROTOCOL.md)
  - Category J: Checklists (*_CHECKLIST.md)
  - Domain Codes Registry (17 registered: REL, TPL, WAKE, etc.)
  - Git Branch Naming (feature/, fix/, docs/, etc.)
  - Git Tag Naming (vM.m.p[-prerelease])
- **Specification Index System**:
  - `INDEX.md`: Master list of 30 specifications
  - `REQUIREMENTS_MATRIX.md`: 78 CAP requirements cross-referenced
- **Standardized Spec Headers**:
  - YAML frontmatter with version, status, domain, dependencies
  - `migrate_spec_headers.py` migration script
  - JSON Schema for header validation
- **6 New Validators** (L433 remediation):  [instance-only per L600]
  - `validate_license_compliance.py`: Apache 2.0 verification (CAP-LIC-001 to CAP-LIC-004)
  - `validate_agent_structure.py`: 5D directory validation (CAP-STRUCT-001 to CAP-STRUCT-005)
  - `validate_release_gate.py`: Release gate enforcement (R-REL-006, L440)  [instance-only per L600]
  - `validate_ldoc_index.py`: L-doc index consistency (CAP-MEMORY-008)
  - `validate_sop_compliance.py`: SOP format validation (CAP-SOP-001 to CAP-SOP-004)
  - `validate_homepage_messaging.py`: Homepage validation (CAP-ORG-001, CAP-ORG-002)

### Changed

- Validator inventory: 24 → 30 implemented
- Spec count: 23 → 30 (7 new specifications)
- Naming categories: 4 → 10 (6 new categories)
- All specs now have standardized headers with version, status, dependencies
- VALIDATOR_INVENTORY.md now tracks theater ratio (33% → target <10%)

### Documentation

- INDEX.md: Central specification registry
- REQUIREMENTS_MATRIX.md: Complete CAP requirement inventory
- PROJECT_PLAN_TEMPLATE.md: Standard planning format with V-tests (CAP-PP-011)

### Learnings Captured

- L439: Standard Open-Source Files as Category F  [instance-only per L600]
- L440: "A checkbox is not a verification. A passing test is."  [instance-only per L600]
- L441: Theater Ratio as Specification Quality Metric  [instance-only per L600]
- L442: Declarative vs Executable Verification  [instance-only per L600]
- L443: Theater Ratio Paradox (new specs increase denominator)  [instance-only per L600]

### Tests

30 validators implemented (theater ratio 33%, target <10% for v3.3.0)

---

## [3.1.0] - 2026-01-04

### Added

- **Complete Session Lifecycle**: Full session protocol suite in all templates
  - `wake_up.py`: Session initialization (R-WAKE-001 to R-WAKE-007)
  - `aget_housekeeping_protocol.py`: Mid-session sanity checks (R-SANITY-001 to R-SANITY-007)
  - `wind_down.py`: Session close with sanity gate (R-WIND-001 to R-WIND-006)
- **L-Doc Format v2**: Structured metadata for cross-agent pattern discovery
  - `format_version: "2.0"` header
  - `migrate_ldoc_to_v2.py` migration tool
  - JSON Schema validation (`schemas/ldoc_v2.json`)
- **Fleet Governance Patterns**:
  - Role Boundary Awareness (PATTERN_role_boundary_awareness.md)
  - Version Sync (`version_sync.py`) for fleet-wide consistency
  - Issue Routing via `.aget/config/issue_routing.yaml`
- **Workflow Automation Scripts**:
  - `learning_to_enhancement.py`: L-doc → GitHub Issue workflow
  - `cascade_ldoc_to_sop.py`: L-doc → SOP cascade automation
  - `validate_cli_settings.py`: CLI settings hygiene validation
  - `validate_fleet.py`: Fleet-wide validation
- **CLI Settings Standard**: R-CLI-001 to R-CLI-005 for Claude Code, Codex, Cursor
- **Organization Artifact Specification**: CAP-ORG-001 (homepage update requirements)

### Changed

- All scripts support `--json` output for cross-CLI automation
- All scripts implement L038 (Agent-Agnostic) and L021 (Verify-Before-Modify)  [instance-only per L600]
- AGET_FRAMEWORK_SPEC updated to 10 capability domains (added CAP-ORG)
- RELEASE_VERIFICATION_CHECKLIST updated with Gate 7 (Organization Artifacts)

### Fixed

- #14: Naming validator index file exception
- #15: Migration guide documentation enhancements
- #16: AGENTS.md Project Context version in migration script

---

## [3.0.0] - 2025-12-28

### Added

- **5D Composition Architecture**: Structured directories for agent composition
  - `.aget/persona/` - Agent identity and behavioral characteristics
  - `.aget/memory/` - Session handoffs and persistent state
  - `.aget/reasoning/` - Decision frameworks and policies
  - `.aget/skills/` - Patterns, SOPs, and automation scripts
  - `.aget/context/` - Environmental and domain information
- **Instance Type System**: Clear distinction between `aget` (advisory), `AGET` (action-taking), and `template`
- **Template Field**: Replaces `roles` array with single `template` field in version.json
- **Archetype Field**: High-level classification (supervisor, worker, advisor, consultant, developer, spec-engineer)
- **v3.0 Contract Tests**: Updated test suite supporting 5D architecture and v3.0 schema

### Changed

- **BREAKING**: `roles` field removed from version.json (use `template` and `instance_type`)
- **BREAKING**: `persona` field in version.json now optional (use `.aget/persona/` directory)
- Manifest version: 2.0 → 3.0
- All 6 templates migrated to 5D architecture

### Migration Guide

Agents upgrading from v2.x:
1. Add `template` field (archetype name)
2. Add `instance_type` field (`aget`, `AGET`, or `template`)
3. Add `archetype` field (high-level classification)
4. Create `.aget/persona/`, `.aget/memory/`, `.aget/reasoning/`, `.aget/skills/`, `.aget/context/` directories
5. Remove `roles` field (deprecated)
6. See `docs/FLEET_MIGRATION_GUIDE.md` for detailed steps

---

## [2.12.0] - 2025-12-25

### Added

- **Capability Architecture Completion**: Full implementation of capability composition system
- **CAPABILITY_SPEC_v1.0_SCHEMA.yaml**: JSON Schema for capability specifications
- **TEMPLATE_MANIFEST_v1.0_SCHEMA.yaml**: JSON Schema for agent composition declarations
- **COMPOSITION_SPEC_v1.0.md**: DAG composition rules, conflict detection, resolution strategies
- **5 Capability Specifications**:
  - `memory-management` (upgraded from DRAFT to v1.0 APPROVED)
  - `domain-knowledge` (P0 - 12+ agent demand)
  - `structured-outputs` (P0 - 8+ agent demand)
  - `collaboration` (P1 - multi-agent coordination)
  - `org-kb` (P1 - 5W+H organizational knowledge base)
- **3 Validators**:
  - `validate_capability_spec.py`: Schema compliance for capability specs
  - `validate_template_manifest.py`: Manifest structure validation
  - `validate_composition.py`: DAG conflict detection, prerequisite checking
- **80 Capability Architecture Tests**: Comprehensive test suite across 5 test files
- **3 Practitioner Guides**:
  - `CAPABILITY_AUTHOR_GUIDE.md`: How to create new capabilities (521 lines)
  - `COMPOSITION_GUIDE.md`: How to compose agents from capabilities (556 lines)
  - `FLEET_MIGRATION_GUIDE.md`: Step-by-step migration procedures (618 lines)

### Changed

- Architecture completeness: 65% → 100% (all 5 layers complete)
- Fleet Migration Phase 2 prerequisites: All satisfied

### Documentation

- Pattern documents for structured-outputs and collaboration capabilities
- Cross-referenced documentation ecosystem for practitioners
- Pilot agent inventory with version gap analysis

### Tests

80 passing (capability architecture tests)
- test_capability_spec_validation.py (18 tests)
- test_template_manifest_validation.py (14 tests)
- test_composition_validation.py (16 tests)
- test_agent_type_instantiation.py (12 tests)
- test_capability_contracts.py (20 tests)

### Fleet Migration Enablement

- 5 pilot agents documented with projected compositions
- Migration complexity ranking established
- Recommended migration order (3 waves)

---

## [2.11.0] - 2025-12-24

### Added

- **Memory Architecture (L335)**: 6-layer information model for persistent knowledge across sessions  [instance-only per L600]
- **L352 Traceability Pattern**: Five-tier requirement-to-test traceability system  [instance-only per L600]
- **R-PUB-001 Public Release Completeness**: 8 requirements ensuring user-visible release quality
- **Post-release validation automation**: `post_release_validation.py` automates 6/8 completeness checks
- **Public framework governance documentation**: VERSIONING.md, RELEASES.md, UPGRADING.md, COMMUNICATION_STANDARDS.md
- **Configurable wake-up output**: 7 customizable sections for agent session initialization
- **Version migration protocol (R-REL-006)**: Framework manager self-updates before releasing public repos
- **Process Specification Pilot (v0.1)**: YAML-based workflow definitions
- **Vocabulary Standard**: SKOS-based terminology management
- **CLI Settings templates**: Pre-configured settings for Claude Code, Codex, Gemini, Cursor

### Changed

- Enhanced RELEASE_PROCESS.md with Phase 4 (Post-Release Validation) and Phase 5 (Public Announcement)
- Framework Specification pattern now supports cumulative + delta views
- SESSION_HANDOFF protocol updated with memory layer integration

### Documentation

- Created VERSION_HISTORY.md: Complete version timeline with transparent gap acknowledgment
- Created PUBLIC_RELEASE_VALIDATION.md: Manual validation checklist for releases
- Enhanced organizational homepage with current version consistency
- Added 40 contract tests with full L352 traceability matrix  [instance-only per L600]

### Learnings Captured

- L353: Pattern Efficiency Scaling  [instance-only per L600]
- L354: Meta-Testing Viability  [instance-only per L600]
- L355: Pilot-Phase Flexibility  [instance-only per L600]
- L356: User-Driven Enhancement Value  [instance-only per L600]
- L357: Version Migration as Explicit Deliverable  [instance-only per L600]
- L358: Tags ≠ Releases on GitHub (process gap discovery)  [instance-only per L600]

### Tests

80 passing (40 L352 pattern tests + 40 baseline tests)  [instance-only per L600]

**See**: [AGET_DELTA_v2.11.md](specs/deltas/AGET_DELTA_v2.11.md) for complete technical specification

---

## [2.10.0] - 2025-12-24

**Note**: Work completed 2025-12-13. GitHub Release created retroactively on 2025-12-24 as part of public framework governance enhancement.

### Added

- **Capability Composition Architecture**: Framework for defining agent types via capability combinations
- **6 Agent Type Specifications**: Data Science, Executive Advisor, Specification Owner, Software Development Owner, Knowledge Owner, Research Advisor
- **Executive Advisor Pattern**: 5W+H knowledge base architecture for strategic guidance
- **Domain Specialist Pattern**: Structured output formats for specialized agent responses
- **Theoretical Grounding Protocol (L332)**: Maps framework concepts to established theory (BDI, Actor Model, Extended Mind, Cybernetics)  [instance-only per L600]
- **Knowledge Inheritance Requirement (L330)**: Framework owners must inherit institutional knowledge  [instance-only per L600]

### Changed

- Agent type model: From rigid categories to capability-based composition
- Pattern documentation: Structured format with theoretical foundations

### Learnings Captured

- L330: Knowledge Inheritance Requirement  [instance-only per L600]
- L331: Theoretical Foundations of Agency  [instance-only per L600]
- L332: Theoretical Grounding Protocol  [instance-only per L600]

### Tests

39 passing (contract tests for capability specifications)

**See**: specs/deltas/AGET_DELTA_v2.10.md for complete changes (if available)

---

## [2.9.0] - 2025-11-24

**Note**: Partial release - only advisor-family templates received GitHub Releases. Core aget/ repository did not have a public release.

### Added

- **Session location standard**: sessions/ directory at repository root
- **Session metadata standard**: YAML frontmatter for session files
- **Memory layer for advisors**: .memory/ directory structure for knowledge persistence
- **5-layer knowledge architecture**: Organized knowledge storage system
- **Fleet-wide migration protocol**: Coordinated version updates across 28 agents

### Changed

- Information storage standardized across all agent types
- Memory patterns enhanced for long-running advisory sessions

**See**: Template-specific releases for detailed changes:
- [template-advisor-aget v2.9.0](https://github.com/aget-framework/template-advisor-aget/releases/tag/v2.9.0)
- [template-consultant-aget v2.9.0](https://github.com/aget-framework/template-consultant-aget/releases/tag/v2.9.0)
- [template-developer-aget v2.9.0](https://github.com/aget-framework/template-developer-aget/releases/tag/v2.9.0)
- [template-spec-engineer-aget v2.9.0](https://github.com/aget-framework/template-spec-engineer-aget/releases/tag/v2.9.0)

---

## [2.8.0] - 2025-11-10

**Note**: Core aget/ repository did not have a public GitHub Release for this version.

### Added

- **Friction Reduction Enhancements**: Streamlined workflows for common agent tasks
- **Enhancement Filing Protocol**: Standardized process for proposing framework improvements
- **Planning Framework**: PROJECT_PLAN templates for multi-gate work

### Changed

- Agent configuration templates simplified
- Documentation structure reorganized for better discoverability

**See**: Template-specific releases for detailed changes (all 6 templates released)

---

## [2.7.0] - 2025-10-13

**Note**: Core aget/ repository did not have a public GitHub Release for this version.

### Added

- **Portfolio Governance**: Multi-portfolio agent management (main, ccb, workco, etc.)
- **Portfolio Field**: `portfolio` metadata in .aget/version.json
- **Naming Conventions**: Standardized agent naming patterns (domain-specialty-type format)
- **Advisor Personas**: Enhanced role definitions for advisor-type agents

### Changed

- Agent identity model expanded to include portfolio affiliation
- Scope boundaries clarified across portfolios

**See**: Template-specific releases for detailed changes

---

## [2.6.0] - 2025-10-12

**Note**: Version documented in internal migration history but no public GitHub Releases created (known gap).

### Added

- **Size Management**: Mechanisms for handling large knowledge bases

### Known Gap

This version exists in migration_history but was never published as a GitHub Release. Work transitioned directly to v2.7.0.

---

## [2.5.0] - 2025-10-04

**Note**: Partial release - only some templates (template-worker-aget confirmed).

### Added

- **Validation Framework**: Contract testing infrastructure
- **Quality Gates**: Validation checkpoints for agent compliance

**See**: [template-worker-aget v2.5.0](https://github.com/aget-framework/template-worker-aget/releases/tag/v2.5.0) for details

---

## [2.4.0] - 2025-10-03

### Added

- **Clarity Enhancements**: Improved documentation and agent instructions
- **Configuration Refinements**: Streamlined AGENTS.md templates

**See**: [template-worker-aget v2.4.0](https://github.com/aget-framework/template-worker-aget/releases/tag/v2.4.0)

---

## [2.3.0] - 2025-10-02

### Added

- **Collaboration Infrastructure**: Patterns for human-AI collaboration
- **Session Protocols**: Standards for agent session management

**See**: [template-worker-aget v2.3.0](https://github.com/aget-framework/template-worker-aget/releases/tag/v2.3.0)

---

## [2.2.0] - 2025-09-30

### Added

- **Intelligence-Enabled Specification Creation**: AI-assisted spec generation
- **Specification Templates**: Structured formats for requirement documentation

**See**: [template-worker-aget v2.2.0](https://github.com/aget-framework/template-worker-aget/releases/tag/v2.2.0)

---

## [2.1.0] - 2025-09-29

**The Ownership Release**

### Added

- **Ownership Model**: Agents manage specific repositories and artifacts
- **Responsibility Boundaries**: Clear definitions of agent scope and authority

**See**: [template-worker-aget v2.1.0](https://github.com/aget-framework/template-worker-aget/releases/tag/v2.1.0)

---

## [2.0.0] - 2025-09-XX

**Initial Public Framework Architecture**

### Added

- **AGET Framework Core**: CLI-based human-AI collaborative coding framework
- **Template System**: Reusable agent configurations (Worker, Advisor, Supervisor)
- **AGENTS.md Standard**: Configuration file format for CLI tool integration
- **Contract Testing**: Validation system for agent compliance
- **.aget/ Directory Structure**: Standard configuration and pattern storage

### Core Principles Established

- AGET = Configuration & Lifecycle Management (not a runtime)
- Conversation layer only (no code execution)
- Optimizes for human-AI collaboration quality

**Breaking Changes from v1.x**

- Complete architecture redesign
- New configuration format
- Template-based approach replaces ad-hoc configurations

---

## Historical Version Gaps

**Transparency Note**: The aget/ core repository had incomplete GitHub Release history prior to v2.11.0 due to the private→public transition process focusing on content visibility without establishing comprehensive public release discipline.

**Gaps**:
- v2.5.0 through v2.9.0: No aget/ releases (template releases exist)
- v2.6.0: No releases for any repository
- v2.9.0: Partial release (4/7 templates)

**Root Cause**: Internal versioning (version.json) was maintained rigorously, but public releases (GitHub Releases) were inconsistent.

**Resolution**: v2.11.0 established public framework governance with R-PUB-001 requirements and automated post-release validation.

**See**: [VERSION_HISTORY.md](docs/VERSION_HISTORY.md) for complete gap analysis

---

## Version Support

**Latest Stable**: v3.15.0
**Support Window**: Latest release receives full support (bug fixes, enhancements)
**Previous Minor** (v3.14.x): Security fixes only
**Older Versions**: No active support (upgrade recommended)

---

## How to Upgrade

See [UPGRADING.md](docs/UPGRADING.md) for version-specific migration guides and safe upgrade procedures.

---

## Links

- [GitHub Releases](https://github.com/aget-framework/aget/releases)
- [Version History](docs/VERSION_HISTORY.md)
- [Versioning Policy](docs/VERSIONING.md)
- [Release Process](docs/RELEASES.md)
- [Upgrade Guide](docs/UPGRADING.md)
- [Issue Tracker](https://github.com/aget-framework/aget/issues)

---

*CHANGELOG.md - Updated 2026-03-01*
*Maintained by: aget-framework maintainers*
