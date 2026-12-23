from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence, TypeVar

from .models import (
    Assumption,
    ContrastResult,
    Delta,
    DiscriminatingFactor,
    Episode,
    EvidenceRef,
)
from .scorer import (
    _outcome_status,
    contrast_confidence,
    lexical_episode_similarity,
    metric_distance,
    normalize_text,
    structural_episode_similarity,
    weighted_similarity,
)


def _materiality_for_confidence_change(prior: float, current: float) -> float:
    return min(1.0, abs(prior - current))


_Record = TypeVar("_Record", Assumption, EvidenceRef)


def _index(records: Sequence[_Record], kind: str) -> dict[str, _Record]:
    """One record per ID per episode. A repeated ID would hide an earlier value."""
    index = {}
    for record in records:
        if record.id in index:
            raise ValueError(f"Duplicate {kind} ID in one episode: {record.id!r}")
        index[record.id] = record
    return index


def _delta(kind: str, key: str, prior: Any, current: Any, materiality: float, rationale: str) -> Delta:
    return Delta(
        kind=kind,
        key=key,
        prior=prior,
        current=current,
        materiality=round(max(0.0, min(1.0, materiality)), 6),
        rationale=rationale,
    )


@dataclass
class ContrastEngine:
    materiality_threshold: float = 0.20

    def compare(self, *, current_episode: Episode, prior_episode: Episode) -> ContrastResult:
        lexical = lexical_episode_similarity(current_episode, prior_episode)
        structural = structural_episode_similarity(current_episode, prior_episode)
        similarity = weighted_similarity(lexical, structural)

        assumption_deltas = self._compare_assumptions(prior_episode, current_episode)
        outcome_deltas = self._compare_outcomes(prior_episode, current_episode)
        evidence_deltas = self._compare_evidence(prior_episode, current_episode)
        metadata_deltas = self._compare_metadata(prior_episode, current_episode)

        all_deltas = assumption_deltas + outcome_deltas + evidence_deltas + metadata_deltas
        material = tuple(
            f"{d.kind}:{d.key} — {d.rationale}"
            for d in all_deltas
            if d.materiality >= self.materiality_threshold
        )
        factors = self._discriminating_factors(all_deltas, current_episode, prior_episode)
        confidence = contrast_confidence(current_episode, prior_episode, similarity)

        return ContrastResult(
            current_episode_id=current_episode.id,
            prior_episode_id=prior_episode.id,
            similarity=similarity,
            structural_similarity=round(structural, 6),
            lexical_similarity=round(lexical, 6),
            assumption_deltas=tuple(assumption_deltas),
            outcome_deltas=tuple(outcome_deltas),
            evidence_deltas=tuple(evidence_deltas),
            metadata_deltas=tuple(metadata_deltas),
            material_differences=material,
            discriminating_factors=tuple(factors),
            confidence=confidence,
            advisory_only=True,
        )

    def _compare_assumptions(self, prior: Episode, current: Episode) -> list[Delta]:
        before = _index(prior.assumptions, "assumption")
        after = _index(current.assumptions, "assumption")
        deltas: list[Delta] = []
        for key in sorted(before.keys() | after.keys()):
            p, c = before.get(key), after.get(key)
            if p is None:
                deltas.append(_delta(
                    "ASSUMPTION_ADDED", key, None, c.statement, 0.70,
                    "A new assumption entered the current episode."
                ))
                continue
            if c is None:
                deltas.append(_delta(
                    "ASSUMPTION_REMOVED", key, p.statement, None, 0.80,
                    "A prior load-bearing assumption is absent from the current episode."
                ))
                continue

            text_changed = normalize_text(p.statement) != normalize_text(c.statement)
            status_changed = p.status != c.status
            confidence_change = _materiality_for_confidence_change(p.confidence, c.confidence)
            expiry_changed = p.expires_at != c.expires_at

            if text_changed:
                deltas.append(_delta(
                    "ASSUMPTION_TEXT_CHANGED", key, p.statement, c.statement, 0.85,
                    "The meaning of a shared assumption changed."
                ))
            if status_changed:
                deltas.append(_delta(
                    "ASSUMPTION_STATUS_CHANGED", key, p.status, c.status, 0.90,
                    "The lifecycle state of a shared assumption changed."
                ))
            if confidence_change > 0:
                deltas.append(_delta(
                    "ASSUMPTION_CONFIDENCE_CHANGED", key, p.confidence, c.confidence,
                    confidence_change,
                    "Confidence in the assumption changed."
                ))
            if expiry_changed:
                deltas.append(_delta(
                    "ASSUMPTION_EXPIRY_CHANGED", key, p.expires_at, c.expires_at, 0.55,
                    "The assumption validity horizon changed."
                ))
        return deltas

    def _compare_outcomes(self, prior: Episode, current: Episode) -> list[Delta]:
        previous, observed = _outcome_status(prior), _outcome_status(current)
        deltas: list[Delta] = []
        if previous is None and observed is not None:
            deltas.append(_delta("OUTCOME_ADDED", "outcome", None, observed, 0.70,
                                 "The current episode contains an observed outcome."))
        elif observed is None and previous is not None:
            deltas.append(_delta("OUTCOME_MISSING", "outcome", previous, None, 0.85,
                                 "The current episode lacks a previously observed status."))
        elif previous != observed:
            deltas.append(_delta(
                "OUTCOME_STATUS_CHANGED", "status",
                previous, observed, 1.0,
                "The observed outcome class changed."
            ))
        # A whole outcome appearing or disappearing is a single existing signal.
        if deltas and (prior.outcome is None or current.outcome is None):
            return deltas
        # A blank status can still be accompanied by measurements or a narrative.
        before = prior.outcome.metrics if prior.outcome else {}
        after = current.outcome.metrics if current.outcome else {}
        for key in sorted(before.keys() - after.keys()):
            deltas.append(_delta(
                "OUTCOME_METRIC_MISSING", key, before[key], None, 0.85,
                "A previously observed measurement is missing.",
            ))
        for key in sorted(after.keys() - before.keys()):
            deltas.append(_delta(
                "OUTCOME_METRIC_ADDED", key, None, after[key], 0.70,
                "A new measurement is available.",
            ))
        # Compare values only for measurements observed in both episodes.
        distance = metric_distance(before, after)
        if distance > 0:
            deltas.append(_delta(
                "OUTCOME_METRICS_CHANGED", "metrics",
                dict(before), dict(after), distance,
                "Outcome measurements changed."
            ))
        old_text = prior.outcome.summary if prior.outcome else ""
        new_text = current.outcome.summary if current.outcome else ""
        if normalize_text(old_text) != normalize_text(new_text):
            deltas.append(_delta(
                "OUTCOME_SUMMARY_CHANGED", "summary",
                old_text, new_text, 0.40,
                "The outcome narrative changed."
            ))
        return deltas

    def _compare_evidence(self, prior: Episode, current: Episode) -> list[Delta]:
        p = _index(prior.evidence, "evidence")
        c = _index(current.evidence, "evidence")
        deltas: list[Delta] = []
        for key in sorted(p.keys() | c.keys()):
            before, after = p.get(key), c.get(key)
            if before is None:
                deltas.append(_delta(
                    "EVIDENCE_ADDED", key, None, after.uri or after.id, 0.60,
                    "New evidence was introduced."
                ))
            elif after is None:
                deltas.append(_delta(
                    "EVIDENCE_REMOVED", key, before.uri or before.id, None, 0.65,
                    "Previously available evidence is absent."
                ))
            else:
                if before.uri != after.uri:
                    deltas.append(_delta(
                        "EVIDENCE_URI_CHANGED", key, before.uri, after.uri, 0.85,
                        "The same evidence ID refers to a different source URI."
                    ))
                if before.supports != after.supports:
                    deltas.append(_delta(
                        "EVIDENCE_STANCE_CHANGED", key, before.supports, after.supports, 0.95,
                        "The same evidence changed from supporting to contradicting, or vice versa."
                    ))
                if before.weight != after.weight:
                    deltas.append(_delta(
                        "EVIDENCE_WEIGHT_CHANGED", key, before.weight, after.weight,
                        abs(before.weight - after.weight),
                        "The assessed strength of shared evidence changed."
                    ))
        return deltas

    def _compare_metadata(self, prior: Episode, current: Episode) -> list[Delta]:
        deltas: list[Delta] = []
        for key in sorted(set(prior.metadata) | set(current.metadata)):
            p = prior.metadata.get(key)
            c = current.metadata.get(key)
            if p != c:
                deltas.append(_delta(
                    "CONTEXT_CHANGED", key, p, c, 0.45,
                    "A contextual variable differs between the episodes."
                ))
        return deltas

    def _discriminating_factors(
        self,
        deltas: list[Delta],
        current: Episode,
        prior: Episode,
    ) -> list[DiscriminatingFactor]:
        ranked = sorted(
            (d for d in deltas if d.materiality >= self.materiality_threshold),
            key=lambda x: (-x.materiality, x.kind, x.key),
        )
        current_evidence = tuple(sorted(e.id for e in current.evidence))
        prior_evidence = tuple(sorted(e.id for e in prior.evidence))
        evidence_ids = tuple(sorted(set(current_evidence) | set(prior_evidence)))

        return [
            DiscriminatingFactor(
                key=f"{d.kind}:{d.key}",
                description=d.rationale,
                weight=d.materiality,
                evidence_ids=evidence_ids,
            )
            for d in ranked[:12]
        ]
