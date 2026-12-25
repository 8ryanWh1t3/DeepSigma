# BPD/BPIM Architecture v1.0

## Capability Stack

```text
LEADERSHIP / PROCESS OWNERS
          ↓
BUSINESS PROCESS IMPROVEMENT MANAGEMENT
Portfolio · Priority · Ownership · Governance · Verification
          ↓
BUSINESS PROCESS DISCOVERY
Observation · Interview · Source Review · Event Log · Actual Path
          ↓
DEEP SIGMA RUNTIME
PATHFINDER relationships · RESONATOR gaps · COMPOSER governed artifacts
          ↓
CERPA
Finding / Claim → Event → Review → Patch → Apply
          ↓
MEMORY
Evidence · Authority · Rationale · Version · Outcome · Residual Risk
```

## Product Boundary

### The product manages

- process inventory and ownership
- current-state discovery
- process-step structure
- process evidence and confidence
- friction and findings
- improvement portfolio
- risk comparison
- CERPA-governed change
- measures and verification
- institutional memory

### The product does not replace

- process-owner accountability
- delegated decision authority
- statutory or policy authority
- source-system records
- enterprise identity and access management
- formal records-management controls

## Canonical Object Model

```text
Process
 ├─ ProcessStep[]
 ├─ Actor[]
 ├─ Evidence[]
 ├─ DiscoverySession[]
 ├─ Finding[]
 │    └─ Improvement[]
 │          └─ CERPARecord[]
 ├─ Metric[]
 ├─ Verification[]
 └─ ChangeLedger[]
```

## Discovery Rules

1. Model the current state before the target state.
2. Preserve variants and exceptions rather than forcing one ideal path.
3. Separate direct observation from interpretation.
4. Bind findings to steps, evidence, confidence, and risk.
5. Record handoffs, wait, rework, authority, and system boundaries.
6. Event-log output remains a draft until validated by the process owner.

## Improvement Rules

1. No improvement without a bounded finding.
2. Compare risk of current drift, intervention risk, and residual risk.
3. Separate risk to mission from risk to force.
4. The derived score supports prioritization but cannot approve work.
5. Every applied improvement requires an outcome-verification record.
6. The verified result updates the next process baseline.

## Maturity Model

| Level | State | Minimum Evidence |
|---:|---|---|
| 0 | Unidentified | No stable boundary, owner, or outcome |
| 1 | Documented | Current path and actors described |
| 2 | Owned | Named owner, authority, and cadence |
| 3 | Measured | Baselines for time, quality, risk, and evidence |
| 4 | Governed | CERPA, authority gates, lineage, and versioning |
| 5 | Learning | Verified outcomes update baseline and reusable memory |

## Priority Score

```text
Opportunity = 2×MissionImpact + CurrentRisk + Frequency + Reach + ExpectedBenefit
Burden      = max(2, Effort + InterventionRisk)
Priority    = round((Opportunity × EvidenceConfidence ÷ Burden) × 10)
```

The score is intentionally transparent and adjustable. It is not an authorization mechanism.

## Integration Pattern

```text
Power Apps / EDGE / Excel
          ↓
Dataverse or SharePoint Lists
          ↓
Power Automate workflows
          ↓
Power BI / Army Vantage reporting
          ↓
Deep Sigma relationship, coherence, and memory services
```

## Mission Assurance Process 4 Pilot

The seeded pilot follows this operational chain:

```text
Observe change
→ Capture event and evidence
→ Validate standing
→ Assess mission impact and blast radius
→ Assign accountable owner
→ Develop and review response
→ Approve and apply response
→ Report leadership picture
→ Verify outcome and retain memory
```

## Production Hardening Targets

- enterprise authentication and role resolution
- authoritative process-owner registry
- source-system adapters
- immutable evidence and version identifiers
- controlled vocabulary and ontology binding
- record-level access control
- approved commit path for CERPA Apply
- durable audit trail
- API integration with Power Platform and Vantage
- test corpus and negative-control suite
