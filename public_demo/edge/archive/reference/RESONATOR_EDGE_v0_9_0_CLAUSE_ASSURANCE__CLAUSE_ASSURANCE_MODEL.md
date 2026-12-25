# RESONATOR Clause Assurance Model

## Core rule

A clause is not accepted because RESONATOR produced it. A clause becomes trustworthy through a visible evidence chain.

```text
SOURCE FILE
→ EXTRACTED TEXT
→ PAGE
→ PARAGRAPH
→ SENTENCE
→ CLAUSE SPAN
→ SEMANTIC FRAME
→ RELATIONSHIP PROPOSAL
→ HUMAN DETERMINATION
```

## Three epistemic states

### OBSERVED — What the source proves

- Original filename and raw-file SHA-256
- Extracted-text SHA-256 and parser
- Page number and page hash
- Paragraph identity and offsets
- Sentence identity, exact span, and fingerprint
- Clause start/end offsets inside the sentence and document

### DERIVED — What RESONATOR proposes

- Clause boundary
- Actor
- Action
- Governed object
- Trigger and clock start
- Lifecycle
- Modality and polarity
- Numeric value and bound
- Relationship candidates
- Confidence and uncertainty flags

### DETERMINED — What an authorized reviewer decides

- Clause QA verdict: PASS, HOLD, or REJECT
- Reviewer identity and role
- Rationale
- Relationship confirmation or correction
- Gold-label promotion
- Append-only event history

## Maturity states

| State | Meaning |
|---|---|
| C1 · Sourced | Raw file and extracted text are traceable. |
| C2 · Addressed | Page, paragraph, sentence, and clause offsets are fixed. |
| C3 · Framed | Required semantic fields are sufficiently resolved. |
| C4 · Related | One or more qualified policy relationships are attached. |
| C5 · Reviewed | Human review exists for the clause or attached findings. |
| C6 · Determined | Clause QA is passed and the authoritative interpretation is recorded. |

## QA/QC gates

1. Source traceability must be complete.
2. Every clause must have exact offsets.
3. Unresolved actions must remain below the tuning threshold.
4. Unresolved objects must remain below the tuning threshold.
5. Compound sentences require explicit clause review.
6. High-risk findings require human adjudication.
7. Human decisions must remain append-only and replayable.

## Design doctrine

> Confidence is not provenance.

RESONATOR can be highly confident and still wrong. The Dossier therefore shows source evidence, transformation lineage, semantic proposals, uncertainty, relationships, and human authority separately.
