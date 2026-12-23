"""Fictional side-by-side inspection. All times are synthetic minutes."""
from copy import deepcopy
from dataclasses import replace
from itertools import product

import pytest

from public_demo.feasibility import Revocation
from public_demo.loan_handoff import exhibition
from public_demo.loan_pair import _opening, compare, example, pair


def test_every_museum_outcome_is_advisory():
    rows = example()
    assert [k for k, v in rows.items() if v["status"] == "FEASIBLE"] == ["together"]
    for row in rows.values():
        assert row["synthetic"] and not row["authorizes_apply"]
        assert bool(row["escalations"]) == (row["status"] == "HOLD")


def test_the_original_objection_survives_a_successful_rescreen():
    args = pair()
    original = deepcopy(args)
    first = compare(**{**args, "screened_at": 3})
    assert first["escalations"]["evidence"]["bowl"] == "conflicting evidence"
    assert first["source"]["corrections"] == 0
    assert first["reservation"] is first["opening"] is None
    assert compare(**args)["status"] == "FEASIBLE"
    assert compare(**{**args, "screened_at": 3}) == first
    assert args == original


def test_a_replacement_needs_its_own_confirmation():
    row = example()["unconfirmed"]
    assert row["escalations"] == {"evidence": {"bowl": "missing source confirmation"}}
    assert row["reservation"] is None


def test_one_record_prices_both_reviews_and_each_preparation_once():
    row = example()["together"]
    source = row["source"]
    assert (source["preparation"], source["corrections"], source["reviews"]) == (2, 1, 8)
    assert source["required_minutes"] == 11
    assert source["desk"]["tile"] == {"ready": 2, "start": 2, "finish": 3}
    assert source["desk"]["bowl"] == {"ready": 4, "start": 4, "finish": 6}
    assert row["reservation"] == {"start": 8, "finish": 12}


def test_duplicate_packet_cannot_mask_a_different_item():
    args = pair()
    args["packets"][1] = args["packets"][0]
    with pytest.raises(ValueError, match="ambiguous item"):
        compare(**args)


@pytest.mark.parametrize("fault", ["copied", "late", "stale"])
def test_each_source_must_be_independently_confirmed_before_acceptance(fault):
    args = pair()
    catalog, lab, correction = args["confirmations"]["bowl"]
    if fault == "copied":
        catalog = replace(catalog, root=lab.root)
    elif fault == "late":
        correction = replace(correction, received=6)
    else:
        accepted = args["acceptances"]["bowl"]
        args["acceptances"]["bowl"] = replace(accepted, reports=(catalog.report, lab.report))
    args["confirmations"]["bowl"] = (catalog, lab, correction)
    result = compare(**args)
    assert "bowl" in result["escalations"]["evidence"]
    assert result["reservation"] is None


def test_source_arrival_can_leave_too_little_preparation_time():
    args = pair()
    catalog, lab, correction = args["confirmations"]["bowl"]
    args["confirmations"]["bowl"] = (catalog, lab, replace(correction, received=5))
    result = compare(**args)
    assert result["escalations"] == {"preparation": 1}
    assert result["reservation"] is None


def test_simultaneous_reviews_cannot_be_assigned_to_one_person():
    args = {**pair(), **exhibition(shared=True), "calendars": {"Ari": []}}
    result = compare(**args)
    assert result["escalations"] == {"curators": "two distinct curators required"}
    assert result["reservation"] is None


@pytest.mark.parametrize(("case", "issues", "longest"), [
    ("staggered", {"calendar"}, 3),
    ("underfunded", {"funding"}, 4),
    ("both_gaps", {"funding", "calendar"}, 3),
])
def test_escalate_every_gap_without_partially_booking(case, issues, longest):
    row = example()[case]
    assert set(row["escalations"]) == issues
    assert row["opening"]["longest"] == longest
    assert row["source"]["staff_shortfall"] == int("funding" in issues)
    assert row["reservation"] is None


def test_all_pairs_of_five_minute_calendars_match_direct_enumeration():
    masks = list(product((False, True), repeat=5))
    for a, b in product(masks, repeat=2):
        busy = [(i, i + 1) for mask in (a, b) for i, flag in enumerate(mask, 7) if flag]
        free = [not x and not y for x, y in zip(a, b)]
        starts = [i + 7 for i in range(2) if all(free[i:i + 4])]
        longest = max((end - i for i in range(6) for end in range(i, 6)
                       if all(free[i:end])), default=0)
        assert _opening(busy, 7, 12, 4) == {
            "first": min(starts, default=None), "longest": longest}


def test_bookings_before_and_after_the_window_are_clipped():
    busy = [(12, 16), (0, 8), (6, 8), (2, 4)]
    assert _opening(busy, 7, 12, 4) == {"first": 8, "longest": 4}


@pytest.mark.parametrize("fault", ["grant", "confirmation", "revocation"])
def test_cutoff_known_at_screen_limits_the_shared_opening(fault):
    args = pair()
    tile = args["packets"][1]
    if fault == "grant":
        grant = replace(tile.grant, expires=12)
        args["packets"][1] = replace(tile, grant=grant)
        args["acceptances"]["tile"] = replace(args["acceptances"]["tile"], grant=grant)
    elif fault == "confirmation":
        first, second = args["confirmations"]["tile"]
        args["confirmations"]["tile"] = (first, replace(second, expires=12))
    else:
        args["packets"][1] = replace(tile, revocations=(Revocation(6, 12),))
    row = compare(**args)
    assert row["opening"] == {"first": None, "longest": 3}
    assert row["reservation"] is None


@pytest.mark.parametrize(("event", "item"), [("late_objection", "bowl"), ("revoked", "tile")])
def test_later_news_blocks_the_whole_comparison_but_preserves_the_booking(event, item):
    rows = example()
    row = rows[event]
    assert row["reservation"] == rows["together"]["reservation"]
    assert set(row["escalations"]["review"]) == {item}
    assert row["status"] == "HOLD"


@pytest.mark.parametrize("fault", ["missing", "wrong_scope", "shifted", "old_acceptance"])
def test_both_receipts_have_to_match_the_same_slot(fault):
    args = pair()
    receipt = args["receipts"]["tile"]
    if fault == "missing":
        del args["receipts"]["tile"]
    elif fault == "wrong_scope":
        args["receipts"]["tile"] = args["receipts"]["bowl"]
    elif fault == "shifted":
        args["receipts"]["tile"] = replace(receipt, review=replace(receipt.review, start=7, finish=11))
    else:
        args["receipts"]["tile"] = replace(receipt, acceptance=replace(receipt.acceptance, received=4))
    row = compare(**args)
    assert row["reservation"] == {"start": 8, "finish": 12}
    assert "tile" in row["escalations"]["review"]


@pytest.mark.parametrize("change", [
    {"calendars": {"Ari": []}}, {"lamp": None}, {"lamp": [(True, 7)]},
    {"lamp": [(7, 7)]}, {"lamp": [(6.5, 8)]}, {"packets": []},
])
def test_incomplete_or_invalid_calendars_do_not_pass(change):
    with pytest.raises(ValueError):
        compare(**{**pair(), **change})
