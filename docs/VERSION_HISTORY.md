# AGET Framework Version History

This document records selected AGET Framework releases and historical repository coverage. It is not an exhaustive cross-repository census; coverage gaps are called out below. Consult [CHANGELOG.md](../CHANGELOG.md) and the linked GitHub Releases for additional release records.

**Legend**:
- ✅ GitHub Release exists
- ❌ No GitHub Release (gap)
- ⚠️ Partial (some repos only)
- 🔄 Retroactive (created after work completed)

---

## Current Version

**v3.41.1** (2026-12-29) — Patch; verify publication via the annotated tag and GitHub Release object

So that the next session names the work you left open, wind down asks for it under `## Pending Work`, and wake-up shows it and lists the open goals. After finishing a listed step, wind down again, or the next wake-up may still list it.

**v3.41.0** (2026-12-28) — Minor; verify publication via the annotated tag and GitHub Release object

You can close a session with `/aget-close-session --time-box M --retro --observations`, each option with one written meaning. The migration kit's launch plan no longer loses the names of files reached through another file.

**v3.40.2** (2026-12-24) — Patch; verify publication via the annotated tag and GitHub Release object

Wind-down and sign-off in six templates commit only the files added with `git add`; up to v3.40.1 both committed every file that Git does not ignore, and sign-off sent them. Faults by which the clean-up, installer, organizer, migration and generator scripts deleted or wrote over a person's files are repaired; `release-notes/v3.40.2.md` names the cases that remain.

**v3.40.1** (2026-12-23) — Patch; verify publication via the annotated tag and GitHub Release object

Two fixes: the supervisor and spec-engineer templates' README identity step shows the domain their own tests accept; an upgrade no longer adds three session patterns and a compatibility checker that the release does not list to a member that lacks them. See `release-notes/v3.40.1.md`.

**v3.40.0** (2026-12-22) — Release record; verify publication via the annotated tag and GitHub Release object

Hardening: an upgrade runs the release's own tests in each member and shows the security scan the member declares; the templates' MD5 file fingerprints are marked as non-security; supervisors get a weekly friction page with a line for the principal's choice; contributors sign off their commits. See `release-notes/v3.40.0.md`.

**v3.39.1** (2026-12-18) — Patch; verify publication via the annotated tag and GitHub Release object

Four bug fixes (a security-scan flag on the friction review, a retry that reported success without a recovery mark, a same-minute session-record overwrite, an MD5 fingerprint flag in `fleet_scope.py`). No new capability.

**v3.39.0** (2026-12-07) — Release record; verify publication via the annotated tag and GitHub Release object

Local friction capture and ranked review: a marked friction report is recorded in the member's own repository under a durable capture ID, sorted by its owner, and read by the fleet's supervisor as a ranked review that names every member it could not read; all 13 templates wire the capture hook, and the core and all 13 templates ship the sorting skill. See `release-notes/v3.39.0.md`.

**v3.38.0** (2026-11-30) — Release record; verify publication via the annotated tag and GitHub Release object

Wind-down adoption and migration checks: canonical wind-down absorbs the delivered verified denominator, skipped-check count and pending-work Markdown; the migration kit recognizes an exact delivered version of a file before it classifies a member's lines; the tag was cut only after a producer copy proof on real copies of the starting states. See `release-notes/v3.38.0.md`. This entry was added on main after the tag (the tagged tree lacks it; see `handoffs/CORRECTIONS_v3.38.0.md` row 1). This entry does not establish publication or receiver acceptance.

**v3.37.1** (2026-11-04) — Release record; verify publication via the annotated tag and GitHub Release object

Patch on v3.37.0: the migration kit's release-age default is 0, the ruled value, so a supervisor with no policy file can adopt a release on the day it is published. See `release-notes/v3.37.1.md`. This entry does not establish publication or receiver acceptance.

**v3.37.0** (2026-10-17) — Release record; verify publication via the annotated tag and GitHub Release object

Receiver migration fixes (inherited git location, scope versus launch authority, runtime body skips and protected-file staging), the receiver adoption kit, the Ubuntu 24.04 runner pin and action majors, complete template payload cache gates, and distinct wind-down health timeout reporting. See `release-notes/v3.37.0.md` for upgrade steps and limitations, including the shipped permanent, append-only `data/scope_archive.jsonl` beside the ledgers. Seed each earlier ledger with scope history AND the active ledger before any launch. The gate checks ledger anchors (row count and rolling hash); fixed-form retirement archives the full entry before removal. Commit ledgers and archive together: they are one trust domain, and consistent edits of both or rollback of the whole data folder can remove evidence. This entry does not establish publication or receiver acceptance.

**v3.36.0** (2026-10-10 candidate) — Release candidate; publication unverified

A migration kit for supervisors: the tools and the batch procedure a supervisor runs to migrate its fleet, with typed authority for each act and permission rules that last one session; the kit is not a template payload. The grounded-term display form already shipped in the previous release, v3.35.1.

**v3.35.1** (published 2026-10-04 UTC) — Published

Weekly-train patch: the public decision log and refreshed requirements, the grounded term display form (vocabulary specification v1.18.0, CAP-VOC-006), the `study_topic` zero-result fix, the Antigravity CLI re-measure, a partial referent-registry fix, the 3.35.0 corrections record, and the Apache 2.0 licence file in six templates. See `release-notes/v3.35.1.md`. The v3.35.1 GitHub Release was published on 2026-10-04 UTC. Publication does not establish downstream deployment or receiver acceptance.

**v3.35.0** (2026-09-26 candidate; published 2026-09-25) — Published

Receiver correctness: proposed actions say what they move and the deferral scan reads what is on disk; the strict close gate runs in Agets created from templates; CI host independence is specified (advisory). The [v3.35.0 GitHub Release](https://github.com/aget-framework/aget/releases/tag/v3.35.0) was published on 2026-09-25. Publication does not establish downstream deployment or receiver acceptance.

**v3.34.0** (2026-09-13 candidate; published 2026-09-14) — Published

Evidence-bound capability checks and receiver verification. The original candidate and its disclosed regression-coverage limitations are preserved through one independently accepted repair successor. See `release-notes/v3.34.0.md` for the selected outcomes, acceptance scope and remaining deployment obligations. The [v3.34.0 GitHub Release](https://github.com/aget-framework/aget/releases/tag/v3.34.0) was published on 2026-09-14. Publication does not establish downstream deployment or receiver acceptance.

**v3.33.1** (2026-08-30) - Receiver-visible integrity

Core `aget/` at v3.33.1: forward patch for the v3.33 release train. It restores the required
external-fleet handoff context, prepares a governed document-template correction, advances all thirteen
template identities coherently, and prepares the post-publication homepage update. That homepage update
becomes current only after the v3.33.1 Release objects are verified. The immutable v3.33.0 payloads remain
unchanged. See `release-notes/v3.33.1.md`.

**v3.33.0** (2026-08-30) - Make the Next Migration Cost Less

Core `aget/` at v3.33.0: fourteen tags and Releases were published, but post-release validation held on
a missing external-fleet handoff section, document-template governance drift, and a stale organization
homepage. The payload remains immutable and is superseded for new receiver upgrades by v3.33.1.

**v3.31.1** (2026-08-18) - Receiver-Safe Close Gates

Core `aget/` at v3.31.1: patch correction packaging the complete close-gate lifecycle, a receiver-shaped
oracle, transactional mutation, channel-equivalent decisions, and public-only migration instructions.
The immutable tag and GitHub Release are the distribution point; downstream receipt and adoption remain
separate predicates. See `release-notes/v3.31.1.md`.

**v3.31.0** (2026-08-16) - Ship What Was Already Built

Core `aget/` at v3.31.0: ✅ GitHub Release, superseded for close-gate migration use by v3.31.1 because the
later public-main correction was not contained in the v3.31.0 tag.

**v3.30.0** (2026-08-09) - Portable Skills, Continuous Cadence

Core `aget/` at v3.30.0: release candidate. A bounded, digest-addressed Agent Skills package adds an
executable conformance check, documented manual cross-client use, and an explicit non-portable-enforcement
boundary. See `release-notes/v3.30.0.md`.

**v3.29.0** (2026-08-01) - Repair release truth and reduce principal decision work

Core `aget/` at v3.29.0: ✅ (GitHub Release live; tag at 14/14 origins). Release truth now keeps producer, distribution point, received state, and downstream behavior independent; the principal release decision is available in one governed view; Codex-native discovery exposes wake-up, study-topic, and save-state with explicit recovery. See `release-notes/v3.29.0.md`.

**v3.28.0** (2026-07-26) - Make the gates fire

Core `aget/` at v3.28.0: ✅ (GitHub Release live; tag at 14/14 origins). Release gating moved toward execution-time enforcement, independent quality evidence, and append-only control-firing receipts. See `release-notes/v3.28.0.md` and its corrections surface for post-tag payload disclosures.

**v3.27.0** (2026-07-18) - Finish & Verify

Core `aget/` at v3.27.0: ✅ (GitHub Release live; tag at 14/14 origins). Theme: the portfolio learns to FINISH (EC tick-state signal, Achieve-only capability share, ID injectivity) and the release learns to VERIFY it runs (Rung-4 behavioral verification, 3-axis coherence, corrections single-surface). See `release-notes/v3.27.0.md`.

**v3.26.0** (2026-07-11) - Signals & Contracts

Core `aget/` at v3.26.0: ✅ (GitHub Release live; tag at 14/14 origins — canonical + 13/13 templates; SUP pilot confirmed same-day, fleet 31/31 within the week). Theme: the release hears its consumers (signals) and hardens what it promises them (contracts). First STANDING Phase 7.9 consumer-sweep week executed (6 source-verified dispositions). See `release-notes/v3.26.0.md`.

**v3.25.0** (2026-07-04) - Grounded Entities & Trusted Releases

Core `aget/` at v3.25.0: ✅ (GitHub Release live; 13/13 templates pushed + TAGGED v3.25.0, received-state verified — first tagged template release since v3.9). Capability: ENTITY_DIMENSION spec + validator, FRICTION_SPEC v1.0.0, aget-ask v1.0.0. Integrity: computed DoD close-guard, reliance self-attestation. Conformance model: reliance-only (D-1).

**v3.24.0** (2026-06-27) - Reliance & Boundaries

Core `aget/` at v3.24.0: ✅ (GitHub Release live). Reliance feature (schema + validator) has fanned out to 13/13 templates; template version-coherence + full-payload conformance pending (EC-5, 2026-06-27).

> ⚠️ This timeline below is backfilled only through v3.9.0; v3.10.0–v3.23.1 entries are owed (VERSION_HISTORY currency gap, tracked separately). The authoritative per-release record is `CHANGELOG.md`.

---

## Version Timeline

### v3.33.1 (2026-08-30) — prepared candidate

**Theme**: Receiver-visible integrity — forward-only repair of the v3.33.0 post-release HOLD, with one
core correction, thirteen coherent template packages, and a current organization homepage.

### v3.33.0 (2026-08-30) ✅

**Theme**: Make the Next Migration Cost Less — shipped the bounded v3.33.0 payload, then remained held
on three post-release integrity predicates that require the v3.33.1 correction.

### v3.31.1 (2026-08-18)

**Theme**: Receiver-Safe Close Gates — complete executable packaging, portable defaults, transactional
mutation, channel-equivalent verdicts, and receiver-shaped public verification.

### v3.31.0 (2026-08-16) ✅

**Theme**: Ship What Was Already Built — verification-instrument promotion. Superseded by v3.31.1 for
the close-gate correction dependency.

### v3.30.0 (2026-08-09)

**Theme**: Portable Skills, Continuous Cadence — a bounded Agent Skills package, digest and conformance
contract, documented manual cross-client path, and explicit enforcement boundary.

### v3.29.0 (2026-08-01) ✅

**Theme**: Repair release truth and reduce principal decision work — four independent distribution predicates, a one-view release decision, supported Claude Code/Codex CLI control evidence, truthful purpose-weighted study, and Codex-native operating support.

### v3.28.0 (2026-07-26) ✅

**Theme**: Make the gates fire — execution-time release controls, independent-score checks, firing receipts, triage-freshness signals, and an enforced traceability ratchet; post-tag corrections remain disclosed in the canonical corrections surface.

### v3.27.0 (2026-07-18) ✅

**Theme**: Finish & Verify — Rung-4 behavioral migration verification + honest portfolio-completion signals. Shipped 7 days ahead of point, same-day as its own scope-lock.

### v3.26.0 (2026-07-11) ✅

**Theme**: Signals & Contracts — consumer-signal intake (Phase 7.9 STANDING sweep-week, first execution) + contract hardening (computed DoD close recompute, tag-payload coherence gate, received-state V-tests). Shipped 7 days ahead of the calendar point under ship-when-ready.

### v3.25.0 (2026-07-04) ✅

**Theme**: Grounded Entities & Trusted Releases — ENTITY_DIMENSION spec + validator, FRICTION_SPEC v1.0.0, aget-ask v1.0.0, computed-DoD close guard, reliance self-attestation. First tagged template release since v3.9 (13/13).

### v3.24.0 (2026-06-27) ✅

**Theme**: Reliance & Boundaries — R-BND-001 boundary/reliance requirements + a release-pinned, checkable skill-reliance manifest framework feature (schema + validator) + AGET_HOST_RUNTIME_SPEC v1.0.0 (host-filesystem layout standard). Theme advanced-not-completed; friction-handling triage staged to a following cycle.

### v3.9.0 (2026-03-15) ✅

**Theme**: Governance Enforcement — release readiness, version management, process standardization

**Status**: Complete release (all repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ✅ | Core framework + SOP release process v1.28 + GOVERNANCE_PRINCIPLES |
| template-advisor-aget | ✅ | Version bump + CHANGELOG |
| template-analyst-aget | ✅ | Version bump + CHANGELOG |
| template-architect-aget | ✅ | Version bump + CHANGELOG |
| template-consultant-aget | ✅ | Version bump + CHANGELOG |
| template-developer-aget | ✅ | Version bump + CHANGELOG |
| template-executive-aget | ✅ | Version bump + CHANGELOG |
| template-operator-aget | ✅ | Version bump + CHANGELOG |
| template-researcher-aget | ✅ | Version bump + CHANGELOG |
| template-reviewer-aget | ✅ | Version bump + CHANGELOG |
| template-spec-engineer-aget | ✅ | Version bump + CHANGELOG |
| template-supervisor-aget | ✅ | Version bump + CHANGELOG |
| template-worker-aget | ✅ | Version bump + CHANGELOG |

**Key Features**:
- SOP release process v1.28 with Phase -1 (readiness assessment) and Phase 0.85 (scope lock)
- GOVERNANCE_PRINCIPLES.md published (meta-principles for governance rules)
- PROJECT_PLAN template with Gate 0 (due diligence)
- version_bump.py v1.5 covering 5 artifact types (version.json, README.md, AGENTS.md, codemeta.json, CITATION.cff)
- 135+ contract tests passing
- /aget-create-project principles enforcement (ADR-008 Advisory → Strict for MP-1/MP-5)

**See**: CHANGELOG.md for detailed changes

---

### v3.8.0 (2026-03-08) ✅

**Theme**: Governance Maturation — principle codification, deliverable conformance

**Status**: Complete release (all repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ✅ | Core framework + governance principles + conformance tooling |
| template-advisor-aget | ✅ | Version bump + CHANGELOG |
| template-analyst-aget | ✅ | Version bump + CHANGELOG |
| template-architect-aget | ✅ | Version bump + CHANGELOG |
| template-consultant-aget | ✅ | Version bump + CHANGELOG |
| template-developer-aget | ✅ | Version bump + CHANGELOG |
| template-executive-aget | ✅ | Version bump + CHANGELOG |
| template-operator-aget | ✅ | Version bump + CHANGELOG |
| template-researcher-aget | ✅ | Version bump + CHANGELOG |
| template-reviewer-aget | ✅ | Version bump + CHANGELOG |
| template-spec-engineer-aget | ✅ | Version bump + CHANGELOG |
| template-supervisor-aget | ✅ | Version bump + CHANGELOG |
| template-worker-aget | ✅ | Version bump + CHANGELOG |

**Key Features**:
- Meta-principles codification (GOVERNANCE_PRINCIPLES.md draft)
- Deliverable conformance tooling and gap analysis
- Loading Dock anti-pattern defense (L656 — deployment verification before next-cycle planning)
- Homepage quality rubric (L657 — 5 dimensions, L0-L3)
- wake_up.py v2.0.0 rolled out to all 12 templates
- DEPLOYMENT_SPEC reconciliation (6 divergences resolved)
- post_release_validation.py check 15 (template content verification)

**See**: CHANGELOG.md for detailed changes

---

### v3.7.0 (2026-03-01) ✅

**Theme**: Quality Reconciliation — content integrity, SOP lifecycle, positioning reframe

**Status**: Complete release (all repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ✅ | Core framework + content integrity + SOP lifecycle |
| template-advisor-aget | ✅ | Version bump + CHANGELOG |
| template-analyst-aget | ✅ | Version bump + CHANGELOG |
| template-architect-aget | ✅ | Version bump + CHANGELOG |
| template-consultant-aget | ✅ | Version bump + CHANGELOG |
| template-developer-aget | ✅ | Version bump + CHANGELOG |
| template-executive-aget | ✅ | Version bump + CHANGELOG |
| template-operator-aget | ✅ | Version bump + CHANGELOG |
| template-researcher-aget | ✅ | Version bump + CHANGELOG |
| template-reviewer-aget | ✅ | Version bump + CHANGELOG |
| template-spec-engineer-aget | ✅ | Version bump + CHANGELOG |
| template-supervisor-aget | ✅ | Version bump + CHANGELOG |
| template-worker-aget | ✅ | Version bump + CHANGELOG |

**Key Features**:
- Content integrity remediation (claim-vs-reality drift)
- SOP lifecycle governance improvements
- Positioning reframe (AGET as governance framework, not autonomous agent platform)
- Release observability enhancements

**See**: CHANGELOG.md for detailed changes

---

### v3.6.0 (2026-02-21) ✅

**Theme**: Infrastructure Maturation — observability, content integrity, ontology

**Status**: Complete release (all repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ✅ | Core framework + 5 observability scripts + 4 validators |
| template-advisor-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-analyst-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-architect-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-consultant-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-developer-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-executive-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-operator-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-researcher-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-reviewer-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-spec-engineer-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-supervisor-aget | ✅ | aget-studyup + platform claims + study_up.py |
| template-worker-aget | ✅ | aget-studyup + platform claims + study_up.py |

**Key Features**:
- Release observability tooling (L605): validation_logger, run_gate, release_snapshot, propagation_audit, health_logger
- Content integrity remediation (L607, L608): 6 dimensions of claim-vs-reality drift fixed
- Canonical scripts v2.0.0 (CSE-001): C3+C1 architecture (config-driven + hook-based extensions)
- Universal skill: aget-studyup (14th universal, all 12 templates)
- Vocabulary precision: 4 compliance behavioral terms (VOCABULARY_SPEC v1.16.0)
- Platform claims: Claude Code, Codex CLI, Gemini CLI (Cursor/Aider → Experimental)
- DEPLOYMENT_SPEC_v3.6.0.yaml for fleet deployment
- Conformance tool v1.3.0 with v3.6.0 support

**See**: CHANGELOG.md for detailed changes

---

### v3.5.0 (2026-02-14) ✅

**Theme**: Archetype Customization + Issue Governance

**Status**: Complete release (all repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ✅ | Core framework + 26 archetype skills + issue governance |
| template-advisor-aget | ✅ | 2 archetype skills + ontology |
| template-analyst-aget | ✅ | 2 archetype skills + ontology |
| template-architect-aget | ✅ | 2 archetype skills + ontology |
| template-consultant-aget | ✅ | 2 archetype skills + ontology |
| template-developer-aget | ✅ | 3 archetype skills + ontology |
| template-executive-aget | ✅ | 2 archetype skills + ontology |
| template-operator-aget | ✅ | 2 archetype skills + ontology |
| template-researcher-aget | ✅ | 2 archetype skills + ontology |
| template-reviewer-aget | ✅ | 2 archetype skills + ontology |
| template-spec-engineer-aget | ✅ | 2 archetype skills + ontology |
| template-supervisor-aget | ✅ | 3 archetype skills + ontology |
| template-worker-aget | ✅ | 2 archetype skills + ontology |

**Key Features**:
- 26 archetype-specific skills across 12 archetypes
- aget-file-issue universal skill (L520 compliance)
- Archetype ontologies (ONTOLOGY_{archetype}.yaml) in SKOS+EARS format
- Skills specification infrastructure (INDEX.md, SKILL_VOCABULARY.md, ONTOLOGY_skills.yaml)
- DEPLOYMENT_SPEC_v3.5.0.yaml

**See**: CHANGELOG.md for detailed changes

---

### v3.4.0 (2026-01-18) ✅

**Theme**: Session Skills Maturity + Governance Formalization

**Status**: Complete release (all repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ✅ | Core framework + session enhancements |
| template-advisor-aget | ✅ | Session protocol updates |
| template-analyst-aget | ✅ | Session protocol updates |
| template-architect-aget | ✅ | Session protocol updates |
| template-consultant-aget | ✅ | Session protocol updates |
| template-developer-aget | ✅ | Session protocol updates |
| template-executive-aget | ✅ | Session protocol updates |
| template-operator-aget | ✅ | Session protocol updates |
| template-researcher-aget | ✅ | Session protocol updates |
| template-reviewer-aget | ✅ | Session protocol updates |
| template-spec-engineer-aget | ✅ | Session protocol updates |
| template-supervisor-aget | ✅ | Session protocol updates |
| template-worker-aget | ✅ | Session protocol updates |

**Key Features**:
- Re-entrancy guard for wind_down (CAP-SESSION-010)
- Calendar awareness in wake_up (CAP-SESSION-011)
- Cross-CLI validation (Claude Code, Codex CLI, Gemini CLI)
- Governance formalization patterns
- Self-upgrade validation (L560)

**See**: CHANGELOG.md for detailed changes

---

### v3.3.1 (2026-01-11) ✅

**Theme**: Repository Visibility Governance

**Status**: Complete release (all repos)

**Key Features**: R-REL-016/017/018 repository visibility rules

**See**: CHANGELOG.md for detailed changes

---

### v3.3.0 (2026-01-10) ✅

**Theme**: Shell Integration + Executable Knowledge Ontology

**Status**: Complete release (all repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ✅ | Core framework + shell integration |
| template-advisor-aget | ✅ | SKOS vocabulary added |
| template-analyst-aget | ✅ | SKOS vocabulary added |
| template-architect-aget | ✅ | SKOS vocabulary added |
| template-consultant-aget | ✅ | SKOS vocabulary added |
| template-developer-aget | ✅ | SKOS vocabulary added |
| template-executive-aget | ✅ | SKOS vocabulary added |
| template-operator-aget | ✅ | SKOS vocabulary added |
| template-researcher-aget | ✅ | SKOS vocabulary added |
| template-reviewer-aget | ✅ | SKOS vocabulary added |
| template-spec-engineer-aget | ✅ | SKOS vocabulary added |
| template-supervisor-aget | ✅ | SKOS vocabulary added |
| template-worker-aget | ✅ | SKOS vocabulary added |

**Key Features**:
- Shell orchestration: aget.zsh, profiles.zsh (5 CLI backends)
- SKOS-compliant template vocabularies (12 templates)
- Ontology-driven agent creation (L481, L482)
- AGET_EXECUTABLE_KNOWLEDGE_SPEC.md
- AGET_EVOLUTION_SPEC.md
- 18 new L-docs (L451-L503)
- validate_ontology_compliance.py
- generate_template_ontology.py
- SOP_point_upgrade.md (L444 conformance)
- R-REL-015: "We do not leave published templates behind"

**See**: CHANGELOG.md for detailed changes

---

### v3.0.0 - v3.2.1 (2025-12-28 to 2026-01-04)

**Versions**: v3.0.0, v3.1.0, v3.2.0, v3.2.1

**Status**: Released (see CHANGELOG.md for details)

**Note**: VERSION_HISTORY.md was not updated during v3.x releases. See CHANGELOG.md for complete v3.0.0-v3.2.1 history.

---

### v2.11.0 (2025-12-24) ✅

**Theme**: Memory Architecture + L352 Traceability + Version Migration

**Status**: Complete release (all repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ✅ | Core framework |
| template-supervisor | ✅ | Supervisor template |
| template-worker | ✅ | Worker template |
| template-advisor | ✅ | Advisor template |
| template-consultant | ✅ | Consultant template |
| template-developer | ✅ | Developer template |
| template-spec-engineer | ✅ | Spec engineer template |

**Key Features**:
- Memory Architecture (L335): 6-layer information model
- L352 Traceability Pattern: Five-tier requirement-to-test traceability
- Version Migration (R-REL-006): Manager self-updates
- 40 contract tests with full traceability
- Configurable wake-up output

**See**: [AGET_DELTA_v2.11.md](../specs/deltas/AGET_DELTA_v2.11.md)

---

### v2.10.0 (2025-12-13) 🔄

**Theme**: Capability Composition Architecture

**Status**: Complete release (retroactively created 2025-12-24)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ✅ 🔄 | Created 2025-12-24 |
| template-supervisor | ✅ 🔄 | Created 2025-12-24 |
| template-worker | ✅ 🔄 | Created 2025-12-24 |
| template-advisor | ✅ 🔄 | Created 2025-12-24 |
| template-consultant | ✅ 🔄 | Created 2025-12-24 |
| template-developer | ✅ 🔄 | Created 2025-12-24 |
| template-spec-engineer | ✅ 🔄 | Created 2025-12-24 |

**Key Features**:
- 6 agent type specifications
- Executive Advisor pattern (5W+H knowledge architecture)
- Domain Specialist pattern (structured outputs)
- L330-L332 learnings (knowledge inheritance, theoretical grounding)

**Note**: Work completed 2025-12-13. GitHub Releases created retroactively on 2025-12-24 as part of public framework governance enhancement (Gap Analysis → L358).

**See**: aget/specs/deltas/AGET_DELTA_v2.10.md (if exists)

---

### v2.9.0 (2025-12-01) ⚠️

**Theme**: Information Storage Standardization

**Status**: Partial release (4/7 repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ❌ | No release |
| template-supervisor | ❌ | No release |
| template-worker | ❌ | No release |
| template-advisor | ✅ | Released 2025-11-24 |
| template-consultant | ✅ | Released 2025-11-24 |
| template-developer | ✅ | Released 2025-11-24 |
| template-spec-engineer | ✅ | Released 2025-11-24 |

**Key Features**: Core specifications, vocabulary standards

**Known Gap**: Only advisor-family templates received GitHub Releases

---

### v2.8.0 (2025-11-08) ✅

**Theme**: Planning & Infrastructure

**Status**: Complete release (all repos)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ❌ | No release (core had no releases until v2.11.0) |
| template-supervisor | ✅ | Released 2025-11-10 |
| template-worker | ✅ | Released 2025-11-10 |
| template-advisor | ✅ | Released 2025-11-10 |
| template-consultant | ✅ | Released 2025-11-10 |
| template-developer | ✅ | Released 2025-11-10 |
| template-spec-engineer | ✅ | Released 2025-11-10 |

**Key Features**: Friction reduction, enhancement filing protocol, planning framework

---

### v2.7.0 (2025-10-13) ✅

**Theme**: Portfolio Governance

**Status**: Partial release (most templates)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ❌ | No release |
| template-supervisor | ✅ | Released 2025-10-13 |
| template-worker | ✅ | Released 2025-10-13 |
| template-advisor | ✅ | Released 2025-10-13 |
| template-consultant | ⚠️ | Uncertain |
| template-developer | ✅ | Released 2025-10-20 |
| template-spec-engineer | ⚠️ | Uncertain |

**Key Features**: Portfolio field, naming conventions, advisor personas

---

### v2.6.0 (2025-10-12) ❌

**Theme**: Size Management

**Status**: No GitHub Releases (known gap)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ❌ | Migration history exists, no tag/release |
| All templates | ❌ | No releases created |

**Known Gap**: Version documented in migration history but no releases published

---

### v2.5.0 (2025-10-06) ⚠️

**Theme**: Validation Framework

**Status**: Partial release (some templates)

| Repository | Release | Notes |
|------------|---------|-------|
| aget | ❌ | No release |
| template-worker | ✅ | Released 2025-10-04 |
| Others | ⚠️ | Uncertain/incomplete |

**Known Gap**: Incomplete release coverage

---

### v2.4.0 and Earlier

See individual repository release pages for v2.0-v2.4 history.

Most repositories have GitHub Releases for v2.1-v2.4 created during early framework development.

---

## Known Gaps Summary

### Complete Gaps (No Releases Anywhere)

- **v2.6.0**: Documented in migration history, no releases created

### Partial Gaps (Some Repos Missing)

- **v2.9.0**: Only advisor-family templates (4/7)
- **v2.7.0**: Most templates, but some uncertain
- **v2.5.0**: Incomplete coverage

### Core Repository (aget/) Historical Gap

The core framework repository (`aget/`) did NOT have GitHub Releases until v2.11.0, despite having version history documented in migration_history.

**Affected Versions**: v2.5.0, v2.6.0, v2.7.0, v2.8.0, v2.9.0
**Reason**: Private→public transition focused on making repos visible without establishing public release process
**Addressed**: v2.10.0 created retroactively (2025-12-24), v2.11.0 includes complete release process

---

## Why Gaps Exist

**Root Cause**: Private→public transition (2024-2025)

During the transition from private experimentation to public framework:
- **Internal versioning** (version.json, migration_history) was maintained ✅
- **Public releases** (GitHub Releases, tags, announcements) were inconsistent ❌

**Analysis**: See `.aget/evolution/L358_tags_vs_releases_github.md` in the framework manager agent

**Resolution**: Public framework governance established (v2.11.0+) with:
- Post-release validation (user-visible state)
- Organization homepage currency
- Complete release specifications (R-PUB-001)

---

## Going Forward (v3.9.0+)

**Commitment**: Every version increment will include:

1. ✅ Git tags (all 13 repos)
2. ✅ GitHub Releases (all 13 repos)
3. ✅ Organization homepage update
4. ✅ CHANGELOG entries
5. ✅ DEPLOYMENT_SPEC (fleet deployment target state)
6. ✅ Migration guide (if breaking)

**Validation**: Release observability tooling ensures completeness:
- `validation_logger.py` — structured pass/fail logging
- `run_gate.py` — gate execution records
- `release_snapshot.py` — pre-release state capture
- `propagation_audit.py` — cross-repo consistency
- `health_logger.py` — KB health tracking

**Transparency**: Version gaps acknowledged, not hidden

---

## How to Access Versions

### Latest Stable

Visit: https://github.com/aget-framework/aget/releases

### Specific Version

```bash
# View all releases
gh release list --repo aget-framework/aget

# Clone specific version
git clone --branch v3.9.0 https://github.com/aget-framework/aget.git

# Checkout existing clone
git checkout v3.9.0
```

### Version Compatibility

All templates share the same major.minor version:
- aget: v3.9.0
- template-*: v3.9.0

Templates at v3.x.y are compatible with aget v3.x.z (patch versions independent).

---

## Contributing

Found a version gap or inconsistency? Please file an issue:
https://github.com/aget-framework/aget/issues

We acknowledge historical gaps transparently and focus on complete releases going forward.

---

*VERSION_HISTORY.md - Selected release history for AGET Framework*
*Last Updated: 2026-11-30 (v3.38.0 release record, post-tag correction)*
*Maintained by: aget-framework*
