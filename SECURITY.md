# Security Policy

## Reporting a vulnerability

Please report security problems that are not yet public **privately**. Do not open a public issue or pull request for them.

Use GitHub's private reporting: open the **Security and quality** tab of this repository and choose
**Report a vulnerability**, or use this link:
<https://github.com/aget-framework/aget/security/advisories/new>. Private reporting needs a GitHub
account, and it is the only private channel that this policy offers. GitHub creates a private security advisory for your report and adds you as a
collaborator on it; the maintainer, who is the repository's administrator, can see it, and it is not
shown on the repository's public pages.

Include what you found, how to reproduce it, which version or commit you used, and which repository
it concerns. Use test values, not your real passwords, keys or personal files, in your report.

Please also report privately any new way in which an AGET script, skill or guide, or an instruction in a
template, could lose, overwrite or send out your files, or a password or key. A fault that the
[release notes](https://github.com/aget-framework/aget/releases) already describe counts as public and may
already have a public issue (still, put no real secrets, personal or confidential information, private logs or new security or data-loss faults in a comment on it). If you
are not sure whether a problem is already known, report it privately.

## What to expect

- This project has one maintainer. The maintainer aims to acknowledge a report within **7 days**; no
  response time is guaranteed.
- The maintainer aims to tell you whether the report is accepted as a security issue and, if a fix or
  workaround is planned, to post updates on the advisory while the work goes on. No fix date is promised.
- If your report leads to a released fix or workaround and you ask for credit, in your report or on the
  advisory before the release, the maintainer will credit you in the release notes under the name or
  handle you choose.

## Supported versions

Only the latest release receives security fixes.

## Scope

In scope: the framework in this repository and the template repositories published alongside it
(they are listed on <https://github.com/aget-framework>). Reports about any other repository of
the organization are accepted here too: use this repository's form and say which repository it concerns.

Out of scope: the command-line tools and AI services that AGET runs inside. Report problems in those to
their own vendors.
