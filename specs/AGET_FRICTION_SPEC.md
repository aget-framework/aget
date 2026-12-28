# AGET_FRICTION_SPEC

**Version**: 1.1.1
**Status**: Active (canonical promotion 2026-07-04, v3.25 C-25-22; graduated from private draft v0.2.0; v1.1.0 adds local-first fleet harvest for v3.39.0)
**Created**: 2026-06-21
**Updated**: 2026-12-27 (v1.1.1 — the maintainers' private lesson numbers removed; no requirement changed. Earlier: 2026-12-06 v1.1.0 — tightened CAP-FRIC-005 (template wiring, sorting skill); added CAP-FRIC-007 Local-first fleet harvest; names the one ledger. Earlier: 2026-06-24 v0.2.0 added CAP-FRIC-006 Triage-by-value)
**Author**: aget-framework
**Governing Project**: prior internal authoring plan (prior authoring project)
**Serves Goal**: GOAL-FRICTION-CONVERGENCE
**Evidence basis**: the maintainers' own field records, from an it-consultant agent and, checked at source, from a supervisor agent, including the case for sorting friction before removing any and for keeping healthy friction

> **Forward-validation gate — SATISFIED 2026-07-04**: the 1.0.0 label was withheld until the hook shipped and a non-author agent inherited capture. Evidence: **H-FPC-001b PASS** (supervisor non-author run: INHERIT PASS, SELFTEST PASS, CAPTURE PASS via the stdin contract), re-confirmed locally at promotion (trio PASS 2026-07-04). Value-class placement per the validator caveat: the capture surface stamps `value-class: owed` (the CAP-FRIC-006-04 ambiguity fail-safe) at emit; triage refines at harvest — capture never pre-classifies `avoidable`.

---

## Purpose

Define the framework contract for **friction handling** — capturing, harvesting, remediating, and propagating the workflow-friction events agents experience — so that any AGET inherits friction recording by default rather than building it per-agent. The single most-developed friction instrument today is gitignored-runtime-only on one agent (capture = 1/36, source-verified); that is **non-propagating by construction**. This spec is the propagation surface.

## Scope

| In Scope | Out of Scope |
|----------|--------------|
| The friction capabilities (capture, persist, harvest, **triage**, remediate, propagate) | Cross-fleet friction corpus-merge (any send beyond the principal's own fleet to AGET — follow-on) |
| The per-agent recording contract | Installing the capture hook into existing member instances (an owner act per member, not a spec requirement) |
| Template-shippability **and wiring** of the capture mechanism | Specific issue-tracker routing (governed by AGET_ISSUE_GOVERNANCE_SPEC) |
| **Fleet-wide friction harvest by the fleet's supervisor, inside the principal's own fleet** (CAP-FRIC-007) | |

## Two-level framing

- **Requirement (human level)**: "friction the agent hits should resolve to structure, not silently recur."
- **Specification (contract level)**: the CAP-FRIC requirements below, each testable.

---

## Definitions

| Term | Definition |
|------|------------|
| **Friction event** | A workflow-friction occurrence (permission prompt, harness gate, tooling stall, repeated manual step) handed over via a friction marker. |
| **Friction marker** | A principal-typed prefix declaring a friction event (e.g., `note friction:`, `record friction:`). |
| **Structure-at-declaration** | Converting a remediation into durable structure (settings rule / guard / tracked script / spec) at the moment friction is declared. |
| **Owed-ledger entry** | An explicitly-recorded friction that is not yet remediated — a tracked debt, not a silent drop. |
| **Capture choke-point** | The capture+persistence boundary where a friction event is silently dropped if the marker is missed. |
| **Friction value-class** | The triage classification of a captured friction by its value: **avoidable** (extraneous workflow friction — eligible for remediation), **structural-healthy** (a deliberate compensating control / Healthy Friction — to be PRESERVED and calibrated, not removed; ontology `aget:concept/HealthyFriction` C1066), or **owed** (deferred, tracked). |
| **Triage-by-value** | Classifying a captured friction into a value-class *before* remediation applies — the "classify-before-reduce" hinge (ontology `aget:concept/FrictionTriage` C1069). |
| **Capture file** | `sessions/friction_captures.md` — a member's own record of marked friction reports, each with its text, under a durable member-local capture ID. Written only by the capture hook and the sorting command. |
| **Capture ID** | The durable member-local identifier a capture receives when it is recorded; the key that joins a capture to its decisions. |
| **Decision log** | `.aget/logs/friction_ledger.jsonl` — the member's reviewed decisions (value-class, root-cause code, mitigation and reach flags), one revisioned record per capture ID. Together with the capture file it is the **one ledger** of CAP-FRIC-007-05. |
| **Legacy ledger** | `sessions/FRICTION_LEDGER.md` — the pre-v3.39 markdown ledger. Read as legacy history; the v3.39 tooling never edits it. |
| **Member inventory** | A supervisor's declaration of the members it reviews: a stable fleet ID and, per member, a name and a local location. |
| **Custody record** | A record, kept outside every member checkout, of every capture, decision and legacy row a review has seen, so a later disappearance is named rather than read as zero (CAP-FRIC-007-07). |

> **Candidate terms (v1.1.0)**: *Capture file, Capture ID, Decision log, Legacy ledger, Member inventory* and *Custody record* are not yet minted in the framework ontology (a search of its concept labels returned none of them). They are candidates, used here as defined above, and not governed terms until minted.

---

## Capabilities

### CAP-FRIC-001 — Capture (structural, not attention-dependent)

- **CAP-FRIC-001-01**: The system SHALL capture a friction event the instant its marker is submitted, independent of whether the assistant remembers to transcribe it (structural capture).
- **CAP-FRIC-001-02**: Marker matching SHALL be **recall-biased** — a dropped capture is invisible (worst failure mode); an over-capture is cleaned cheaply at harvest. Marker matching SHALL tolerate verb variation (note/record/capture/log) and minor noun typos.
- **CAP-FRIC-001-03**: The capture mechanism SHALL retain a verb prefix that prevents self-capture of quoted friction text (the over-count case).
- **CAP-FRIC-001-04**: The assistant SHALL remain the backstop — whether or not the automated capture fires, the friction SHALL land in the ledger (no regex catches arbitrary deviation).

**V-FRIC-001**: feed a `record friction: X` sample and a `note friction: X` sample → both append to the ledger; feed a quoted `"...friction:..."` with no verb → not captured. (executable smoke test)

### CAP-FRIC-002 — Persist (durable, harvestable ledger)

- **CAP-FRIC-002-01**: Captured events SHALL persist verbatim to a durable, harvestable ledger with a status field ∈ {new, filed #N, wontfix, dedup #N}. In the S1 capture file a capture's own status stays `new`; its disposition (filed, wontfix, dedup) is the cause code of its decision (for example `filed-1234`, `wontfix`, `dedup-1234`), joined to it by capture ID.
- **CAP-FRIC-002-02**: The ledger SHALL be greppable by status (`status: new`) anchored to the entry heading (a bare grep over-counts). That applies to the legacy ledger; in the S1 capture file the unhandled count is the number of captures that have no current decision (the review's `pending` events).

**V-FRIC-002**: on the legacy ledger, `grep -cE '^## FRICTION .*status: new' <ledger>` returns the unhandled count; on the S1 capture file the unhandled count is the number of `pending` events in `friction_review_ext.py review` (a heading grep over the capture file also counts sorted captures and any heading-shaped line inside a note).

### CAP-FRIC-003 — Harvest (analyze → cluster → dedup)

- **CAP-FRIC-003-01**: Harvest SHALL cluster `status: new` entries by root cause and rank by leverage (frequency × reach × unmitigated-share × within-reach).
- **CAP-FRIC-003-02**: Harvest SHALL dedup against open issues **before** filing — dedup is non-optional even for high-recurrence findings (recurrence proves salience, not absence-of-issue).

**V-FRIC-003**: a harvest run on a ledger whose sole entry duplicates an open issue SHALL produce 0 new filings and mark the entry `dedup #N` (legacy ledger) or record its decision with cause code `dedup-N` (S1 capture).

### CAP-FRIC-006 — Triage (classify by value before remediate)

> **Pipeline position**: CAP-FRIC-006 logically precedes CAP-FRIC-004; it is numbered 006 to preserve existing CAP-FRIC-004/005 references. Order: capture(001) → persist(002) → harvest(003) → **triage(006)** → remediate(004) → propagate(005).

**Why**: friction reduction is a *triage* problem, not an *elimination* problem. AGET deliberately installs **healthy friction** — compensating controls such as authority-expanding edit prompts, the public-push window, and STRUCTURAL skill routing (D71). A remediation contract that treats *all* captured friction as avoidable would route these toward removal, making the friction-handling mechanism an **erosion vector** for the controls it should protect. Triage is the gate that prevents this.

- **CAP-FRIC-006-01**: Before CAP-FRIC-004 remediation applies, every harvested friction SHALL be classified by **value-class** ∈ {avoidable, structural-healthy, owed}. (Mirrors the close-session 3-way classification, CAP-SESSION-013-D / R-CLOSE-018.)
- **CAP-FRIC-006-02**: A friction classified **structural-healthy** SHALL NOT be routed to CAP-FRIC-004 remediation-to-removal. Its only valid responses are **calibration** (adjust the control's threshold) or **affirmation** (record why it is kept). Treating a structural-healthy event as remediation-debt is PROHIBITED.
- **CAP-FRIC-006-03**: Any capture/reporting surface (skill, hook, or marker) that emits to the ledger SHALL carry the value-class forward. A surface that routes captured friction toward remediation WITHOUT a triage step is **non-conformant** (the *Friction-Reporting Front-Door Anti-Pattern*, ontology `aget:concept/FrictionReportingFrontDoorAntiPattern` C1072).
- **CAP-FRIC-006-04** (ambiguity fail-safe): WHEN the value-class is ambiguous, classification SHALL default to **owed** (tracked, not auto-remediated) — never to **avoidable** (which would route a possibly-healthy friction toward removal).

**V-FRIC-006**: a ledger entry classified `structural-healthy` that is routed to a CAP-FRIC-004 removal-remediation is a conformance failure; a capture surface that emits a ledger entry with no value-class field fails CAP-FRIC-006-03; an ambiguous entry that defaults to anything other than `owed` fails CAP-FRIC-006-04.

### CAP-FRIC-004 — Remediate (structure-at-declaration | owed)

- **CAP-FRIC-004-01**: Following triage (CAP-FRIC-006), a friction classified **avoidable** SHALL resolve to either (a) structure-at-declaration (settings rule / guard / tracked script / spec) OR (b) an explicitly-owed ledger entry. Advisory-only mitigation is PROHIBITED as a terminal state (it is structural recurrence). A friction classified **structural-healthy** is out of CAP-FRIC-004 scope per CAP-FRIC-006-02.
- **CAP-FRIC-004-02**: When the remediation is in-reach and in the agent's own write-scope, fixing at source SHALL be preferred over filing.

**V-FRIC-004**: no `status: new` entry remains after harvest without either a structure artifact reference or an `owed` marker.

### CAP-FRIC-005 — Propagate (template-shippable, NOT gitignored)

- **CAP-FRIC-005-01**: The capture mechanism SHALL be **template-shippable** — it SHALL NOT be gitignored-runtime-only. (This fixes the propagation failure: a structural fix in a non-propagating location is single-agent, not fleet.)
- **CAP-FRIC-005-02**: Propagation SHALL use ≥2 channels (template + spec; AGENTS.md row where applicable) because single-point docs are a discovery lottery.
- **CAP-FRIC-005-03**: Enforcement SHALL degrade gracefully off-Claude harnesses (governance ports, enforcement degrades to advisory).
- **CAP-FRIC-005-04** *(added v1.1.0; Ubiquitous)*: Every template SHALL ship the capture hook **wired** in its harness settings and SHALL ship the sorting skill. The presence of the capture script without a settings entry that calls it is **non-conformant** — a script no event calls captures nothing, and the earlier presence-only V-test read as met while 0 of 13 templates captured.
- **CAP-FRIC-005-05** *(added v1.1.0; Conditional)*: IF a template or member already wires a different handler for the same harness event THEN the owner SHALL review it before adoption, and the adopter SHALL NOT overwrite it silently or install two capture handlers for one event.

**V-FRIC-005** *(replaces the v1.0.0 "present in ≥1 template" check)*: for **every** template: `git check-ignore <hook-path>` returns empty; the harness settings file names the capture hook; the sorting skill's `SKILL.md` exists; and a fresh instance created from the template, given `record friction: X`, appends exactly one capture, under a capture ID, to the capture file. A template that fails any clause is non-conformant.

### CAP-FRIC-007 — Local-first fleet harvest *(added v1.1.0)*

> **Pipeline position**: CAP-FRIC-007 composes the existing capabilities inside one principal's fleet: capture(001) → persist(002) → triage(006) → **harvest by the fleet's supervisor, ranked to the principal (007)**. It adds no new route out of the fleet.

**Why**: an outside principal's fleet built from the templates captures nothing by default and has no harvest owner; where capture is wired, most captured entries are never sorted. The template is the only delivery vehicle such a principal has, so wiring (CAP-FRIC-005-04), sorting and a recurring ranked review must all arrive with it — and none of it may leave the fleet unless the principal says so.

- **CAP-FRIC-007-01** *(local first; Ubiquitous)*: Friction an Aget experiences, or its principal reports, SHALL be recorded and sorted in that Aget's own capture file and decision log. Nothing SHALL leave the principal's fleet by default.
- **CAP-FRIC-007-02** *(supervisor harvest; Event-driven)*: WHEN a fleet with a supervisor reaches the supervisor's recurring review, the supervisor SHALL read each member's capture file and decision log from the member inventory's declared location, rank the open observations per CAP-FRIC-003, and present the result. A member whose sources cannot be read SHALL be reported **UNAVAILABLE**, never as zero, and the result SHALL then be marked **INCOMPLETE**.
- **CAP-FRIC-007-03** *(principal review; Ubiquitous)*: The harvest SHALL present its ranked result to the principal: ranked causes, member coverage, pending capture IDs and unresolved historical rows. Automated disposition beyond sorting is out of scope until volume warrants it.
- **CAP-FRIC-007-04** *(upstream is opt-in; Prohibited)*: The system SHALL NOT send any friction item beyond the fleet by default. Any such send SHALL be the principal's choice per item, on a cleaned derivative, never the raw entry.
- **CAP-FRIC-007-05** *(one ledger; Ubiquitous)*: The capture file and the decision log SHALL be one ledger, linked by member name and capture ID. The legacy ledger SHALL remain read-only history: the harvest MAY read it, and SHALL join a legacy row to a decision only through an owner-reviewed locator; no v1.1.0 tooling SHALL edit it.
- **CAP-FRIC-007-06** *(identity and idempotence; Event-driven)*: WHEN a capture is recorded, it SHALL receive a durable capture ID and retain the report's text. WHEN the hook delivers the same event again in the same session and its payload carries an event or message ID, the system SHALL recover the first ID rather than mint a second (a payload without one is a new capture). IF an ID is reused with a different body THEN the system SHALL report UNAVAILABLE and SHALL NOT overwrite. WHEN the same triage decision is repeated, it SHALL count once; a correction SHALL name the revision it replaces.
- **CAP-FRIC-007-07** *(completeness and custody; State-driven)*: WHILE a fleet has not been reviewed before, the first review SHALL be an owner act (baseline) and SHALL NOT read as complete. The harvest SHALL keep a custody record outside every member checkout; IF that record is missing, older than its checkpoint, or edited THEN the review SHALL report UNAVAILABLE until the owner restores it or starts over with a recorded reason. A capture or decision that custody has seen and a later checkout no longer shows SHALL be named as missing.
- **CAP-FRIC-007-08** *(pending stays visible; Ubiquitous)*: A capture with no decision SHALL appear in every review as pending, by capture ID, until it is sorted. A structural-healthy decision SHALL permit affirmation or calibration only (CAP-FRIC-006-02); no review action SHALL route it to removal.

**V-FRIC-007**: over a fixture fleet of at least two members — one with a capture that has no decision, one whose sources cannot be read — the first review, run by the owner with the baseline, produces a ranked list that names every member, shows the pending capture ID, lists the unreadable member as UNAVAILABLE and exits non-zero as INCOMPLETE; a repeated decision for the same capture changes no count; a second review of the same fleet over readable members with no unreviewed legacy rows reads COMPLETE; removing the capture file between two reviews reads that member UNAVAILABLE where its git directory holds the high-water mark, or where neither the capture file nor a legacy ledger remains (a fresh, re-cloned or replaced checkout), and INCOMPLETE with each capture a review had already seen named as missing where one of them remains, never COMPLETE; a capture made after the last review and lost with a replaced checkout is not detectable (assumption A6).

---

## Requirements traceability

| CAP | Requirement (human level) | Evidence |
|-----|----------------------------------|----------|
| CAP-FRIC-001 | friction never silently dropped | maintainers' own field record: capture choke-point |
| CAP-FRIC-002 | friction is durable + auditable | maintainers' own field record |
| CAP-FRIC-003 | friction analyzed by leverage, deduped | maintainers' own field record |
| CAP-FRIC-006 | healthy friction is preserved, not eliminated — classify before reduce | maintainers' own field record: triage-by-value; Healthy Friction (GOVERNANCE_PRINCIPLES.md), R-CLOSE-018 |
| CAP-FRIC-004 | friction becomes structure, not recurrence (for *avoidable* friction) | maintainers' own field record: structure-at-declaration |
| CAP-FRIC-005 | friction handling reaches every agent — wired and sortable, not merely present | maintainers' own field record: non-propagating capture, multi-channel propagation, enforcement degrades to advisory |
| CAP-FRIC-007 | an outside principal's own fleet records, sorts and reviews its friction locally; the ranked review reaches the principal; nothing leaves by default; an unreadable member is never a zero | maintainers' own field record: triage-by-value, capture choke-point |

## Theoretical basis

- **Stigmergy** (Grasse; ontology `aget:concept/Stigmergy` C031): the ledger is the shared trace coordinating remediation across sessions.
- **Poka-yoke** (Shingo): structural capture is mandatory friction-proofing at the error-prone step; CAP-FRIC-006's structural-healthy class IS poka-yoke friction — to be preserved, not removed.
- **Desirable difficulties** (Bjork & Bjork 2011): the cognitive-science grounding for the structural-healthy class — effortful steps that build durable capability ("which friction is *the way*"). Triage (CAP-FRIC-006) is the discipline of telling that friction apart from friction that is merely *in the way*.
- **Cybernetics**: CAP-FRIC-004's loop (trigger → review → consequence) is the regulating feedback that prevents recurrence.
- **Completeness as a reported state** (CAP-FRIC-007-02, -07): a measurement that cannot see part of its population must say so (INCOMPLETE, UNAVAILABLE) rather than report a smaller true count — the same reason CAP-FRIC-001-02 prefers an over-capture to a silent drop.

## Open questions

- OQ-1: Where does the cross-fleet corpus-merge live (any aggregation beyond one principal's fleet) — supervisor lane or a new fleet artifact? (follow-on; out of scope here; within-fleet harvest is CAP-FRIC-007 since v1.1.0)
- OQ-2: Does CAP-FRIC-005-03 need a conformance test per harness, or is one advisory-degradation statement sufficient? (gate at canonical promotion)
- OQ-3: Should the value-class set {avoidable, structural-healthy, owed} (CAP-FRIC-006-01) be a fixed enum or a config-extensible list? Held fixed for v0.x to match R-CLOSE-018; revisit at canonical promotion. **RESOLVED at promotion 2026-07-04: fixed enum retained** — R-CLOSE-018 parity outweighs config-extensibility; extending the enum re-opens the front-door anti-pattern (C1072) surface. Revisit only on cross-fleet evidence of a missing class.

- OQ-4 *(assumption debt, v1.1.0)*: V-FRIC-005's fresh-instance clause has been exercised on a fixture built from each template's released input (13 of 13), and the review on one real member; it has not been run on a real new instance per template. Held as debt until a receiving fleet reports.
- OQ-6 *(assumption debt, v1.1.0)*: CAP-FRIC-007-06 recovers a repeated delivery only when the payload carries an event or message ID; whether the Claude harness's per-prompt payload carries one has not been established, so in practice a repeated delivery may be recorded twice.
- OQ-5 *(assumption debt, v1.1.0)*: the capture hook relies on the Claude harness's per-prompt event; CAP-FRIC-005-03 degrades enforcement off-Claude, but no conformance test exists per harness (this is OQ-2, now with a shipped hook to test).

### Assumption log *(v1.1.0)*

| # | Assumption encoded | What breaks if it is false |
|---|---|---|
| A1 | The supervisor can read the members' declared locations (CAP-FRIC-007-02) | The review reads INCOMPLETE; honest, not wrong |
| A2 | Python 3 and POSIX file locking exist where capture and review run (CAP-FRIC-007-06) | Capture or review fails loudly on that member |
| A3 | The first review of a fleet is attended by its owner (CAP-FRIC-007-07) | An unattended first run reads UNAVAILABLE and nothing ranks until the owner runs the baseline |
| A4 | A member's `sessions/` is writable by the hook | The hook reports UNAVAILABLE and logs nothing; CAP-FRIC-001-04 (the assistant as backstop) is the remaining guard |
| A5 | One custody root per fleet, outside every checkout (CAP-FRIC-007-07) | Two roots disagree; the review refuses and names it |
| A6 | A member's checkout is not replaced (a re-clone, or a restore from a committed baseline) while it holds captures no review has seen or legacy-ledger text outside every `## FRICTION ` row (the review never counts that text), or while a session of the member can still capture | Those captures and that text are lost with no witness; stop every session of that member, copy `sessions/friction_captures.md`, `.aget/logs/friction_ledger.jsonl` and, when it exists, `sessions/FRICTION_LEDGER.md` aside, run the fleet review, replace the checkout, restore the copies and `cmp` each with its copy before any session resumes |

---

## Version history

| Version | Date | Changes |
|---------|------|---------|
| 0.1.0 | 2026-06-21 | Initial DRAFT — CAP-FRIC-001..005 (capture / persist / harvest / remediate / propagate). prior authoring project Gate 1. |
| 0.2.0 | 2026-06-24 | Added **CAP-FRIC-006 Triage-by-value** (+ value-class / triage-by-value definitions, V-FRIC-006, traceability row, desirable-difficulties theoretical basis); amended CAP-FRIC-004-01 to gate on `avoidable` class. Still DRAFT per the forward-validation gate (no version advance to 1.0.0 until hook ships + ≥1 agent inherits capture). |
| 1.0.0 | 2026-07-04 | Canonical promotion (v3.25): forward-validation gate satisfied; OQ-3 resolved (fixed enum). |
| 1.1.0 | 2026-12-06 | **CAP-FRIC-005 tightened**: -04 (the capture hook SHALL be wired and the sorting skill shipped in every template), -05 (existing handlers reviewed, never silently overwritten), V-FRIC-005 now per template on a fresh instance. **CAP-FRIC-007 Local-first fleet harvest added** (-01 local first, -02 supervisor harvest, -03 principal review, -04 upstream opt-in, -05 one ledger, -06 identity and idempotence, -07 completeness and custody, -08 pending stays visible; V-FRIC-007). Scope: supervisor harvest moves in; cross-fleet merge stays out. Definitions: capture file, capture ID, decision log, legacy ledger, member inventory, custody record. Assumption log and OQ-4, OQ-5 added. Delta staged 2026-10-28; applied through `/aget-enhance-spec` for v3.39.0. |
| 1.1.1 | 2026-12-27 | Editorial: the maintainers' private lesson numbers removed. No requirement or validation test added, removed or changed. |


*AGET_FRICTION_SPEC v1.1.1 — "Friction becomes structure, or an owed debt, or — if it is the way — it is kept. Never a silent drop, never a blind removal."*
