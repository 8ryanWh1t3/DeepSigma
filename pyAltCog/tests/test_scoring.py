import json
from dataclasses import replace

import pytest

from pyaltcog import AltCogEngine, CandidateScore, MaturityState, ProvenanceRef
from pyaltcog.cli import _candidate_from_dict
from pyaltcog.models import AltCogCandidatePacket, EvidenceItem, Prediction
from pyaltcog.scoring import PromotionPolicy, operational_readiness, score_candidate
from pyaltcog.serde import canonical_json


def complete_candidate():
    return AltCogCandidatePacket(
        id="ACP-1", stream_id="S", cluster_id="ECC-1", dominant_model="random noise",
        hypothesis="handoff mechanism", created_at="t", signal_ids=["FSR-1"],
        evidence=[EvidenceItem(id="E1", statement="repeat", source="log", confidence=0.9)],
        predictions=[Prediction(variable="rate", dominant_expected="flat", alternative_expected="rise")],
        falsification_conditions=["rate remains flat"], mission_relevance=0.9,
        owner="team", revisit_trigger="next event",
    )


def test_complete_candidate_scores_high():
    c = complete_candidate()
    score = score_candidate(c)
    assert score.total >= 0.7
    assert score.evidence == 0.9


def test_missing_evidence_blocks_operational():
    c = complete_candidate()
    c.evidence = []
    c.score = score_candidate(c)
    ready, reasons = operational_readiness(c)
    assert not ready
    assert "evidence confidence below threshold" in reasons


def test_missing_owner_blocks_operational():
    c = complete_candidate()
    c.owner = ""
    c.score = score_candidate(c)
    ready, reasons = operational_readiness(c)
    assert not ready
    assert "owner missing" in reasons


def test_withdrawn_evidence_blocks_cached_promotion():
    engine = AltCogEngine()
    c = engine.score(complete_candidate())
    c.evidence.clear()
    assert not engine.readiness(c)[0]
    engine.promote_if_ready(c)
    assert c.maturity == MaturityState.AC5_SCORED_ALTERNATIVE
    assert "evidence confidence below threshold" in c.metadata["promotion_blockers"]

    # Even a passing replacement score needs to be recorded before promotion.
    c.evidence.append(EvidenceItem("E2", "verified independently", "log2", confidence=0.8))
    assert not engine.readiness(c)[0]
    engine.score(c)
    engine.promote_if_ready(c)
    assert c.maturity == MaturityState.AC6_OPERATIONAL_ALTERNATIVE
    assert "promotion_blockers" not in c.metadata
    assert engine.ledger.verify()


def test_same_prediction_not_discriminating():
    c = complete_candidate()
    c.predictions = [Prediction(variable="x", dominant_expected="same", alternative_expected="same")]
    c.score = score_candidate(c)
    ready, reasons = operational_readiness(c)
    assert not ready
    assert "prediction does not discriminate" in reasons


def test_custom_threshold_can_block():
    c = complete_candidate()
    c.score = score_candidate(c)
    ready, _ = operational_readiness(c, PromotionPolicy(minimum_total=0.99))
    assert not ready


@pytest.mark.parametrize("change", [
    {"source": "another log"},
    {"id": "E2"},
    {"statement": "new observation"},
    {"provenance": [ProvenanceRef("log", locator="page 2")]},
])
def test_same_total_requires_rescoring_changed_evidence(change):
    engine = AltCogEngine()
    c = engine.score(complete_candidate())
    original = c.score
    c.evidence[0] = replace(c.evidence[0], **change)
    assert score_candidate(c).total == original.total == 0.91
    assert not engine.readiness(c)[0]
    engine.promote_if_ready(c)
    assert c.maturity == MaturityState.AC5_SCORED_ALTERNATIVE
    assert any("stale" in reason for reason in c.metadata["promotion_blockers"])
    engine.score(c)
    engine.promote_if_ready(c)
    assert c.maturity == MaturityState.AC6_OPERATIONAL_ALTERNATIVE
    assert c.score.input_sha256 != original.input_sha256
    assert [event.payload["input_sha256"] for event in engine.ledger.events] == [
        original.input_sha256, c.score.input_sha256, c.score.input_sha256,
    ]
    assert engine.ledger.verify()


def test_serialized_score_preserves_binding_but_legacy_scores_require_rescoring():
    c = complete_candidate()
    c.evidence[0].provenance.append(ProvenanceRef("log", metadata={"run": 2, "page": 1}))
    engine = AltCogEngine()
    engine.score(c)
    data = json.loads(canonical_json(c))
    restored = _candidate_from_dict(data)
    restored.score = CandidateScore(**data["score"])
    assert engine.readiness(restored) == (True, [])
    restored.evidence[0].provenance[0]["metadata"]["run"] = 3
    assert not engine.readiness(restored)[0]
    data["score"].pop("input_sha256")
    c.score = CandidateScore(**data["score"])
    assert not engine.readiness(c)[0]
    assert engine.readiness(engine.score(c)) == (True, [])


@pytest.mark.parametrize("variable,dominant,alternative", [
    ("rate", "flat", " FLAT "),
    ("rate", "no change", "no\t  change"),
    ("rate", "flat", "ＦＬＡＴ"),
    ("rate", "flat", ""),
    ("rate", "  ", "rise"),
    (" ", "flat", "rise"),
])
def test_nondiscriminating_prediction_cannot_pass_on_total(variable, dominant, alternative):
    engine = AltCogEngine()
    c = complete_candidate()
    c.predictions = [Prediction(variable, dominant, alternative)]
    engine.score(c)
    assert c.score.total == 0.75
    assert c.score.distinct_prediction == 0
    engine.promote_if_ready(c)
    assert c.maturity == MaturityState.AC5_SCORED_ALTERNATIVE
    assert "prediction does not discriminate" in c.metadata["promotion_blockers"]


def test_one_distinct_prediction_is_sufficient():
    c = complete_candidate()
    c.predictions.insert(0, Prediction("rate", "flat", " FLAT "))
    c.score = score_candidate(c)
    assert c.score.distinct_prediction == 1
    assert operational_readiness(c) == (True, [])
