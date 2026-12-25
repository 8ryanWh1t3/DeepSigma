# Deep Sigma Business Process Discovery & Improvement Management EDGE v1.0

## Mission

Provide one deployable control surface for **Business Process Discovery (BPD)** and **Business Process Improvement Management (BPIM)**:

> Discover how work actually happens. Improve it under authority. Prove the result. Preserve the why.

The application uses the familiar BPI/BPM language expected by leadership while embedding the Deep Sigma operating architecture beneath it.

## Operating Model

```text
DISCOVER → MODEL → BASELINE → IMPROVE → GOVERN → VERIFY → REMEMBER
```

The governed change loop is:

```text
Finding / Claim → Event → Review → Patch → Apply
```

Business Process Discovery finds the actual path. Business Process Improvement determines what should change. CERPA governs the change. Deep Sigma retains the authority, evidence, rationale, version history, and verified outcome.

## Included Deliverables

- `DEEP_SIGMA_BPD_BPIM_EDGE_v1_0.html` — self-contained, offline-capable EDGE application.
- `DEEP_SIGMA_BPD_BPIM_WORKBOOK_v1_0.xlsx` — Excel reduction of the full operating model.
- `SEED_DATA.json` — portable data state used by the EDGE application.
- `PROCESS_EVENT_LOG_TEMPLATE.csv` — process-discovery event-log import template.
- `BPD_BPIM_DATA_SCHEMA.json` — machine-readable object and field contract.
- `ARCHITECTURE.md` — capability architecture and governance rules.
- `BUILD_NOTES.md` — release identity, feature inventory, validation summary, and production boundary.
- `STATIC_VALIDATION.json` — machine-readable build and validation evidence.
- `MANIFEST_SHA256.txt` — artifact integrity manifest.

## EDGE Capabilities

### 1. Command Dashboard

- Process maturity
- Touch time, wait time, elapsed cycle, and wait ratio
- Handoffs, rework, evidence coverage, and open findings
- Current drift risk, intervention risk, and residual risk
- Highest-priority improvements and bottlenecks

### 2. Process Portfolio

- Enterprise process inventory
- Named process owner and sponsor
- Process boundaries, trigger, purpose, and outcome
- Authority, cadence, policy references, systems, and tags
- Maturity level 0–5 and operational status

### 3. Discovery Studio

- Stakeholder interviews
- Structured process walk-throughs
- Direct observation
- Document and policy review
- Artifact and decision-lineage review
- CSV event-log import and dominant-path discovery
- Draft process-step generation from event evidence

### 4. Current-State Process Map

Each step captures:

- sequence
- performer and system
- input and output
- activity / decision / analysis / control / handoff
- touch time and wait time
- rework percentage
- automation potential
- value classification
- evidence coverage
- authority
- risk to mission and risk to force

### 5. Friction & Findings

Findings remain separate from proposed solutions and retain:

- affected process and step
- finding type and severity
- explicit claim
- evidence IDs and confidence
- current risk
- owner and status

### 6. Improvement Portfolio

Proposed improvements compare:

- mission impact
- risk of current drift
- risk of intervention
- expected residual risk
- effort
- frequency
- stakeholder reach
- expected benefit
- evidence confidence

The derived priority score supports leadership judgment; it does not replace authority.

### 7. CERPA Governance

A five-column governance board controls:

- Finding / Claim
- Event
- Review
- Patch
- Apply

Every record carries process, finding, improvement, evidence, owner, authority, status, and change lineage.

### 8. Metrics & Verification

- baseline, current value, target, direction, unit, source, owner, and cadence
- verification register for expected versus observed outcome
- residual risk and reviewer
- no improvement should be treated as complete merely because implementation activity ended

### 9. Institutional Memory

The append-oriented ledger records:

- what changed
- who acted
- affected object
- why the decision was made
- supporting evidence
- timestamp

The interface includes a local WHY-retrieval test.

## Excel Workbook Structure

The workbook includes:

- Dashboard
- Process Inventory
- Process Steps
- Actors
- Evidence
- Discovery
- Findings
- Improvements
- CERPA Control
- C
- E
- R
- P
- A
- Metrics
- Verification
- Memory
- CONFIG

This preserves the Deep Sigma rule that CERPA can reduce to a transparent Excel operating artifact.

## Seeded Pilot

The package includes a bounded **Mission Assurance Process 4 — Monitor and Report** pilot with:

- current-state process steps
- stakeholder and authority model
- initial evidence
- five process findings
- four Process 4 improvements
- CERPA records
- seven measures
- outcome-verification records

It also includes an **OPMG Enterprise Improvement Intake** process to demonstrate KM/IMO portfolio coordination without replacing process-owner authority.

## Local Operation

Open the HTML file in a modern browser. The application is self-contained and requires no external scripts, stylesheets, fonts, or services.

Data can be:

- saved to browser storage
- exported as JSON
- imported from JSON
- exported as CSV registers
- discovered from a CSV event log

## Governance Boundary

The application is an operational prototype and decision-support surface. It does not originate authority. Production deployment should bind identity, roles, policy, source systems, evidence repositories, and authoritative commit paths to enterprise controls.
