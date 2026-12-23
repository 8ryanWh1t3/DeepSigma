"""Synthetic histories separate displacement from authority and closure."""
from copy import deepcopy

import pytest
from rdflib import Graph

from public_demo.ci8 import WEIGHTS, score_ci8
from public_demo.replay import HERE, example, replay


def drift_and_return():
    case = example()
    case["events"][2].update(intent="reindex", owner="curator", basis="ticket")
    case["events"][3].update(intent="restore catalog", owner="curator", basis="inventory")
    return case


def test_valid_history_below_threshold_closes():
    out = replay(example())
    assert out["status"] == "CLOSED"
    assert out["advisory"]["signal"] is False
    assert out["advisory"]["peak_displacement"] == 1
    assert out["advisory"]["receipt_ids"] == []


def test_return_to_baseline_preserves_advisory_without_side_effects():
    case = drift_and_return()
    graph = Graph().parse(HERE / "world.ttl", format="turtle")
    original, triples = deepcopy(case), set(graph)
    rows = {key: dict(cohort="demo", world_model="demo-v1", window="week",
                      complete=True, numerator=1, denominator=2, ceiling=1,
                      evidence_ids=[key]) for key in WEIGHTS}
    before = score_ci8(rows)
    out = replay(case, graph)
    assert out["status"] == "REVIEW" and out["authorizes_apply"] is False
    assert out["advisory"] == {
        "advisory_only": True, "signal": True, "threshold": 2,
        "peak_displacement": 2, "receipt_ids": ["r"],
        "limits": ["no_approval", "no_patch_execution", "no_baseline_reset", "no_ci8_change"],
    }
    assert out["receipts"][-1]["displacement"] == 0
    assert out["receipts"][-1]["coordinates"] == out["receipts"][0]["coordinates"]
    assert case == original and set(graph) == triples
    assert before["status"] == "MEASURED" and score_ci8(rows) == before
    assert replay(case, graph) == out


@pytest.mark.parametrize("fault", ["missing_observation", "same_source", "wrong_approver", "revoked"])
def test_hold_preserves_prior_signal(fault):
    case = drift_and_return()
    if fault == "missing_observation":
        del case["events"][6]["observed"]
    elif fault == "same_source":
        case["sources"]["observation"] = case["sources"]["inventory"]
    elif fault == "wrong_approver":
        case["events"][4]["actor"] = "operator"
    else:
        case["revoked_at"] = 5
    before = deepcopy(case)
    out = replay(case)
    assert out["status"] == "HOLD" and out["authorizes_apply"] is False
    assert out["advisory"]["signal"] is True
    assert out["advisory"]["receipt_ids"] == ["r"]
    assert case == before


def test_replay_does_not_approve_or_execute_a_proposed_patch():
    case = drift_and_return()
    case["events"] = case["events"][:4]
    before = deepcopy(case)
    out = replay(case)
    assert case == before and out["status"] == "HOLD"
    assert out["authorizes_apply"] is False and out["advisory"]["signal"] is True
    assert [r["stage"] for r in out["receipts"]] == ["CLAIM", "EVENT", "REVIEW", "PATCH"]


def test_no_bound_receipts_does_not_assert_absence_of_drift():
    out = replay({**example(), "accepted": False})
    assert out["status"] == "HOLD" and not out["receipts"]
    assert out["advisory"]["signal"] is None
    assert out["advisory"]["peak_displacement"] is None
    assert out["advisory"]["receipt_ids"] == []
