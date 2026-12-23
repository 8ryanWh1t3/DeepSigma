"""Synthetic checks for a source correction reaching a curator's last opening."""
from copy import deepcopy
from dataclasses import replace
from itertools import product

import pytest

from public_demo.feasibility import Review, Revocation
from public_demo.loan_windows import bowl, example, replay


def test_only_confirmed_review_is_feasible():
    cases = example()
    assert [key for key, row in cases.items() if row["status"] == "FEASIBLE"] == ["last_opening"]
    for row in cases.values():
        assert row["synthetic"] and not row["authorizes_apply"]
        assert bool(row["escalations"]) == (row["status"] == "HOLD")


def test_reopen_without_rewriting_the_original_result():
    args = bowl()
    before = deepcopy(args)
    original = replay(**{**args, "screened_at": 3})
    assert original["escalations"] == {"evidence": "conflicting evidence"}
    assert original["required_minutes"] == 5
    resolved = replay(**args)
    assert resolved["required_minutes"] == 6
    assert resolved["reservation"] == {"start": 8, "finish": 12}
    assert resolved["latest_start"] == 8
    assert replay(**{**args, "screened_at": 3}) == original
    assert args == before


def test_missing_correction_requires_its_own_confirmation():
    row = example()["unconfirmed"]
    assert row["escalations"] == {"evidence": "missing source confirmation"}
    assert row["capacity"] is row["reservation"] is None


def test_only_the_lab_can_replace_its_own_objection():
    args = bowl()
    old = args["packet"]
    revision = old.history[-1]
    other = replace(revision, finding=replace(revision.finding, origin="another lab"))
    args["packet"] = replace(old, history=(*old.history[:2], other))
    with pytest.raises(ValueError, match="unrelated predecessor"):
        replay(**args)


@pytest.mark.parametrize("change", ["copied", "wrong_key", "expires", "too_late", "duplicate"])
def test_confirmation_must_still_cover_the_reserved_finish(change):
    args = bowl()
    first, second, last = args["confirmations"]
    args["confirmations"] = {
        "copied": (first, replace(second, root=first.root), replace(last, root=first.root)),
        "wrong_key": (first, second, replace(last, report=replace(last.report, key="elsewhere"))),
        "expires": (first, second, replace(last, expires=12)),
        "too_late": (first, second, replace(last, received=6)),
        "duplicate": (first, second, last, last),
    }[change]
    result = replay(**args)
    assert result["status"] == "HOLD" and result["reservation"] is None


def test_stale_acceptance_cannot_book_the_slot():
    args = bowl()
    args["acceptance"] = replace(args["acceptance"], reports=args["packet"].history[:2])
    assert "evidence" in replay(**args)["escalations"]


@pytest.mark.parametrize("which", ["report", "grant", "revocation"])
def test_known_termination_limits_latest_start_even_if_first_opening_fits(which):
    args = bowl()
    packet, acceptance = args["packet"], args["acceptance"]
    args["occupied"] = []
    if which == "report":
        first, second, last = args["confirmations"]
        args["confirmations"] = (first, second, replace(last, expires=12))
    if which == "grant":
        grant = replace(packet.grant, expires=12)
        args["packet"] = replace(packet, grant=grant)
        args["acceptance"] = replace(acceptance, grant=grant)
    if which == "revocation":
        args["packet"] = replace(packet, revocations=(Revocation(6, 12),))
    args["receipt"] = replace(args["receipt"], acceptance=args["acceptance"],
                              review=Review(packet.loan.scope, 7, 11))
    result = replay(**args)
    assert result["latest_start"] == 7
    assert result["status"] == "FEASIBLE"


def test_calendar_boundaries_agree_with_all_minute_masks():
    args = bowl()
    booking = args["occupied"][0]
    for duration in range(1, 6):
        packet = args["packet"]
        args["packet"] = replace(packet, loan=replace(packet.loan, review_minutes=duration))
        args["budget"] = 2 + duration
        for mask in product((False, True), repeat=5):
            args["occupied"] = [replace(booking, start=i, finish=i + 1)
                                for i, used in enumerate(mask, 7) if used]
            starts = [i + 7 for i in range(6 - duration) if not any(mask[i:i + duration])]
            result = replay(**args)
            assert result["capacity"]["free_minutes"] == mask.count(False)
            assert result["latest_start"] == max(starts, default=None)
            assert result["reservation"] == (
                {"start": min(starts), "finish": min(starts) + duration} if starts else None)


def test_overlapping_bookings_count_only_once():
    args = bowl()
    busy = args["occupied"][0]
    args["occupied"] += [replace(busy, start=5, finish=8), replace(busy, start=12, finish=16)]
    assert replay(**args)["status"] == "FEASIBLE"


def test_total_free_time_can_hide_an_interruption():
    row = example()["interrupted"]
    assert row["capacity"] == {"free_minutes": 4, "longest_opening": 2, "shortfall": 0}
    assert row["escalations"] == {"calendar": "no uninterrupted opening"}
    assert row["reservation"] is None


def test_funding_and_calendar_escalate_separately():
    row = example()["two_shortfalls"]
    assert row["staff_shortfall"] == row["capacity"]["shortfall"] == 1
    assert set(row["escalations"]) == {"staff", "calendar"}
    assert row["required_minutes"] == 6


def test_preparation_and_staff_shortfalls_cannot_be_hidden_by_a_free_slot():
    row = replay(**{**bowl(), "screened_at": 5, "budget": 5})
    assert row["preparation_shortfall"] == row["staff_shortfall"] == 1
    assert row["latest_start"] == 8 and row["reservation"] is None
    assert set(row["escalations"]) == {"staff", "preparation"}


@pytest.mark.parametrize("key", ["late_objection", "revoked"])
def test_late_change_keeps_reservation_but_blocks_completion(key):
    result = example()[key]
    assert result["reservation"] == {"start": 8, "finish": 12}
    assert result["status"] == "HOLD" and "evidence" in result["escalations"]


def test_later_revocation_is_unavailable_at_finish():
    args = bowl()
    args["packet"] = replace(args["packet"], revocations=(Revocation(13, 12),))
    assert replay(**args)["status"] == "FEASIBLE"


@pytest.mark.parametrize("change", ["missing", "different", "wrong_slot", "float_time"])
def test_receipt_must_bind_the_review_and_acceptance(change):
    args = bowl()
    row = args["receipt"]
    args["receipt"] = {
        "missing": None,
        "different": replace(row, acceptance=replace(row.acceptance, received=4)),
        "wrong_slot": replace(row, review=replace(row.review, start=7)),
        "float_time": replace(row, review=replace(row.review, finish=12.0)),
    }[change]
    result = replay(**args)
    assert result["status"] == "HOLD" and "receipt" in result["escalations"]


@pytest.mark.parametrize("key,bad", [("screened_at", 7), ("budget", True), ("occupied", None)])
def test_malformed_inputs_are_rejected(key, bad):
    with pytest.raises(ValueError):
        replay(**{**bowl(), key: bad})
