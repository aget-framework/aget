# Getting Started with AGET

**Version**: v3.0.0
**Audience**: New users, developers wanting to create agents

---

## What is AGET?

AGET (Agent Configuration & Lifecycle Management) is a framework for human-AI collaborative coding. It provides:

- **Configuration as Code**: Agent identity, capabilities, and governance in YAML/JSON
- **5D Composition Architecture**: Persona, Memory, Reasoning, Skills, Context
- **12 Archetypes**: Pre-built templates for common agent roles
- **Session Protocols**: Wake-up, wind-down, and handoff patterns
- **Validation Tools**: Ensure agents comply with specifications

---

## Quick Start (5 Minutes)

### 1. Choose a Template

> **Recommended Starting Point**: Start with `template-supervisor-aget`. The supervisor can create and coordinate other agents in your fleet using `/aget-create-aget`. See [Supervisor-First Workflow](#supervisor-first-workflow) below.

AGET provides 12 archetype templates:

| Template | Role | Key Capability |
|----------|------|----------------|
| `template-supervisor-aget` | Team coordinator | Multi-agent oversight (**start here**) |
| `template-worker-aget` | Base agent | Task execution |
| `template-advisor-aget` | Read-only advisor | Recommendations without changes |
| `template-developer-aget` | Software developer | Code implementation |
| `template-architect-aget` | System designer | Architecture decisions |
| `template-consultant-aget` | Domain expert | Specialized expertise |
| `template-spec-engineer-aget` | Specification author | EARS/SKOS authoring |
| `template-executive-aget` | Strategic leader | Portfolio oversight |
| `template-analyst-aget` | Data analyst | Insights and reports |
| `template-reviewer-aget` | Quality reviewer | Code and spec review |
| `template-operator-aget` | Operations | Deployment and monitoring |
| `template-researcher-aget` | Researcher | Investigation and discovery |

### 2. Instantiate Your Agent

Once, a Python environment with the two packages the checks need:

```bash
python3 -m venv ~/.venvs/aget
source ~/.venvs/aget/bin/activate
python3 -m pip install pytest pyyaml
```

In every new terminal window, run the `source` line again first.

One folder with the core and the template, and the agent made from it. The worker is the example:

```bash
mkdir aget-framework
cd aget-framework
git clone https://github.com/aget-framework/aget
git clone https://github.com/aget-framework/template-worker-aget
python3 aget/scripts/instantiate_template.py --template template-worker-aget --name my-first-worker-aget
cd my-first-worker-aget
```

An agent's name ends in `-aget` or `-AGET`; the script refuses any other name. Which agents pass all their own tests in this release: worker (either ending), supervisor with `-AGET`, and analyst, architect, executive, operator, researcher and reviewer with `-aget`. Agents made from advisor, consultant, developer and spec-engineer work, but 21 to 34 of their tests ask for folders and fields that the templates do not bring.

### 3. Verify Setup

```bash
python3 -m pytest tests/ -v
python3 ../aget/verification/validate_template_instance.py .
```

For an agent whose name ends in `-AGET`, the second command reports `Unknown instance_type: 'AGET'`. That is a known fault of this check, not of your agent.

### 4. Customize Your Agent

Edit these files to personalize your agent:

- `.aget/identity.json`: its identity
- `governance/CHARTER.md`: what it is and is not
- `governance/MISSION.md` and `governance/SCOPE_BOUNDARIES.md`: its goals and limits

### 5. Start Using Your Agent

Create your first session:

```bash
mkdir -p sessions
echo "# Session $(date +%Y-%m-%d)" >> sessions/session_$(date +%Y-%m-%d_%H%M).md
```

---

## Understanding the Structure

### Agent Directory Layout

```
my-project-AGET/
├── .aget/                      # Agent configuration (hidden)
│   ├── version.json            # Agent version and type
│   ├── identity.json           # North Star and persona
│   ├── persona/                # D1: Communication style
│   ├── memory/                 # D2: Memory configuration
│   ├── reasoning/              # D3: Decision patterns
│   ├── skills/                 # D4: Capabilities
│   ├── context/                # D5: Environment awareness
│   └── evolution/              # L-docs (learnings)
├── governance/                 # Agent governance (visible)
│   ├── CHARTER.md              # What agent IS and IS NOT
│   ├── MISSION.md              # Goals and metrics
│   └── SCOPE_BOUNDARIES.md     # Operational limits
├── planning/                   # Active work (visible)
├── sessions/                   # Session notes (visible)
├── knowledge/                  # Domain knowledge (visible)
├── manifest.yaml               # Capability declarations
├── README.md                   # Agent documentation
└── tests/                      # Validation tests
```

### Key Concepts

| Concept | Description |
|---------|-------------|
| **Template** | Canonical pattern, not for direct use |
| **Instance** | Deployed agent created from template |
| **L-doc** | Learning document (L001, L002, ...) |
| **North Star** | Agent's guiding purpose |
| **Archetype** | Agent category (advisor, developer, etc.) |
| **5D Composition** | Five dimensions that define an agent |

---

## Templates vs Instances

### Templates Are Patterns

Templates (`template-*-aget`) are **not meant for direct use**. They are:
- Canonical patterns for agent creation
- Maintained by the framework
- Updated with each release
- `instance_type: "template"` in version.json

### Instances Are Deployed Agents

Instances (`*-AGET`) are **working agents**. They are:
- Created from templates via `instantiate_template.py`
- Customized for specific purposes
- Accumulate learnings over time
- `instance_type: "aget"` in version.json

---

## The 5D Composition Architecture

Every AGET agent is composed of five dimensions:

### D1: PERSONA (Who)
- Identity and communication style
- Archetype (advisor, developer, etc.)
- Persona modes and intensity

### D2: MEMORY (What Knows)
- Six-layer memory model
- L-doc accumulation
- Knowledge inheritance

### D3: REASONING (How Thinks)
- Decision authority matrix
- Planning patterns
- Gate discipline

### D4: SKILLS (What Can Do)
- Capability declarations
- A-SDLC phase mapping
- Tool integrations

### D5: CONTEXT (Where Operates)
- Relationships with other agents
- Operational scope
- Environmental awareness

---

## Common Tasks

### Wake Up an Agent

In agent directory:

```bash
python3 scripts/wake_up.py
```

By hand:

```bash
cat .aget/version.json
cat .aget/identity.json
git status
```

### Wind Down a Session

Create session handoff:

```bash
cat >> sessions/handoff_$(date +%Y-%m-%d_%H%M).md << 'EOF'
# Session Handoff

## What we set out to do
...

## What we actually did
...

## Next session should start with
...
EOF
```

### Capture a Learning

Create L-doc:

```bash
cat >> .aget/evolution/L001_my_first_learning.md << 'EOF'
# L001: My First Learning

**Date**: YYYY-MM-DD
**Context**: ...

## Observation
...

## Insight
...

## Application
...
EOF
```

### Export Knowledge (Framework Ejection)

Export portable content:

```bash
python3 ../aget/scripts/export_agent_knowledge.py . --output ./export
```

Check what would be exported:

```bash
python3 ../aget/scripts/export_agent_knowledge.py . --check
```

---

## Validation Tools

### Template/Instance Validator

```bash
python3 aget/verification/validate_template_instance.py my-first-worker-aget
```

With `--strict`, warnings count as failures.

### L-doc Index Generator

Generate index for 50+ L-docs:

```bash
python3 aget/scripts/generate_ldoc_index.py /path/to/agent
```

Check if index is needed:

```bash
python3 aget/scripts/generate_ldoc_index.py /path/to/agent --check
```

### Template Compliance Analyzer

Analyze template compliance:

```bash
python3 aget/scripts/analyze_template_compliance.py /path/to/template
```

---

## Governance Levels

AGET supports three governance intensities:

| Level | When to Use | Gate Discipline |
|-------|-------------|-----------------|
| **Minimal** | Exploration, research | Flexible |
| **Balanced** | Most agents | Standard gates |
| **Rigorous** | Production, supervisors | Strict gates |

Set in `.aget/persona/archetype.yaml`:

```yaml
governance:
  intensity: "balanced"  # minimal | balanced | rigorous
```

---

## Session Protocol

### Wake-Up (Start of Session)

1. Load identity (version.json, identity.json)
2. Check git status
3. Review pending work
4. Display summary

### Mid-Session (Step Back)

1. "step back. review kb."
2. Check inherited/, planning/, evolution/
3. Cite precedents before proposing

### Wind-Down (End of Session)

1. Document decisions made
2. Capture learnings as L-docs
3. Create session handoff
4. Note pending work

---

## Supervisor-First Workflow

The recommended way to build an AGET fleet:

### 1. Start with a Supervisor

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

The health check of the same folder:

```bash
python3 scripts/health_check.py
```

To keep the supervisor in a repository of your own, make an empty private repository on GitHub and connect the folder to it. `NEW_REPOSITORY_URL` stands for its address:

```bash
git remote remove origin
git remote add origin NEW_REPOSITORY_URL
git push -u origin main
```

### 2. Use the Supervisor to Create Agents

In your CLI tool (Claude Code, Codex CLI, Gemini CLI, etc.), start a session with the supervisor and use the creation skill:

```
/aget-create-aget worker my-first-worker-aget
```

The `/aget-create-aget` skill guides you through a 9-gate creation process:
- **G0**: Prerequisites and naming
- **G1**: Ontology creation (domain vocabulary)
- **G3**: Template instantiation
- **G5**: Validation (contract tests)
- **G7**: Supervisor handoff (fleet registration)

Each worker's `.aget/version.json` references the supervisor via `managed_by` (change these two lines only, keep the others):

```json
{
  "agent_name": "my-first-worker-aget",
  "managed_by": "my-supervisor"
}
```

### 3. Grow Your Fleet

Each new agent is created through the supervisor, ensuring:
- Consistent configuration across your fleet
- Fleet registry tracking (`.aget/fleet/FLEET_STATE.yaml`)
- Shared learning propagation
- Coordinated version upgrades

**Fleet sizes**: Start with a supervisor and one worker (MVF-1). Add agents as your domain requires more specialization. See [ADOPTION_GUIDE Part 3](../ADOPTION_GUIDE.md) for fleet coordination patterns.

### When to Start Without a Supervisor

Not every use case needs fleet coordination. Start with a single-purpose template if:

- **Solo agent**: You need one agent for one domain — start with `template-worker-aget` or a specialized archetype
- **Learning AGET**: You want to understand the framework basics first — any template works
- **Single repository**: Your work is contained in one project — a worker or developer agent is sufficient

You can always add a supervisor later when you need fleet coordination.

---

## Next Steps

1. **Explore archetypes**: Review each template's CHARTER.md
2. **Read specifications**: `aget/specs/AGET_TEMPLATE_SPEC.md`
3. **Understand memory**: `aget/specs/AGET_MEMORY_SPEC.md`
4. **Check portability**: `aget/specs/AGET_PORTABILITY_SPEC.md`

---

## Getting Help

- **GitHub Issues**: https://github.com/aget-framework/aget/issues
- **Specifications**: `aget/specs/`
- **Patterns**: `aget/docs/patterns/`

---

*AGET Getting Started Guide v3.0.0*
*"AGET optimizes for human-AI collaboration quality, not autonomous agent speed."*
