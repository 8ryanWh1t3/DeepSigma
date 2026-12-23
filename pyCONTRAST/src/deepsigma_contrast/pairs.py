from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Iterable

from .models import Episode
from .scorer import lexical_episode_similarity, structural_episode_similarity, weighted_similarity


@dataclass(frozen=True)
class EpisodePair:
    left_id: str
    right_id: str
    relation: str
    similarity: float
    rationale: str


def _outcome_status(e: Episode) -> str | None:
    if e.outcome is None or not e.outcome.status:
        return None
    return e.outcome.status.strip() or None


def generate_pairs(
    episodes: Iterable[Episode],
    *,
    positive_threshold: float = 0.72,
    hard_negative_threshold: float = 0.50,
) -> list[EpisodePair]:
    items = list(episodes)
    pairs: list[EpisodePair] = []
    for left, right in combinations(items, 2):
        sim = weighted_similarity(
            lexical_episode_similarity(left, right),
            structural_episode_similarity(left, right),
        )
        left_status = _outcome_status(left)
        right_status = _outcome_status(right)

        if left_status is None or right_status is None:
            relation = "UNLABELED"
            rationale = "Two observed outcome statuses are required to label this pair."
        elif sim >= positive_threshold and left_status == right_status:
            relation = "POSITIVE"
            rationale = "Episodes are highly similar and share the same observed outcome."
        elif sim >= hard_negative_threshold and left_status != right_status:
            relation = "HARD_NEGATIVE"
            rationale = "Episodes are similar but diverge in outcome; high-value contrast candidate."
        else:
            relation = "NEGATIVE"
            rationale = "Episodes are not sufficiently aligned to form a controlled positive pair."

        pairs.append(EpisodePair(left.id, right.id, relation, sim, rationale))
    return pairs
