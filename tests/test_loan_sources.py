"""Boundary tests for the fictional museum's submission check."""
from copy import deepcopy
from dataclasses import replace
from itertools import permutations, product

import pytest

from public_demo.feasibility import Revocation
from public_demo.loan_corrections import Entry
from public_demo.loan_handoff import audit, exhibition
from public_demo.loan_sources import example, records, screen


def test_documented_cases_are_advisory_only():
    outcomes = example()
    for name, r in outcomes.items():
        assert r["synthetic"] and not r["authorizes_apply"]
        assert r["status"] == ("READY" if name == "on_time" else "HOLD")
        assert r["required_minutes"] == (10 if name == "objection" else 11)
    assert outcomes["objection"]["holds"]["bowl"] == "conflicting evidence"
    assert outcomes["old_confirmation"]["holds"] == {"bowl": "missing source confirmation"}
    assert outcomes["copied_report"]["holds"] == {"tile": "independent sources required"}
    for key in ("objection", "old_confirmation", "copied_report"):
        assert outcomes[key]["desk"] == {} and outcomes[key]["desk_shortfall"] is None
    assert outcomes["late_return"]["desk_shortfall"] == 1
    assert outcomes["late_return"]["staff_shortfall"] == 0
    assert outcomes["short_budget"]["staff_shortfall"] == 1
    assert outcomes["short_budget"]["desk_shortfall"] == 0
    assert outcomes["on_time"]["desk"] == {
        "bowl": {"ready": 4, "start": 4, "finish": 6},
        "tile": {"ready": 2, "start": 2, "finish": 3},
    }
    assert outcomes["on_time"]["required_minutes"] == audit(**exhibition())["required_minutes"]


def test_history_survives_and_order_cannot_change_the_result():
    batch = records()
    original = deepcopy(batch)
    result = screen(**batch)
    assert batch == original and not batch["packets"][0].history[1].finding.supports
    batch["packets"].reverse()
    batch["confirmations"]["bowl"] = tuple(reversed(batch["confirmations"]["bowl"]))
    assert screen(**batch) == result


@pytest.mark.parametrize("issue", [
    "root", "reviewer", "blank", "judgment", "origin", "different_item", "predecessor",
    "early", "expired", "tie", "missing", "duplicate", "copied", "new_root",
])
def test_a_complete_looking_journal_can_still_block_submission(issue):
    batch = records()
    journal = batch["confirmations"]
    catalog, original, amended = journal["bowl"]
    report = amended.report
    bad = {
        "root": replace(catalog, root=" EXAM "),
        "reviewer": replace(catalog, root="Ari "),
        "blank": replace(catalog, root=" "),
        "judgment": replace(amended, report=replace(
            report, finding=replace(report.finding, supports=False))),
        "origin": replace(amended, report=replace(
            report, finding=replace(report.finding, origin="annex"))),
        "different_item": journal["tile"][0],
        "predecessor": replace(amended, report=replace(report, replaces=None)),
        "early": replace(amended, received=3),
        "expired": replace(amended, expires=4),
        "tie": replace(amended, expires=11),
        "new_root": replace(amended, root="annex"),
    }
    if issue in ("root", "reviewer", "blank", "different_item"):
        journal["bowl"] = (bad[issue], original, amended)
    elif issue == "missing":
        del journal["bowl"]
    elif issue == "duplicate":
        journal["bowl"] += (amended,)
    elif issue == "copied":
        journal["bowl"] = (catalog, original, replace(original, received=4))
    else:
        journal["bowl"] = (catalog, original, bad[issue])
    result = screen(**batch)
    assert result["status"] == "HOLD" and set(result["holds"]) == {"bowl"}
    assert result["required_minutes"] == 11 and not result["desk"]


def test_superseded_objection_may_expire_before_the_review():
    batch = records()
    catalog, old, current = batch["confirmations"]["bowl"]
    batch["confirmations"]["bowl"] = (catalog, replace(old, expires=3), current)
    assert screen(**batch)["status"] == "READY"


@pytest.mark.parametrize("change", ["grant", "old_revision", "missing", "late", "different_curator"])
def test_acceptance_must_cover_this_grant_and_the_confirmed_reports(change):
    batch = records()
    bowl = batch["packets"][0]
    accepted = batch["acceptances"]["bowl"]
    batch["acceptances"]["bowl"] = {
        "grant": replace(accepted, grant=replace(accepted.grant, expires=16)),
        "old_revision": replace(accepted, reports=bowl.history[:2]),
        "missing": None,
        "late": replace(accepted, received=7),
        "different_curator": batch["acceptances"]["tile"],
    }[change]
    result = screen(**batch)
    assert result["holds"] == {"bowl": "curator must accept the confirmed reports"}
    assert result["status"] == "HOLD"


def test_accepted_grant_cannot_be_reused_for_another_purpose():
    batch = records()
    bowl = batch["packets"][0]
    grant = replace(bowl.grant, scope=replace(bowl.loan.scope, purpose="study"))
    batch["packets"][0] = replace(bowl, grant=grant)
    batch["acceptances"]["bowl"] = replace(batch["acceptances"]["bowl"], grant=grant)
    assert screen(**batch)["holds"] == {"bowl": "missing or out-of-scope grant"}


@pytest.mark.parametrize("at, reason", [
    (6, "curator must accept the confirmed reports"), (7, "missing source confirmation")
])
def test_later_confirmation_cannot_repair_an_old_acceptance_or_screen(at, reason):
    batch = records()
    catalog, source = batch["confirmations"]["tile"]
    batch["confirmations"]["tile"] = (catalog, replace(source, received=at))
    assert screen(**batch)["holds"] == {"tile": reason}


@pytest.mark.parametrize("received, effective, status", [
    (6, 11, "HOLD"), (6, 12, "READY"), (7, 11, "READY"),
])
def test_known_revocation_through_earliest_finish_including_ties(received, effective, status):
    batch = records()
    batch["packets"][0] = replace(batch["packets"][0],
                                  revocations=(Revocation(received, effective),))
    assert screen(**batch)["status"] == status
    handoff = exhibition()
    handoff["packets"] = batch["packets"]
    assert audit(**handoff)["status"] == ("HOLD" if effective <= 11 else "FEASIBLE")


def test_later_objection_cannot_change_the_submission_but_blocks_the_handoff():
    batch = records()
    bowl = batch["packets"][0]
    change = Entry("lab3", replace(bowl.history[-1].finding, supports=False, received=7), "lab2")
    batch["packets"][0] = replace(bowl, history=(*bowl.history, change))
    assert screen(**batch) == screen(**records())
    result = audit(**{**exhibition(), "packets": batch["packets"]})
    assert result["status"] == "HOLD" and result["required_minutes"] == 12


def test_desk_finish_matches_exhaustive_search_and_budget_is_independent():
    for bowl, tile, extra in product((4, 5), range(2, 6), range(3)):
        batch = records()
        batch["packets"][1] = replace(batch["packets"][1], preparation=1 + extra)
        for item, arrival in (("bowl", bowl), ("tile", tile)):
            *before, record = batch["confirmations"][item]
            batch["confirmations"][item] = (*before, replace(record, received=arrival))
        finishes = []
        for order in permutations(((bowl, 2), (tile, 1 + extra))):
            cursor = 0
            for ready, cost in order:
                cursor = max(cursor, ready) + cost
            finishes.append(cursor)
        for budget in (0, 10, 11, 12, 13):
            batch["budget"] = budget
            result = screen(**batch)
            assert max(row["finish"] for row in result["desk"].values()) == min(finishes)
            assert result["desk_shortfall"] == max(0, min(finishes) - 6)
            assert result["staff_shortfall"] == max(0, 11 + extra - budget)
            assert (result["status"] == "READY") == (budget >= 11 + extra and min(finishes) <= 6)


@pytest.mark.parametrize("issue", ["duplicate", "extra", "budget", "stamp", "screen", "empty"])
def test_invalid_submissions_raise(issue):
    batch = records()
    if issue == "duplicate":
        batch["packets"].append(batch["packets"][0])
    elif issue == "extra":
        batch["confirmations"]["lamp"] = ()
    elif issue == "budget":
        batch["budget"] = True
    elif issue == "stamp":
        batch["confirmations"]["tile"] = (replace(batch["confirmations"]["tile"][0], received=True),)
    elif issue == "screen":
        batch["screened_at"] = 7
    else:
        batch["packets"] = []
    with pytest.raises(ValueError):
        screen(**batch)
