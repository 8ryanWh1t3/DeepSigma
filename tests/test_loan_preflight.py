"""Check source timing, paid work and shared openings against the museum schedule."""
from copy import deepcopy
from dataclasses import replace
from itertools import product

import pytest

from public_demo.feasibility import Revocation
from public_demo.loan_pair import pair
from public_demo.loan_preflight import example, preflight
from public_demo.loan_reading import Note


PHOTO = Note("lab", "photo", 4, "continuous")
SKETCH = Note("curator", "sketch", 5, "unbroken")


def run(*extra, drawing=SKETCH, fixed=None, **changes):
    args = {**pair(), "budget": 14, **changes}
    return preflight(args, [PHOTO, drawing, *extra], canceled={"courier": 5}, fixed_stock=fixed)


def test_moving_stock_work_protects_the_full_slot_without_a_price_cut():
    rows = example()
    assert [name for name, r in rows.items() if r["status"] == "CONSISTENT"] == ["flexible"]
    assert all(r["required_minutes"] == 14 and r["synthetic"] and not r["authorizes_apply"]
               for r in rows.values())
    assert rows["fixed"]["issues"] == {"calendar": "no common opening"}
    clear = rows["flexible"]
    assert clear["stock"] == {"reviewer": "Ari", "start": 7, "finish": 8}
    joint = clear["replay"]["joint"]
    assert joint["reservation"] == {"start": 8, "finish": 12}
    assert joint["source"]["required_minutes"] == 11
    assert run(fixed=7) == run()


def test_fixed_stock_conflict_stops_before_reserving_an_otherwise_free_lamp_slot():
    row = example()["stock_conflict"]
    assert row["status"] == "HOLD"
    assert row["issues"] == {"stock": "stock check overlaps another booking"}
    assert row["stock"] is row["replay"] is None
    assert row["required_minutes"] == 14


def test_both_curators_need_the_minute_before_submission():
    for who in ("Ari", "Bea"):
        for interval, held in [((4, 5), False), ((5, 6), True), ((6, 7), False)]:
            row = run(calendars={**pair()["calendars"], who: [interval]})
            assert (row["status"] == "HOLD") == held
            assert ("preflight" in row["issues"]) == held


def test_late_sketch_cannot_backfill_preflight():
    late = example()["late_sketch"]
    assert late["preflight"]["issues"] == ["need two independent observations"]
    assert late["submission"]["issues"] == []
    assert late["stock"] is late["replay"] is None


@pytest.mark.parametrize("drawing", [replace(SKETCH, origin=" PHOTO "),
                                     replace(SKETCH, words="line"), replace(SKETCH, item="tile")])
def test_two_senders_may_still_leave_a_question_open(drawing):
    row = run(drawing=drawing)
    assert row["status"] == "HOLD" and "reading" in row["issues"]


@pytest.mark.parametrize("item", ["bowl", "tile"])
def test_even_a_valid_acceptance_at_submission_can_be_too_late(item):
    accepted = pair()["acceptances"]
    accepted[item] = replace(accepted[item], received=6)
    row = run(acceptances=accepted)
    assert item in row["issues"]["records"]["preflight"]
    assert not row["issues"]["records"]["submission"]
    assert row["stock"] is row["replay"] is None


@pytest.mark.parametrize("fault", ["scope", "stale", "expiry", "missing"])
def test_authority_and_confirmation_checks_precede_any_reservation(fault):
    batch = pair()
    bowl, tile = batch["packets"]
    if fault == "scope":
        batch["packets"] = [replace(bowl, grant=tile.grant), tile]
    elif fault == "stale":
        batch["acceptances"]["bowl"] = replace(batch["acceptances"]["bowl"], reports=bowl.history[:2])
    elif fault == "expiry":
        catalog, lab = batch["confirmations"]["tile"]
        batch["confirmations"]["tile"] = (catalog, replace(lab, expires=12))
    else:
        del batch["acceptances"]["tile"]
    row = run(**dict(batch, budget=14))
    assert row["status"] == "HOLD" and row["replay"] is None
    assert ("coverage" if fault == "expiry" else "records") in row["issues"]


@pytest.mark.parametrize("received", [4, 5, 6, 7, 8, 10, 12, 13])
def test_revocation_at_completion_changes_only_checkpoints_that_can_see_it(received):
    bowl, tile = pair()["packets"]
    row = run(packets=[replace(bowl, revocations=(Revocation(received, 12),)), tile])
    assert ("coverage" in row["issues"]) == (received <= 6)
    assert (row["stock"] is None) == (received <= 6)
    assert (row["status"] == "HOLD") == (received <= 12)
    if received > 6:
        assert row["replay"]["joint"]["reservation"] == {"start": 8, "finish": 12}


@pytest.mark.parametrize("received", [5, 6, 8, 12, 13])
def test_canceled_reply_matters_through_the_last_minute(received):
    row = run(Note("courier", "log", received, "fissure"))
    assert bool(row["preflight"]["issues"]) == (received <= 5)
    assert ("reading" in row["issues"]) == (received <= 6)
    assert (row["status"] == "HOLD") == (received <= 12)


def test_no_calendar_or_staff_credit_for_held_work():
    row = run(budget=0, drawing=replace(SKETCH, received=7))
    assert row["issues"]["staff"] == 14 and "reading" in row["issues"]
    assert row["stock"] is row["replay"] is None
    assert run(budget=13)["issues"] == {"staff": 1}
    busy = dict(Ari=[(7, 8)], Bea=[])
    assert run(calendars=busy)["issues"] == {"stock": "no minute left for the stock check"}
    assert "stock" in run(calendars=busy, fixed=7)["issues"]


def test_preparation_and_staff_gaps_remain_separate():
    bowl, tile = pair()["packets"]
    result = run(packets=[replace(bowl, preparation=2), tile])
    assert result["issues"] == {"preparation": 1, "staff": 1}
    assert result["stock"] is result["replay"] is None
    funded = run(packets=[replace(bowl, preparation=2), tile], budget=15)
    assert funded["issues"] == {"preparation": 1}


def test_no_rebooking_or_backdating_to_match_a_receipt():
    batch = dict(pair(), budget=14, lamp=[])
    original = deepcopy(batch)
    row = preflight(batch, iter([SKETCH, PHOTO]), canceled={})
    assert batch == original
    assert row["stock"]["start"] == 11
    assert row["replay"]["joint"]["reservation"] == {"start": 7, "finish": 11}
    assert row["status"] == "HOLD"


def test_planner_matches_exhaustive_search_on_short_calendars():
    # Enumerate candidate starts and scan minutes without using the production scheduler.
    for ari, bea, lamp, fixed in product([None, *range(7, 12)], repeat=4):
        def booking(minute):
            return [] if minute is None else [(minute, minute + 1)]
        valid = [(s, t) for s in (7, 8) for t in range(7, 12)
                 if (fixed is None or t == fixed) and ari != t
                 and all(b not in range(s, s + 4) for b in (ari, bea, lamp, t))]
        row = run(fixed=fixed, calendars={"Ari": booking(ari), "Bea": booking(bea)},
                  lamp=booking(lamp))
        assert bool(valid) == (row["stock"] is not None)
        if valid:
            slot = row["replay"]["joint"]["reservation"]
            assert (slot["start"], row["stock"]["start"]) == min(valid)


@pytest.mark.parametrize("changes", [{"fixed": True}, {"fixed": 6}, {"fixed": 12},
                                     {"screened_at": 0}, {"lamp": [(4, 4)]},
                                     {"calendars": {"Ari": [(True, 6)], "Bea": []}}])
def test_reject_bad_clocks_and_bookings(changes):
    with pytest.raises(ValueError):
        run(**changes)
