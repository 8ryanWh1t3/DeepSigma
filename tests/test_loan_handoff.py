"""Verify the fictional handoff at the source, scheduling and receipt boundaries."""
from copy import deepcopy
from dataclasses import replace

import pytest

from public_demo.feasibility import Revocation
from public_demo.loan_corrections import Entry
from public_demo.loan_handoff import audit, example, exhibition


def test_documented_cases():
    cases = example()
    for name, result in cases.items():
        assert result["synthetic"] and not result["authorizes_apply"]
        assert result["status"] == ("FEASIBLE" if name == "accepted" else "HOLD")
        assert result["required_minutes"] == 11
    assert cases["old_acceptance"]["holds"] == {"bowl": "missing or stale acceptance"}
    assert cases["same_curator"]["holds"] == {"tile": "no joint opening"}
    assert cases["short_budget"]["staff_shortfall"] == 1
    for key in ("old_acceptance", "same_curator", "short_budget"):
        assert cases[key]["slots"] == cases[key]["outcomes"] == {}
    assert cases["revoked"]["slots"] == cases["accepted"]["slots"]
    assert cases["revoked"]["outcomes"]["tile"]["status"] == "FEASIBLE"
    assert cases["revoked"]["outcomes"]["bowl"]["status"] == "HOLD"


def test_reconciliation_preserves_dissent_and_independent_source():
    batch = exhibition()
    bowl = batch["packets"][0]
    original = deepcopy(batch)
    result = audit(**batch)
    assert batch == original
    assert not bowl.history[1].finding.supports
    assert result["outcomes"]["bowl"]["active_at_intake"] == ["catalog", "lab2"]
    batch["packets"].reverse()
    assert audit(**batch) == result


@pytest.mark.parametrize("change", ["origin", "predecessor", "duplicate", "concurrent"])
def test_malformed_revision_is_rejected_before_scheduling(change):
    batch = exhibition()
    bowl = batch["packets"][0]
    catalog, first, last = bowl.history
    bad = {
        "origin": replace(last, finding=replace(last.finding, origin="other")),
        "predecessor": replace(last, replaces="unknown"),
        "duplicate": replace(last, key=first.key),
        "concurrent": replace(last, finding=replace(last.finding, received=first.finding.received)),
    }[change]
    batch["packets"][0] = replace(bowl, history=(catalog, first, bad))
    with pytest.raises(ValueError):
        audit(**batch)


@pytest.mark.parametrize("received, expected", [
    (True, "HOLD"), (3, "HOLD"), (4, "FEASIBLE"), (6, "FEASIBLE"), (7, "HOLD"),
])
def test_acceptance_must_follow_visible_correction_and_arrive_by_screen(received, expected):
    batch = exhibition()
    acceptance = replace(batch["acceptances"]["bowl"], received=received)
    batch["acceptances"]["bowl"] = acceptance
    batch["receipts"]["bowl"] = replace(batch["receipts"]["bowl"], acceptance=acceptance)
    assert audit(**batch)["status"] == expected


@pytest.mark.parametrize("change", ["missing", "other_grant", "same_key", "stale", "incomplete"])
def test_acceptance_binds_complete_active_reports_and_exact_grant(change):
    batch = exhibition()
    decisions = batch["acceptances"]
    a = decisions["bowl"]
    catalog, report = a.reports
    decisions["bowl"] = {
        "missing": None,
        "other_grant": replace(a, grant=decisions["tile"].grant),
        "same_key": replace(a, reports=(catalog, replace(report, finding=replace(
            report.finding, origin="different lab")))),
        "stale": replace(a, grant=replace(a.grant, expires=16)),
        "incomplete": replace(a, reports=(catalog,)),
    }[change]
    result = audit(**batch)
    assert result["holds"] == {"bowl": "missing or stale acceptance"}
    assert not result["slots"]


def test_genuine_acceptance_cannot_override_independent_dissent():
    batch = exhibition()
    bowl = batch["packets"][0]
    new = Entry("other", replace(bowl.history[1].finding, origin="studio", received=5))
    batch["packets"][0] = replace(bowl, history=(*bowl.history, new))
    a = batch["acceptances"]["bowl"]
    batch["acceptances"]["bowl"] = replace(a, reports=(*a.reports, new))
    assert audit(**batch)["holds"] == {"bowl": "conflicting evidence"}


@pytest.mark.parametrize("received", [7, 9, 11, 12])
def test_revisions_do_not_rewrite_the_intake_cost(received):
    batch = exhibition()
    bowl = batch["packets"][0]
    revision = Entry("lab3", replace(bowl.history[-1].finding, received=received), "lab2")
    batch["packets"][0] = replace(bowl, history=(*bowl.history, revision))
    result = audit(**batch)
    assert result["corrections"] == (2 if received == 7 else 1)
    assert result["status"] == ("HOLD" if received <= 11 else "FEASIBLE")
    assert bool(result["slots"]) == (received > 7)


def test_calendars_and_staff_budget_are_independent():
    for shared in (True, False):
        for budget in range(15):
            batch = exhibition(shared=shared)
            batch["budget"] = budget
            result = audit(**batch)
            assert result["staff_shortfall"] == max(0, 11 - budget)
            assert ("tile" in result["holds"]) == shared
            assert bool(result["slots"]) == (not shared and budget >= 11)
    assert audit(**exhibition())["slots"] == {
        "Ari": {"bowl": {"start": 7, "finish": 11}},
        "Bea": {"tile": {"start": 7, "finish": 11}},
    }


def test_same_curator_can_finish_sequential_reviews_at_the_deadline():
    batch = exhibition(shared=True)
    tile = batch["packets"][1]
    batch["packets"][1] = replace(tile, loan=replace(tile.loan, deadline=15),
                                  grant=replace(tile.grant, expires=16))
    accepted = replace(batch["acceptances"]["tile"], grant=batch["packets"][1].grant)
    batch["acceptances"]["tile"] = accepted
    receipt = batch["receipts"]["tile"]
    batch["receipts"]["tile"] = replace(receipt, acceptance=accepted,
                                         review=replace(receipt.review, start=11, finish=15))
    assert audit(**batch)["status"] == "FEASIBLE"


@pytest.mark.parametrize("when", [7, 9, 11, 12])
def test_revocation_observed_only_at_or_before_review_finish(when):
    batch = exhibition()
    bowl = batch["packets"][0]
    batch["packets"][0] = replace(bowl, revocations=(Revocation(when, when),))
    result = audit(**batch)
    assert result["status"] == ("HOLD" if when <= 11 else "FEASIBLE")
    assert bool(result["slots"]) == (when > 7)


@pytest.mark.parametrize("change", ["missing", "grant", "timestamp", "scope", "finish", "reports"])
def test_even_a_reserved_opening_requires_a_bound_receipt(change):
    batch = exhibition()
    r = batch["receipts"]["bowl"]
    a = r.acceptance
    batch["receipts"]["bowl"] = {
        "missing": None,
        "grant": replace(r, acceptance=replace(a, grant=replace(a.grant, effective=0))),
        "timestamp": replace(r, acceptance=replace(a, received=6)),
        "scope": replace(r, review=batch["receipts"]["tile"].review),
        "finish": replace(r, review=replace(r.review, finish=10)),
        "reports": replace(r, acceptance=replace(a, reports=a.reports[:1])),
    }[change]
    result = audit(**batch)
    assert result["holds"] == {"bowl": "missing or mismatched review receipt"}
    assert result["outcomes"]["tile"]["status"] == "FEASIBLE"


@pytest.mark.parametrize("error", ["alias", "duplicate", "intake", "unknown", "budget", "empty"])
def test_reject_ambiguous_batch_inputs(error):
    batch = exhibition()
    tile = batch["packets"][1]
    if error in {"alias", "duplicate", "intake"}:
        scope = replace(tile.loan.scope, reviewer=" ari " if error == "alias" else "Bea",
                        item="Bowl " if error == "duplicate" else "tile")
        loan = replace(tile.loan, scope=scope, intake=8 if error == "intake" else 7)
        batch["packets"][1] = replace(tile, loan=loan)
    elif error == "unknown":
        batch["receipts"]["comb"] = None
    elif error == "budget":
        batch["budget"] = True
    else:
        batch["packets"] = []
    with pytest.raises(ValueError):
        audit(**batch)
