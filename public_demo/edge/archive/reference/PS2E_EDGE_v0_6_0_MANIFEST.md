# PS²E — Poly Policy Semantic Similarity Engine · EDGE v0.6.0

## Release purpose

v0.6.0 replaces sentence-first numeric conflict detection with a context-first policy-reasoning sequence:

```text
Document
→ Page profile
→ Relevant paragraph
→ Sentence inside paragraph
→ ClauseFrame
→ Requirement identity gates
→ Numeric-bound logic
→ Human-review finding
```

This is a major semantic version change, not a visual patch.

## New semantic architecture

Every sentence is represented as a `ClauseFrame` containing:

- canonical action
- governed asset
- trigger / clock start
- modality
- polarity
- lifecycle phase
- normalized quantities and bounds
- recurring versus one-time status
- exact source spans
- inherited paragraph context

### Mandatory conflict gates

A candidate cannot become a contradiction unless:

1. the pages are relevant;
2. the paragraphs are relevant;
3. both clauses are prescriptive;
4. the governed asset matches;
5. the action matches or is a known logical opposite;
6. the clock-start trigger matches;
7. the lifecycle phases can compete;
8. the obligations or numeric bounds are incompatible.

Each rejected candidate preserves a machine-readable gate reason.

## New relationship

`COMPLEMENTARY` has been added for requirements that operate together rather than compete, including initial qualification plus recurring refresher training.

## Numeric-bound logic

- same maximum clock, 60 days versus 90 days → `RESTRICTING`;
- same requirement and identical 120-day value → `DUPLICATE` or `EQUIVALENT`;
- initial 180-day certification plus three-year refresher → `COMPLEMENTARY`;
- AOR update versus assessment-record entry → gate blocked;
- retain at least three years versus destroy after two years → `CONTRADICTING`.

## Evidence display

The relationship inspector now presents evidence in the same order used by the engine:

1. Page relevance
2. Paragraph relevance
3. Sentence requirement gate

The inspector then shows the normalized action, asset, trigger, lifecycle, quantity/bound, and modality.

Visible source highlighting distinguishes:

- shared governed elements;
- opposing actions and incompatible values;
- trigger and lifecycle context.

## Controlled vocabularies

The runtime includes physical-security and AT-policy concepts for:

- assessment results and systems of record;
- self-assessments;
- AOR travel briefings;
- training certification and refreshers;
- documentation retention and destruction;
- access, storage, inventory, issue, escort, screening, entry, removal, and inspection;
- AA&E, keys, sensitive items, classified material, facilities, containers, locks, records, and visitors.

Companion YAML files are included under `ontology/` for governance and future versioning.

## Validation

### Internal regression suite

```text
100 / 100 passed
page errors: 0
```

### Targeted AT-policy cases

```text
PASS  180-day initial certification vs 3-year refresher
PASS  AOR 3-month update vs AT-assessment 60-day entry
PASS  retain 3 years vs destroy after 2 years
PASS  60-day vs 90-day same-clock deadline
PASS  identical 120-day requirement
PASS  page and paragraph scores on every finding
PASS  contradiction evidence highlighting
```

### Eight-document context fixture

```text
8 documents
41 semantic units
9 sentence claims
36 page pairs considered
23 page pairs qualified
23 paragraph pairs considered
16 paragraph pairs qualified
16 sentence pairs considered
8 sentence candidates retained
8 similarity records
```

### Synthetic 32-pair baseline

| Family | Precision | Recall | F1 |
|---|---:|---:|---:|
| Redundant | 0.875 | 0.875 | 0.875 |
| Refinement | 0.875 | 0.875 | 0.875 |
| Conflict | 1.000 | 1.000 | 1.000 |
| Unrelated | 1.000 | 1.000 | 1.000 |

This synthetic benchmark is a regression baseline, not Army-corpus certification.

## Visual system

- PS²E production logo embedded;
- Bell Labs cream-paper direction retained;
- thin Deep Slate Olive outlines;
- July Sanzo Wada source palette only, with derived blends;
- one authored stylesheet;
- contradiction highlighting uses Pompeian Red as a rule/marker, not a dark dashboard fill.

## Known limitations

- This remains a deterministic heuristic engine, not an embedding or entailment model.
- The ontologies require versioned human governance and Army terminology review.
- PDF paragraph recovery is limited by the quality of the PDF text layer.
- Scanned PDFs still require OCR outside the offline application.
- Browser persistence is not yet an enterprise corpus store.
- Candidate generation is context-blocked but not yet a Web Worker / IndexedDB architecture.
- The 12-document Army acceptance corpus still requires a human-labeled gold set.

## Release status

> **PS²E EDGE v0.6.0 — context-first semantic prototype.**

Approved for controlled evaluation and gold-set development. Not yet approved as an authoritative Army policy adjudication system.
