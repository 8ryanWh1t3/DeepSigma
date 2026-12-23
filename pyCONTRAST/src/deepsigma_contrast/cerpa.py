from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from .models import ContrastResult


@dataclass(frozen=True)
class CerpaHandoff:
    claim: str
    event: str
    review: dict[str, Any]
    patch: dict[str, Any]
    apply_status: str = "PENDING_AUTHORITY"
    authoritative: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def to_cerpa_handoff(
    result: ContrastResult,
    *,
    claim: str | None = None,
    proposed_patch: str | None = None,
) -> CerpaHandoff:
    """
    Convert contrast findings into a governed CERPA handoff.

    This function deliberately does not APPLY anything.
    Human / institutional authority must evaluate and authorize a patch.
    """
    top = [f.description for f in result.discriminating_factors[:5]]
    if result.material_differences:
        default_claim = (
            f"Episode {result.current_episode_id} materially differs from "
            f"{result.prior_episode_id} in the recorded comparison."
        )
        default_patch = "Review discriminating factors and determine whether governed knowledge requires change."
    else:
        default_claim = (
            f"No material difference detected between episodes "
            f"{result.current_episode_id} and {result.prior_episode_id} in the available data."
        )
        default_patch = None
    proposal = proposed_patch or default_patch
    event = (
        f"Contrast generated with similarity={result.similarity:.3f} "
        f"and confidence={result.confidence:.3f}."
    )
    review = {
        "material_differences": list(result.material_differences),
        "discriminating_factors": top,
        "advisory_only": True,
    }
    patch = {
        "proposal": proposal,
        "status": "PROPOSED" if proposal else "NO_PROPOSAL",
        "requires_authority": True,
    }
    return CerpaHandoff(
        claim=claim or default_claim,
        event=event,
        review=review,
        patch=patch,
        apply_status="PENDING_AUTHORITY",
        authoritative=False,
    )
