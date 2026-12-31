# AGET Adoption Guide

**Version**: 3.31.0
**Last Updated**: 2026-08-15
**Currency note**: Part 1 (new adoption) and the component table are current as of 3.31.0. **Part 2 is the historical v3.15.0 migration** and is retained as-is — it documents breaking changes specific to that upgrade. It is NOT a 3.31.0 migration guide, and nothing in it should be read as describing an upgrade to the current version.
**Audience**: External users and fleets adopting AGET

---

## Overview

This guide covers:
1. **New Adoption** — Starting fresh with AGET v3.31.0
2. **Migration** — the historical v3.15.0 upgrade and its breaking changes (retained; not current)
3. **Fleet Adoption** — Deploying AGET across multiple agents
4. **Customization** — Extending archetypes for your domain

---

## Listen to the Introduction

New to AGET? Start with the audio introduction — a narrated walkthrough covering session rhythm, key skills, fleet creation, and the knowledge base.

- **Audio briefing**: [AGET Intro: Memory and Mission for CLI AI Agents](https://youtu.be/zLSFeT9TF8E)
- **Channel**: [@AGETFramework on YouTube](https://www.youtube.com/@AGETFramework)

---

## Part 1: New Adoption

### Quick Start

1. **Choose archetype** based on use case (see [GETTING_STARTED.md](GETTING_STARTED.md))
2. **Clone template** (the worker as the example):
   ```bash
   git clone https://github.com/aget-framework/template-worker-aget my-agent
   cd my-agent
   ```
3. **Configure identity**: in `.aget/version.json`, change `"agent_name"` to `"my-agent"` and keep every other line
4. **Run tests**, once the two packages they need are there:
   ```bash
   python3 -m venv ~/.venvs/aget
   source ~/.venvs/aget/bin/activate
   python3 -m pip install pytest pyyaml
   python3 -m pytest tests/ -v
   ```
5. **Start using** with your CLI tool (Claude Code, Codex CLI, Gemini CLI, etc.)

### What You Get

| Component | Description |
|-----------|-------------|
| `.aget/` | Agent configuration and evolution tracking |
| `ontology/` | Domain concepts for your archetype |
| `.claude/skills/` | 38 universal + archetype skills (38-44 per template at v3.31.0) |
| `tests/` | Contract tests for validation |
| `AGENTS.md` / `CLAUDE.md` | CLI tool configuration |

---

## Part 2: Migration to v3.15.0 (historical — retained, not a current-version guide)

### Breaking Changes

v3.15.0 includes two breaking changes. Read carefully before upgrading.

#### BC-001: Backward-Compatibility Shim Removed

In v3.14, `aget_`-prefix normalization introduced a shim allowing code to read new-style `aget_agent_name`, `aget_instance_type`, etc. from `version.json`. **The shim is removed in v3.15.** Code that reads `aget_`-prefixed field names now gets None/KeyError — revert to the canonical field names (`agent_name`, `instance_type`, etc.), which version.json has always used.

**Detection**: Search your scripts and patterns for usages:
```bash
grep -r "aget_agent_name\|aget_instance_type\|aget_archetype" scripts/ .aget/patterns/
```

**Fix**: Update to use canonical field names (e.g., `agent_name`, `instance_type`, `archetype`).

> **Scope clarification**: The `version.json` field names themselves are NOT renamed. Only the removed shim is affected.

#### BC-002: See Release Notes

See [releases/v3.15.0](https://github.com/aget-framework/aget/releases/tag/v3.15.0) and [docs/BREAKING_CHANGES_v3.15.md](docs/BREAKING_CHANGES_v3.15.md) for full BC-002 details.

### Migration Steps

#### Step 1: Backup

```bash
cd your-agent
git status --short
```

Commit the changes it lists first, file by file; keys and private files stay out of Git.

#### Step 2: Update Version

Edit `.aget/version.json`:

```json
{
  "aget_version": "3.15.0",
  "archetype": "{your-archetype}"
}
```

#### Step 3: Remediate BC-001 (if applicable)

Check whether any scripts use the removed shim:

```bash
grep -r "aget_agent_name\|aget_instance_type" scripts/ .aget/patterns/ || echo "No BC-001 impact"
```

#### Step 4: Verify Skills

```bash
ls .claude/skills/ | wc -l
```

Conformant templates have 32 universal skills or more. If yours has fewer, copy the missing ones from the current release of your template.

#### Step 5: Run Tests

```bash
python3 -m pytest tests/ -v
```

### Migration Verification Checklist

| Check | Command | Expected |
|-------|---------|----------|
| Version updated | `jq '.aget_version' .aget/version.json` | `"3.15.0"` |
| Archetype set | `jq '.archetype' .aget/version.json` | Your archetype |
| Ontology exists | `ls ontology/ONTOLOGY_*.yaml` | 1 file |
| BC-001 clean | `grep -r "aget_agent_name" scripts/ .aget/` | No matches |
| Tests pass | `pytest tests/ -v` | All pass |

---

## Part 3: Fleet Adoption

### Minimum Viable Fleet (MVF)

Choose the fleet size that fits your situation:

| Level | Composition | Setup Time | When to Use |
|-------|-------------|:----------:|-------------|
| **MVF-0** | 1 agent, no supervisor | ~30 min | Solo practitioner, evaluating AGET |
| **MVF-1** | 1 supervisor + 1 worker | ~1 hr | Coordinated pair, getting started |
| **MVF-2** | 1 supervisor + 2-4 workers | ~2-3 hr | Small team, mixed archetypes |
| **MVF-3** | Full fleet with registry | Half day | Production fleet, organization-wide |

**Recommendation for new users**: Start at MVF-0 or MVF-1. The supervisor template includes `aget-create-aget` for spinning up new agents on demand.

### MVF-0: Solo Agent (30 minutes)

Once, a Python environment with the two packages the checks need:

```bash
python3 -m venv ~/.venvs/aget
source ~/.venvs/aget/bin/activate
python3 -m pip install pytest pyyaml
```

In every new terminal window, run the `source` line again first.

Clone any single template:

```bash
git clone https://github.com/aget-framework/template-worker-aget my-agent
cd my-agent
```

In `.aget/version.json`, change `"agent_name"` to `"my-agent"` and keep every other line. Then test it:

```bash
python3 -m pytest tests/ -v
```

Open Claude Code (or your CLI tool) from this same window and say: "wake up".

No supervisor needed. The agent's notes stay in its folder from one session to the next.

### MVF-1: Supervisor + One Worker (1 hour)

The Python environment is the one of MVF-0 above.

One folder with the supervisor, the core, and the template for the first agent:

```bash
mkdir aget-framework
cd aget-framework
git clone https://github.com/aget-framework/template-supervisor-aget my-supervisor
git clone https://github.com/aget-framework/aget
git clone https://github.com/aget-framework/template-worker-aget
```

In `my-supervisor/.aget/version.json`, change `"agent_name"` to `"my-supervisor"` and keep every other line: the tests check them. Then test it:

```bash
cd my-supervisor
python3 -m pytest tests/ -v
```

All tests should pass.

Open your CLI agent from this same window and say "wake up". Then:

1. Tell it: `/aget-create-aget worker my-first-worker-aget`. The skill makes the agent, tests it and leads through the hand-over to the supervisor. A name ends in `-aget` or `-AGET`.
2. Ask the supervisor for a "health check".

### Fleet Structure

```
Fleet
├── my-supervisor (supervisor archetype)        ← creates and coordinates
│   ├── my-worker-1 (worker archetype)
│   ├── my-developer (developer archetype)
│   └── my-researcher (researcher archetype)
```

### Fleet Configuration

In each worker agent's `.aget/version.json`, the `managed_by` field identifies the supervisor:

```json
{
  "agent_name": "my-worker-aget",
  "instance_type": "aget",
  "archetype": "worker",
  "managed_by": "my-supervisor"
}
```

The supervisor sets `"managed_by": "none"` (top-level) or references its own parent supervisor.

### Fleet Coordination Patterns

| Pattern | Use Case | Supervisor Skill |
|---------|----------|------------------|
| Create agent | Spin up a new agent from template | `aget-create-aget` |
| Broadcast | Announce to all agents | `aget-broadcast-fleet` |
| Review agent | Assess agent work quality | `aget-review-agent` |
| Escalate issue | Elevate issues up the chain | `aget-escalate-issue` |
| Fleet health | Check all agents are healthy | `aget-check-fleet` |

### Fleet Repository Strategy

| Strategy | When to Use | Trade-off |
|----------|-------------|-----------|
| One repo per agent | Most fleets | Simple; each agent has full history |
| Monorepo | Tightly-coupled teams | Easy cross-agent search; harder isolation |
| Org account | Public or shared fleet | Visibility; requires GitHub org |
| Personal repos | Individual practitioner | Simple start; less visible |

---

## Part 4: Customization

### Extending Ontology

Add domain-specific concepts to `ontology/ONTOLOGY_{archetype}.yaml`:

```yaml
# Example: Adding research domain concepts to advisor ontology
concepts:
  - id: C100
    prefLabel: Research_Study
    definition: A research investigation being analyzed
    category: domain_extension

  - id: C101
    prefLabel: Finding
    definition: A specific conclusion supported by evidence
    category: domain_extension
```

### Creating Custom Skills

1. **Create directory**:
   ```bash
   mkdir -p .claude/skills/aget-my-custom-skill
   ```

2. **Create SKILL.md**:
   ```markdown
   ---
   name: aget-my-custom-skill
   description: Description of what this skill does
   archetype: your-archetype
   allowed-tools:
     - Read
     - Glob
   ---

   # /aget-my-custom-skill

   Description of the skill...

   ## Instructions

   1. Step one...
   2. Step two...

   ## Constraints

   - **C1**: NEVER do X
   - **C2**: ALWAYS do Y
   ```

3. **Test the skill** by invoking `/aget-my-custom-skill` in your CLI tool.

### Customization Guidelines

| Guideline | Rationale |
|-----------|-----------|
| Extend ontology, don't replace | Preserves archetype foundation |
| Follow S-V-O skill naming | Consistency with framework |
| Use prohibitive constraints | Clear boundaries (NEVER/ALWAYS) |
| Add domain-specific concepts | Specialize for your work |

---

## Support

### Documentation

- [GETTING_STARTED.md](GETTING_STARTED.md) — Quick start
- [README.md](README.md) — Overview
- [specs/](specs/) — Framework specifications
- [docs/](docs/) — Detailed guides

### Community

- **Issues**: [aget-framework/aget](https://github.com/aget-framework/aget/issues)
- **Discussions**: GitHub Discussions
- **Releases**: [aget-framework/aget/releases](https://github.com/aget-framework/aget/releases)

### Issue Filing

When filing issues:
1. Use appropriate template (bug, feature, enhancement)
2. Include version (`jq '.aget_version' .aget/version.json`)
3. Include archetype (`jq '.archetype' .aget/version.json`)
4. Describe expected vs actual behavior

---

## Changelog

### v3.15.0 (2026-04-25)

**Theme**: Two-Level Model Coherence + Security Hardening

> ⚠️ **Breaking release**: BC-001 and BC-002. See migration guide above.

- **Breaking BC-001** — Backward-compatibility shim removed; code reading old field names via shim must update
- **Breaking BC-002** — See [docs/BREAKING_CHANGES_v3.15.md](docs/BREAKING_CHANGES_v3.15.md)
- **Security**: AGET_SECURITY_SPEC v0.2 (8 security capabilities formalized)
- **Budget Grammar**: AGET_BUDGET_GRAMMAR_SPEC v0.2
- **Release Governance**: ADR-022 (Breaking-Change Policy), POL-REL-001 (weekly Saturday release cadence), CAP-REL-029 (Release Readiness Gate)
- **Skill validator**: `verification/validate_archetype_skills.py` promoted to canonical path; closes L671 decorative-classification gap

### v3.14.0 (2026-04-18)

**Theme**: v3.13 Loop Closure + Scope-Lock Discipline

- **Universal skills**: AGET_TEMPLATE_SPEC updated to 31 universal skills (expanded from 15 via v3.13 work)
- **Skill telemetry**: `log_skill_invocation.py` — skill usage analytics substrate
- **Deployment spec**: `DEPLOYMENT_SPEC_v3.13.0.yaml` — template baseline for fleet upgrade verification
- **Naming spec**: `SKILL_NAMING_CONVENTION_SPEC` v1.4.0 — Single-Verb Exception Registry (CAP-SNAME-001-06)

### v3.13.0 (2026-04-12)

**Theme**: Operational Maturation & Fleet Automation

- **8 new universal skills** (total 31): `aget-promote-issue`, `aget-describe-session`, `aget-propose-actions`, `aget-create-rubric`, `aget-check-initiative`, `aget-process-observation`, `aget-open-session`, `aget-check-facts`
- **Fleet automation**: `fleet_upgrade.py` — single-script migration across all repos (reduces permission prompts from 25-40 to ≤5)
- **Release Delivery Triad**: Builder / Spec Auditor / Critic — three-perspective quality assessment at every gate (SKILL-012/013/014)
- **Structural enforcement**: `validate_release_gate.py` — 7-validator gate orchestrator with exit-code enforcement

### v3.5.0 (2026-02-14)

- **Archetype Customization**: 12 archetype ontologies, 26 archetype skills
- **Skill Framework**: 44 total skills (15 universal + 29 archetype)
- **Ontology-Driven Creation**: Vocabulary → Specification → Instance pattern
- **SOP Updates**: SOP_aget_create v2.2.0, SOP_aget_migrate v1.2.0

---

*ADOPTION_GUIDE.md — External adoption guide for AGET v3.31.0*
