# AGET Framework

[![Latest Release](https://img.shields.io/github/v/release/aget-framework/aget?style=flat-square)](https://github.com/aget-framework/aget/releases/latest)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg?style=flat-square)](LICENSE)

> Persistent domain intelligence for governed agentic work

## The Problem

Your CLI agents lose context between sessions. Knowledge resets daily. Agents in the same fleet can't learn from each other. You have no confidence that what worked yesterday still works today.

AGET helps with this. It gives your agents persistent knowledge, shared memory, fleet coordination, and human-supervised governance. What an agent records goes into plain files that you can read and correct, so that a later session can use it. Whether those records are right is for you to judge.

**New to AGET?** Listen to the [audio introduction](https://youtu.be/zLSFeT9TF8E) — a narrated walkthrough of session rhythm, key skills, and fleet creation.

## v3.41.1

See the [release notes](release-notes/v3.41.1.md) and [migration handoff](handoffs/RELEASE_HANDOFF_v3.41.1.md). Availability and receiver acceptance require separate verification.

The migration kit's test-body witness requires Python 3.12+ (`sys.monitoring`); on Python 3.10/3.11 a run needing that witness returns INCONCLUSIVE by design (weekly-train:R15).

## Quick Start

Start with the [Supervisor template](https://github.com/aget-framework/template-supervisor-aget). It coordinates your fleet and can create new agents.

Once, a Python environment with the two packages the checks need:

```bash
python3 -m venv ~/.venvs/aget
source ~/.venvs/aget/bin/activate
python3 -m pip install pytest pyyaml
```

In every new terminal window, run the `source` line again first.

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

Open your CLI agent (Claude Code, Codex CLI, or Gemini CLI) from this same window and say "wake up". Then tell it: `/aget-create-aget worker my-first-worker-aget`

An agent's name ends in `-aget` or `-AGET`; the creation script refuses any other name.

See [GETTING_STARTED.md](GETTING_STARTED.md) for archetype selection and setup guidance. The [Supervisor template's own page](https://github.com/aget-framework/template-supervisor-aget#quick-start) shows the same steps.

## Key Features

- **Persistent Knowledge**: What an agent records stays in plain files for later sessions ([L-docs](https://github.com/aget-framework/aget/tree/main/docs))
- **Shared Memory**: KB as collaboration substrate, not hidden AI state
- **Requirements-Driven**: Human-level requirements ground testable specifications ([requirements/](https://github.com/aget-framework/aget/tree/main/requirements))
- **Gate Discipline**: Explicit decision points with human approval ([GOVERNANCE_PRINCIPLES](https://github.com/aget-framework/aget/blob/main/governance/GOVERNANCE_PRINCIPLES.md))
- **Fleet Coordination**: Multi-agent patterns with clear authority boundaries
- **Evidence-First**: Audit before architecture. Validate before shipping.

## Supported Platforms

| Platform | Status | Integration |
|----------|--------|-------------|
| **Claude Code** | Baseline | `CLAUDE.md`, `.claude/` |
| **Codex CLI** | Compatible | `AGENTS.md`, `.codex/` |
| **Gemini CLI** | Compatible | `AGENTS.md` |
| Cursor | Experimental | `.cursor/rules` |
| Aider | Experimental | `CONVENTIONS.md` |

See [CLI Support Matrix](docs/AGET_CLI_SUPPORT_MATRIX.md) for details.

## What AGET is NOT

- **Not an AI model or runtime.** AGET is a governance layer that works with any LLM backend.
- **Not a replacement for Claude Code or Codex CLI.** AGET sits above these platforms.
- **Not an autonomous system.** AGET requires human supervision and gate discipline.
- **Not coding-only.** AGET supports advisory, consulting, research, and general knowledge work.

## Templates

12 core archetypes across 13 registered templates, including the specialized document-processor variant:

| Template | Use Case |
|----------|----------|
| [**template-supervisor-aget**](https://github.com/aget-framework/template-supervisor-aget) | Fleet coordination (**start here**) |
| [template-worker-aget](https://github.com/aget-framework/template-worker-aget) | Task execution |
| [template-developer-aget](https://github.com/aget-framework/template-developer-aget) | Development workflows |
| [template-advisor-aget](https://github.com/aget-framework/template-advisor-aget) | Advisory with personas |
| [template-analyst-aget](https://github.com/aget-framework/template-analyst-aget) | Data analysis |
| [template-architect-aget](https://github.com/aget-framework/template-architect-aget) | System design |
| [template-researcher-aget](https://github.com/aget-framework/template-researcher-aget) | Research workflows |
| [template-consultant-aget](https://github.com/aget-framework/template-consultant-aget) | Consulting engagements |
| [template-operator-aget](https://github.com/aget-framework/template-operator-aget) | Operations/DevOps |
| [template-executive-aget](https://github.com/aget-framework/template-executive-aget) | Executive advisory |
| [template-reviewer-aget](https://github.com/aget-framework/template-reviewer-aget) | Quality review |
| [template-spec-engineer-aget](https://github.com/aget-framework/template-spec-engineer-aget) | Specification authoring |
| [template-document-processor-AGET](https://github.com/aget-framework/template-document-processor-AGET) | Document pipelines (worker-derived variant) |

All templates include the 29 required universal skills listed in [the template specification](specs/AGET_TEMPLATE_SPEC.md#universal-skills-v3150). The shipped templates contain 38–44 installed skill definitions in total, including additional and archetype-specific skills; the required baseline is not the installed total. See [Archetype Ecosystem](docs/ARCHETYPE_ECOSYSTEM.md) for details.

## Session Protocols

| Command | What it does |
|---------|-------------|
| `wake up` | Initialize session, load context |
| `study up [topic]` | Research a topic across the KB |
| `health check` | Verify agent health |
| `wind down` | End session, create handoff |

## Learn More

- [Strategic Context](docs/STRATEGIC_CONTEXT.md): The governed agent paradigm
- [Ontology-Driven Design](docs/ONTOLOGY_DESIGN.md): Vocabulary-first agent customization
- [Philosophy](docs/COMPOSITION_GUIDE.md): Human-AI collaboration quality over autonomous speed
- [Architecture](docs/architecture/grounded-views-2026-10-08/): Grounded architectural models and views

## Contributing

Contributions welcome. See the [Issues page](https://github.com/aget-framework/aget/issues) to report bugs or suggest features.

## License

Apache License 2.0. See [LICENSE](LICENSE).
