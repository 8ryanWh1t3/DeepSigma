# POLY POLICY SEMANTIC SIMILARITY ENGINE
## Claude EDGE Package

Version: 0.1.0
Purpose: Load policy documents, decompose them into semantic units, compare meaning across documents, and produce a policy relationship graph.

Core principle:

> We are not comparing documents. We are comparing the policy meaning contained inside them.

## Semantic hierarchy

DOCUMENT
→ SECTION
→ PARAGRAPH
→ SENTENCE GROUP
→ SENTENCE
→ POLICY ELEMENTS
→ RELATIONSHIPS
→ FINDINGS
→ GRAPH

## Policy elements

Each sentence is normalized into:

- Actor
- Action
- Object
- Condition
- Authority
- Constraint
- Outcome
- Timing
- Scope
- Exception
- Evidence
- Source citation

## Relationship classes

- DUPLICATE
- EQUIVALENT
- OVERLAPPING
- REFINING
- EXTENDING
- RESTRICTING
- CONTRADICTING
- SUPERSEDING
- IMPLEMENTING
- EXEMPTING
- DEPENDENT_ON
- UNRELATED

## Required outputs

1. Parsed document inventory
2. Paragraph and sentence-group semantic units
3. Sentence-level policy claims
4. Pairwise similarity records
5. Contradiction and gap findings
6. Policy relationship graph
7. Human-review queue
8. Exportable JSONL, CSV, and GraphML-compatible edge list
