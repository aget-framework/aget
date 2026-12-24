# Contributing to AGET

Thanks for your interest in AGET. This guide covers how to propose changes to the
framework core and to the agent templates.

## Where things live

| Repository | What it holds | Issues |
|---|---|---|
| [`aget-framework/aget`](https://github.com/aget-framework/aget) | Framework core: specs, SOPs, validators, docs | **Open here** |
| `aget-framework/template-*-aget` | Agent templates, one per archetype | Disabled — use `aget` |

Template repositories have issues disabled deliberately, so that discussion is not
fragmented across fourteen trackers. **File everything against `aget-framework/aget`.**

## Contribution types

| Type | Description | Typical effort |
|---|---|---|
| Bug fix | Fix an existing defect | Low |
| Documentation | Correct or extend docs and examples | Low |
| Enhancement | Improve an existing capability | Medium |
| New feature | Add a new capability | High |

## Before you start

1. **Search existing issues** on `aget-framework/aget` — including closed ones.
2. **Identify the target.** Each template is independent and versioned separately;
   a change to one template usually needs the same change in the others. Say in
   your issue which repositories you believe are affected.
3. **Read the relevant spec.** Framework behaviour is specified, not just
   implemented — see [`specs/`](https://github.com/aget-framework/aget/tree/main/specs).
   If the code and the spec disagree, that is itself a reportable defect, and the
   spec may be the thing that is wrong.

### Template structure

```
template-*/
├── .aget/
│   ├── version.json    ← version info
│   └── evolution/      ← learning documents
├── AGENTS.md           ← agent configuration
├── CHANGELOG.md        ← release history
└── ...
```

## Workflow

1. Fork via the GitHub UI, then clone your fork (`YOUR_USERNAME` is your GitHub name) and make a branch:

   ```bash
   git clone git@github.com:YOUR_USERNAME/aget.git
   cd aget
   git checkout -b fix/short-description
   ```

2. Once, a Python environment with the two packages the tests need:

   ```bash
   python3 -m venv ~/.venvs/aget
   source ~/.venvs/aget/bin/activate
   python3 -m pip install pytest pyyaml
   ```

3. Make your changes, then test:

   ```bash
   python3 -m pytest tests -q
   ```

4. Stage your files with `git add`, commit with a sign-off (`-s`, see "Sign your work" below), then push:

   ```bash
   git commit -s -m "fix: brief description"
   git push origin fix/short-description
   ```

5. Open a PR against aget-framework/aget.

CI runs tests on Python 3.10–3.14, a blocking lint set (`ruff --select E9,F63,F7,F82`),
and a check that no operator-identifying home paths appear in the repository.

## Sign your work

AGET uses the [Developer Certificate of Origin](https://developercertificate.org/)
(DCO), version 1.1. **Every commit in a pull request must be signed off.** A
sign-off is a `Signed-off-by` line at the end of the commit message, carrying the
name and email address from your git configuration:

```text
Signed-off-by: Jane Developer <jane@example.com>
```

By adding that line you certify the statement below. A pull request cannot be
merged while any of its commits lacks a sign-off.

Signing off certifies you have the right to submit the contribution (DCO
clause (a)). If your employer may hold rights in it, for example under an
IP-assignment agreement or because you wrote it as part of your job, check that
you have that right first; this may require your employer's permission.

```text
Developer Certificate of Origin
Version 1.1

Copyright (C) 2004, 2006 The Linux Foundation and its contributors.

Everyone is permitted to copy and distribute verbatim copies of this
license document, but changing it is not allowed.


Developer's Certificate of Origin 1.1

By making a contribution to this project, I certify that:

(a) The contribution was created in whole or in part by me and I
    have the right to submit it under the open source license
    indicated in the file; or

(b) The contribution is based upon previous work that, to the best
    of my knowledge, is covered under an appropriate open source
    license and I have the right under that license to submit that
    work with modifications, whether created in whole or in part
    by me, under the same open source license (unless I am
    permitted to submit under a different license), as indicated
    in the file; or

(c) The contribution was provided directly to me by some other
    person who certified (a), (b) or (c) and I have not modified
    it.

(d) I understand and agree that this project and the contribution
    are public and that a record of the contribution (including all
    personal information I submit with it, including my sign-off) is
    maintained indefinitely and may be redistributed consistent with
    this project or the open source license(s) involved.
```

### How to sign off

Pass `-s` (`--signoff`) when you commit. Git writes the line from your `user.name`
and `user.email`:

```bash
git commit -s -m "fix: brief description"
```

To add a sign-off to commits you have already made, before the pull request is merged:

```bash
git commit --amend -s --no-edit
```

That signs the latest commit only. For the last three (use your own count):

```bash
git rebase --signoff HEAD~3
```

Then send the changed commits:

```bash
git push --force-with-lease origin fix/short-description
```

If you commit in a web editor, make sure the commit message ends with the
`Signed-off-by` line.

## Pull request requirements

- [ ] Clear description of what changes and why
- [ ] Tests pass
- [ ] Every commit is signed off (`git commit -s`) — see [Sign your work](#sign-your-work)
- [ ] `CHANGELOG.md` updated under `## [Unreleased]`
- [ ] Documentation updated where behaviour changed
- [ ] No breaking changes, or a migration note is included

Changelog entries follow [Keep a Changelog](https://keepachangelog.com/):

```markdown
## [Unreleased]

### Added
- Your new capability (#PR)

### Fixed
- Defect description (#PR)
```

## Code standards

**`AGENTS.md` changes**
- Follow the existing section structure.
- Keep the file within **40,000 characters** (`CAP-TPL-008-01`, `specs/AGET_TEMPLATE_SPEC.md`).
- Verify the wake-up and wind-down protocols still run.

**`.aget/` changes**
- Update `version.json` when adding capabilities.
- Record significant patterns under `evolution/`.

**Pattern changes**
- Patterns expose an `apply_pattern()` function.
- Include a docstring with a usage example.
- Add a corresponding test.

**Specification changes**
- Requirements use [EARS](https://alistairmavin.com/ears/) patterns and carry a
  `CAP-{DOMAIN}-{NNN}` identifier.
- A requirement should name how it is verified. A requirement with no verification
  path is documentation, not a specification.

## Review process

1. PR submitted
2. Maintainer review
3. Feedback addressed
4. Approval and merge to `main`
5. Released on the next version cycle — see
   [`docs/RELEASES.md`](https://github.com/aget-framework/aget/blob/main/docs/RELEASES.md)
   and [`CHANGELOG.md`](https://github.com/aget-framework/aget/blob/main/CHANGELOG.md)

## Questions

Open an issue on [`aget-framework/aget`](https://github.com/aget-framework/aget/issues).

## License

By contributing, you agree that your contributions are licensed under the
[Apache License 2.0](https://github.com/aget-framework/aget/blob/main/LICENSE),
the same license that covers this project.
