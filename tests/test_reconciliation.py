"""Regression tests for the two score contracts and a synthetic decision history."""
from copy import deepcopy

import pytest
from rdflib import Graph, Literal

from core.scoring import CoherenceScorer
from public_demo.ci8 import WEIGHTS, score_ci8
from public_demo.replay import EX, HERE, example, replay


def test_legacy_score_stays_labeled():
    report = CoherenceScorer().score()
    assert report.overall_score == 52.5
    assert report.metadata["formula"] == "core_diagnostic_4_legacy"
    assert not report.metadata["organizational_ci"]
    assert len(report.metadata["fallbacks"]) == 4


def test_weights_are_snapshotted():
    weights = dict(CoherenceScorer.DEFAULT_WEIGHTS)
    scorer = CoherenceScorer(weights=weights)
    weights["drift_control"] = 1
    assert scorer.score().overall_score == 52.5


@pytest.mark.parametrize("override", [{}, {"drift_control": 1}, {"other": 0}, {"drift_control": -1},
                                     {"drift_control": True}, {"drift_control": float("nan")},
                                     {"drift_control": float("inf")}])
def test_invalid_weights_rejected(override):
    with pytest.raises(ValueError):
        CoherenceScorer(weights=override).score()
    if override:
        with pytest.raises(ValueError):
            CoherenceScorer(weights={**CoherenceScorer.DEFAULT_WEIGHTS, **override}).score()


def measures():
    amounts = {
        "drift_velocity": (2, 10, 1), "decision_coverage": (9, 10, None),
        "assumption_health": (8, 10, None), "contradiction_rate": (1, 1000, 10),
        "provenance_coverage": (10, 10, None), "loop_closure": (8, 10, None),
        "patch_latency": (6, 2, 10), "calibration": (1, 10, None),
    }
    return {k: dict(cohort="demo", window="2026-Q3", world_model="demo-v1", complete=True,
                    evidence_ids=["record-" + k], numerator=n, denominator=d, ceiling=c)
            for k, (n, d, c) in amounts.items()}


def test_eight_measures():
    result = score_ci8(measures())
    assert result["formula"] == "organizational_ci_8_v1"
    assert result["total"] == 84.5
    assert result["scores"]["contradiction_rate"] == 90
    assert result["scores"]["patch_latency"] == 70
    assert not result["authorizes_apply"]


@pytest.mark.parametrize("name", WEIGHTS)
def test_each_measure_required(name):
    data = measures()
    del data[name]
    assert score_ci8(data)["total"] is None


@pytest.mark.parametrize("bad", [dict(window="other"), dict(world_model="x"), dict(cohort="x"),
                                 dict(evidence_ids=[]), dict(evidence_ids=[" "]), dict(complete=1),
                                 dict(complete=False), dict(denominator=0), dict(numerator=True),
                                 dict(numerator=-1), dict(numerator=float("nan")), dict(ceiling=None)])
def test_measurement_provenance_and_domain(bad):
    data = measures()
    data["patch_latency"].update(bad)
    assert score_ci8(data)["status"] == "WITHHELD"


def test_synthetic_history():
    case = example()
    before = deepcopy(case)
    out = replay(case)
    assert case == before
    assert out["status"] == "CLOSED" and not out["authorizes_apply"]
    assert out["receipts"][-1]["previous"] == "v"
    assert replay(case) == out


@pytest.mark.parametrize("update", [dict(accepted=False), dict(conflict=True), dict(run="other"),
                                    dict(policy="wrong"), dict(backup="operator"), dict(expires=6),
                                    dict(revoked_at=5), dict(deadline=5), dict(sources={})])
def test_hold(update):
    assert replay({**example(), **update})["status"] == "HOLD"


@pytest.mark.parametrize("index,change", [(0, dict(intent="changed")), (4, dict(actor="operator")),
                                           (5, dict(hour=4)), (5, dict(patch="other")),
                                           (6, dict(actor="operator")), (6, dict(verified=1)),
                                           (6, dict(observed="")), (7, dict(record=""))])
def test_reject_changed_event(index, change):
    case = example()
    case["events"][index].update(change)
    assert replay(case)["status"] == "HOLD"


def test_distinct_ids_do_not_guarantee_independent_sources():
    case = example()
    case["sources"]["observation"] = case["sources"]["inventory"]
    assert replay(case)["status"] == "HOLD"


def test_apply_is_not_closure():
    case = example()
    case["events"] = case["events"][:6]
    assert replay(case)["status"] == "HOLD"


def test_gradual_drift_survives_return_to_baseline():
    case = example()
    case["events"][2].update(intent="reindex", owner="curator", basis="ticket")
    case["events"][3].update(intent="restore catalog", owner="curator", basis="inventory")
    out = replay(case)
    assert out["status"] == "REVIEW"
    assert [(r["step"], r["displacement"]) for r in out["receipts"][:4]] == [
        (0, 0), (1, 1), (1, 2), (2, 0)]


def test_ambiguous_role_binding():
    graph = Graph().parse(HERE / "world.ttl", format="turtle")
    graph.add((EX.grant, EX.verifier, Literal("operator")))
    assert replay(example(), graph)["status"] == "HOLD"

