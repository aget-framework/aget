# AGET Security Specification

**Version**: 1.2.0
**Status**: Active
**Category**: Technical (Security)
**Format Version**: 1.2
**Created**: 2026-01-04
**Updated**: 2026-12-21
**Author**: aget-framework
**Location**: `aget/specs/AGET_SECURITY_SPEC.md`
**Change Origin**: prior internal authoring plan Gate 2.6
**Related Specs**: AGET_LICENSE_SPEC, AGET_TEMPLATE_SPEC

---

## Abstract

This specification defines security requirements for the AGET framework, including content security, secrets management, pre-publication review, and public/private boundary management.

## Motivation

Security challenges observed in practice:

1. **Private content leakage**: Risk of publishing sensitive information (L430)
2. **Secrets in configs**: API keys or credentials in committed files
3. **No pre-publication review**: Content published without sanitization
4. **Audit gap**: No tracking of what was published when

L430 (Content Security for Public Repos) revealed these gaps.

## Scope

**Applies to**: All AGET repositories, especially public aget-framework repos.

**Defines**:
- Content security requirements
- Secrets management
- Pre-publication review process
- Public/private boundary

**Does not cover**:
- License compliance (see AGET_LICENSE_SPEC)
- Authentication/authorization (out of scope for config framework)

---

## Requirements

### CAP-SEC-001: Content Security (L430)

**SHALL** requirements for content security:

| ID | Requirement | Rationale |
|----|-------------|-----------|
| CAP-SEC-001-01 | Public repos SHALL NOT contain PII | Privacy |
| CAP-SEC-001-02 | Public repos SHALL NOT contain secrets | Security |
| CAP-SEC-001-03 | Public repos SHALL NOT contain internal paths | Exposure |
| CAP-SEC-001-04 | L-docs for public repos SHALL be sanitized | Privacy |

**Content Categories:**

| Category | Public OK | Examples |
|----------|-----------|----------|
| Framework patterns | ✅ | Specs, templates, validators |
| Session learnings (sanitized) | ✅ | L-docs without PII |
| Internal agent names | ❌ | private-*-AGET |
| File paths with usernames | ❌ | /Users/username/ |
| API keys, tokens | ❌ | Any credential |
| Client names, projects | ❌ | Work-related content |

### CAP-SEC-002: Secrets Management

**SHALL** requirements for secrets:

| ID | Requirement | Rationale |
|----|-------------|-----------|
| CAP-SEC-002-01 | .gitignore SHALL exclude credential files | Prevention |
| CAP-SEC-002-02 | .env files SHALL NOT be committed | Standard practice |
| CAP-SEC-002-03 | GitHub secrets SHALL be used for CI | Security |
| CAP-SEC-002-04 | Credential patterns SHALL be documented | Awareness |

**Credential File Patterns (for .gitignore):**

```gitignore
# Credentials and secrets
.env
.env.*
*.pem
*.key
credentials.json
secrets.yaml
*_SECRET*
*_TOKEN*
```

### CAP-SEC-003: Pre-Publication Review

**SHALL** requirements for publication review:

| ID | Requirement | Rationale |
|----|-------------|-----------|
| CAP-SEC-003-01 | Content SHALL be reviewed before public push | Prevention |
| CAP-SEC-003-02 | Review SHALL check for PII | Privacy |
| CAP-SEC-003-03 | Review SHALL check for internal references | Exposure |
| CAP-SEC-003-04 | Large commits SHALL have explicit sign-off | Accountability |

**Pre-Publication Checklist:**

```markdown
## Pre-Publication Review

- [ ] No PII (names, emails, usernames)
- [ ] No secrets (API keys, tokens, passwords)
- [ ] No internal paths (/Users/*, /home/*)
- [ ] No internal agent names (private-*-AGET)
- [ ] No client/project references
- [ ] L-docs sanitized (abstract learnings only)
```

### CAP-SEC-004: Public/Private Boundary

**SHALL** requirements for boundary management:

| ID | Requirement | Rationale |
|----|-------------|-----------|
| CAP-SEC-004-01 | Private repos SHALL be clearly marked | Awareness |
| CAP-SEC-004-02 | Public repos SHALL NOT reference private repos | Exposure |
| CAP-SEC-004-03 | Migration from private to public SHALL require review | Safety |

**Boundary Pattern:**

```
private-*-AGET (private)
    │
    ↓ sanitize + review
    │
aget-framework/* (public)
```

**Private Indicators:**

```yaml
# In private repos
private: true
visibility: internal

# In manifest.yaml
repo_visibility: private
```

### CAP-SEC-005: Audit Logging

**SHOULD** requirements for audit:

| ID | Requirement | Rationale |
|----|-------------|-----------|
| CAP-SEC-005-01 | Releases SHOULD record what was published | Accountability |
| CAP-SEC-005-02 | Publication dates SHOULD be tracked | Audit trail |
| CAP-SEC-005-03 | Reviewers SHOULD be recorded | Accountability |

---

## Sanitization Patterns

### L-doc Sanitization

**Before (private):**

```markdown
# L430: Content Security for Public Repos

During work with ClientX on the widget feature, we discovered
that /Users/johndoe/projects/clientx-api/... contained exposed
credentials in config.json.
```

**After (public):**

```markdown
# L430: Content Security for Public Repos

During framework development, we discovered that configuration
files may inadvertently contain credentials that should not be
committed to version control.
```

### Path Sanitization

```python
# Replace user-specific paths
path = path.replace("/Users/username/", "/path/to/")
path = path.replace("/home/username/", "/path/to/")

# Replace internal references
text = text.replace("private-supervisor-AGET", "supervisor-agent")
```

### CAP-SEC-007: Knowledge-Tier Isolation (L805, #874)

**Status**: v0.1 (contract spec; hook enforcement deferred to a future cycle)

**SHALL** requirements for knowledge-tier read isolation:

| ID | Requirement | Rationale |
|----|-------------|-----------|
| CAP-SEC-007-01 | Framework SHALL define a four-tier trust model for input sources | T0 (principal direct) → T1 (team internal) → T2 (cross-team shared) → T3 (external untrusted); maps to Bell-LaPadula "no read up" — higher-tier (more-restrictive) sessions cannot read lower-tier (more-confidential) paths |
| CAP-SEC-007-02 | Framework SHALL provide `.agetignore` as the path-filter contract | Per-tier sections (`[T0]`..`[T3]`); gitignore-style patterns; additive blocking (T_n blocks include all T<n blocks); unmatched paths default-allowed at T0 |
| CAP-SEC-007-03 | Input source SHALL determine active tier (NOT agent-chosen) | Mandatory Access Control principle: trust tier is assigned by input classifier, not selected by agent. Public Slack channel → T3; principal direct conversation → T0 |
| CAP-SEC-007-04 | Hook (read-time path-filter) SHALL consume `.agetignore` to enforce isolation at read | Future enforcement (out of v3.16 scope); contract is the spec layer |

**Trust Tier Reference**:

| Tier | Trust Level | Input Source Examples | Readable Scope |
|------|-------------|----------------------|----------------|
| T0 | Confidential (Principal) | Direct conversation typed by principal | Full KB |
| T1 | Internal (Team) | Meeting transcripts, 1:1 pastes from team | KB minus personal |
| T2 | Shared (Cross-team) | Cross-team Slack channels, Linear issues | Public-facing knowledge only |
| T3 | External (Untrusted) | Public channels, external API webhooks, cron polls | Task-specific context only |

**Theoretical basis**: Least Privilege (Saltzer & Schroeder 1975), Bell-LaPadula (1973), Mandatory Access Control, Defense in Depth. See L805 for full grounding.

**Why not just sandbox**: Code-execution sandboxes (E2B, K8s, gVisor, Claude Code's built-in sandbox) address `can the agent run arbitrary commands?` — they do NOT prevent the agent from reading confidential files into its context window and exfiltrating via response. Knowledge-tier isolation addresses information-access isolation, orthogonal to execution sandboxing. AGET needs both.

**v3.16 deliverable**: `.agetignore` skeleton at `aget/.agetignore` (contract template; agent operators copy + customize). Hook enforcement is a future-cycle deliverable.

---

### CAP-SEC-006: EARS System-Level Requirements

| ID | Pattern | Statement |
|----|---------|-----------|
| CAP-SEC-006-01 | ubiquitous | The SYSTEM shall scan all public-facing content for private agent names and internal paths before publication. |
| CAP-SEC-006-02 | event-driven | WHEN a file is staged for commit to a public repository, THEN the SYSTEM shall validate it against CAP-SEC-001 content security rules. |
| CAP-SEC-006-03 | prohibited | The SYSTEM shall NOT include files matching `.env`, `credentials.*`, or `*_SECRET*` patterns in public commits. |

---

### CAP-SEC-009: Non-Security Digests Are Marked

| ID | Pattern | Statement |
|----|---------|-----------|
| CAP-SEC-009-01 | prohibited | A framework script SHALL NOT call `hashlib.md5` or `hashlib.sha1` for a content fingerprint without `usedforsecurity=False`. |
| CAP-SEC-009-02 | ubiquitous | The mark SHALL leave the digest value unchanged, so stored and compared fingerprints stay valid. |

**Why**: a security scanner (Bandit rule B324) reports an unmarked weak digest as a high-severity finding, so a script that uses MD5 only to group identical files can fail an adopter's own security check. The mark states the intent to the reader and to the scanner. It does not make the digest fit for a security use: a security digest uses SHA-256 or stronger.

**Assumption**: `usedforsecurity` needs Python 3.9 or later; the framework requires 3.10.

CAP-SEC-008 is left unused here because the number already names a permission rule in an earlier lesson record.

---

## Enforcement

| Requirement | Validator | Status |
|-------------|-----------|--------|
| CAP-SEC-001-* | validate_public_content.py | Planned |
| CAP-SEC-002-* | .gitignore review | Manual |
| CAP-SEC-003-* | PR review checklist | Manual |
| CAP-SEC-004-* | Manual review | Manual |

---

## Anti-Patterns

### Anti-Pattern 1: Unsanitized L-doc

```markdown
❌ ANTI-PATTERN: Personal info in public L-doc

During my (John Doe, john@company.com) work on ClientX...
```

### Anti-Pattern 2: Internal Paths

```markdown
❌ ANTI-PATTERN: User paths in examples

```bash
cd $AGET_FRAMEWORK_DIR/aget
```
```

```markdown
✅ CORRECT: Generic paths

```bash
cd /path/to/aget-framework/aget
```
```

---

## Authority Model

```yaml
authority:
  applies_to: "security_operations"

  governed_by:
    spec: "AGET_SECURITY_SPEC"
    owner: "aget-framework"

  agent_authority:
    can_autonomously:
      - "Scan content for PII, secrets, and internal paths before publication"
      - "Apply sanitization patterns to L-docs and paths"
      - "Validate .gitignore excludes credential file patterns"
      - "Enforce public/private boundary markings"
      - "Block commits containing detected secrets or PII"
    requires_approval:
      - action: "Publish content to public repositories"
        approver: "principal"
      - action: "Migrate content from private to public repos"
        approver: "principal"
      - action: "Change credential pattern definitions"
        approver: "aget-framework maintainer"
      - action: "Grant exceptions to pre-publication review"
        approver: "principal"

  conformance:
    validator: "spec_readiness_validator.py"
    method: "automated"
```

---

## Vocabulary

Domain terms for the Security specification:

```yaml
vocabulary:
  meta:
    domain: "security"
    version: "1.0.0"
    inherits: "aget_core"

  terms:
    Content_Security:
      skos:definition: "Set of requirements ensuring public repositories do not contain personally identifiable information, secrets, or internal references"
      skos:related: ["L430"]
    Secrets_Management:
      skos:definition: "Practices and rules for preventing credentials, API keys, tokens, and other sensitive data from being committed to repositories"
    Pre_Publication_Review:
      skos:definition: "Mandatory review process applied before content is pushed to a public repository, checking for PII, secrets, and internal references"
    Public_Private_Boundary:
      skos:definition: "The security perimeter separating private agent repositories (private-*-AGET) from public aget-framework repositories, requiring sanitization for content crossing it"
    Sanitization:
      skos:definition: "Process of removing or abstracting personally identifiable information, internal paths, and private agent names from content before public publication"
    Credential_Pattern:
      skos:definition: "File name or content pattern indicating potential secrets, including .env, *.pem, *.key, credentials.json, and secrets.yaml"
    Audit_Trail:
      skos:definition: "Record of what was published, when it was published, and who reviewed it, providing accountability for public content"
    PII:
      skos:definition: "Personally Identifiable Information including names, email addresses, usernames, and user-specific file paths"
      skos:altLabel: "Personally_Identifiable_Information"
```

---

## Verification Tests

| V-test ID | Requirement | Method | Description |
|-----------|-------------|--------|-------------|
| V-SEC-001 | CAP-SEC-001 | automated | Verify public repos do not contain PII, secrets, or internal paths by scanning for known private patterns |
| V-SEC-002 | CAP-SEC-002 | automated | Verify .gitignore excludes credential file patterns (.env, *.pem, *.key, credentials.json, secrets.yaml) |
| V-SEC-003 | CAP-SEC-003 | manual | Verify pre-publication review checklist is completed before public pushes (PII, secrets, internal paths, agent names) |
| V-SEC-004 | CAP-SEC-004 | automated | Verify public repos do not reference private repos (private-*-AGET, gmelli/*) |
| V-SEC-005 | CAP-SEC-005 | inspection | Verify releases record what was published with publication dates and reviewer |
| V-SEC-006 | CAP-SEC-006 | automated | Verify system scans public-facing content for private agent names and internal paths before publication |
| V-SEC-007 | CAP-SEC-002 | automated | Verify .env files are not committed to any repository |
| V-SEC-008 | CAP-SEC-001 | automated | Verify L-docs in public repos are sanitized (no PII, no user-specific paths) |
| V-SEC-009 | CAP-SEC-009 | automated | `tests/test_*_weak_hash_b324.py`: no unmarked weak digest call in the named scripts, and the fingerprint equals the known digest of the same bytes |

### Validation Commands

```bash
# Scan for private patterns in public repo (V-SEC-001, V-SEC-004)
grep -rE "private-\w+-[aA][gG][eE][tT]|gmelli/|/Users/\w+/" aget/ --include="*.md" && echo "FAIL: private content found" || echo "PASS: no private content"

# Verify .gitignore excludes credential patterns (V-SEC-002)
for pattern in ".env" "*.pem" "*.key" "credentials.json"; do
  grep -q "$pattern" .gitignore && echo "PASS: $pattern excluded" || echo "FAIL: $pattern not excluded"
done

# Verify no .env files committed (V-SEC-007)
git ls-files | grep -E "\.env$|\.env\." && echo "FAIL: .env files committed" || echo "PASS: no .env files"
```

---

## References

- L430: Content Security for Public Repos
- AGET_LICENSE_SPEC.md
- GitHub Security Best Practices

---

## Changelog

### v1.2.0 (2026-12-21)

- Added CAP-SEC-009: Non-Security Digests Are Marked (2 requirements), with V-SEC-009

### v1.0.1 (2026-03-17)

- Added CAP-SEC-006: EARS System-Level Requirements (L682 L0→L1 uplift)
- 3 requirements with SYSTEM subject, ubiquitous/event-driven/prohibited patterns

### v1.0.0 (2026-01-04)

- Initial specification
- Content security requirements (L430)
- Secrets management
- Pre-publication review process
- Public/private boundary

---

*AGET_SECURITY_SPEC.md — Security standards for AGET framework*
