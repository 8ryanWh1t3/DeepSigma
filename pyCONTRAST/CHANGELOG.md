# Changelog

## 0.1.2

- Use one rule for status codes in pairs, comparisons and completeness checks.
- Report a changed evidence URI even when the ID stays the same.
- Reject ambiguous duplicate evidence and assumption IDs within an episode during comparison.

## 0.1.1

- Leave pairs with unobserved statuses unlabeled.
- Report added and missing outcome metrics.
- Suppress default patch proposals when there is no material difference.

## 0.1.0

- Initial deterministic Deep Sigma contrast engine.
- Episode, assumption, outcome, evidence, delta, and discriminating-factor models.
- Positive / negative / hard-negative pair generation.
- PATHFINDER comparable-episode adapter.
- RESONATOR semantic-finding adapter.
- CERPA governed handoff with no autonomous APPLY.
- DKO / DSAL-compatible projections.
- In-memory and JSONL stores.
- Optional embedding adapter protocol.
- CLI and examples.
- Unit-test baseline.
