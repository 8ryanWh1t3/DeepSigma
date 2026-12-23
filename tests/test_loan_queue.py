"""Exercise the group schedule against a small independent minute-by-minute search."""
from dataclasses import replace
from itertools import permutations, product

import pytest

from public_demo.feasibility import Finding, Grant, Loan, Review, Revocation, Scope
from public_demo.loan_corrections import Entry
from public_demo.loan_intake import Packet
from public_demo.loan_queue import example, replay, reserve


def packet(item, minutes, deadline, intake=6):
    scope = Scope(item, "loan", "curator")
    history = tuple(Entry(origin, Finding(item, "loan", origin, 2, True))
                    for origin in ("studio", "catalog"))
    return Packet(Loan(scope, intake, deadline, minutes), Grant(scope, 1, 1, 24), history, 1)


def busy(start, finish):
    return Review(Scope("desk", "inspection", "curator"), start, finish)


SEAL, TEXTILE, LAMP = packet("seal", 3, 13), packet("textile", 3, 13), packet("lamp", 2, 18)
BATCH = (SEAL, TEXTILE, LAMP)
ARGS = dict(preferred="lamp", screened_at=4, budget=11)


def test_one_request_at_a_time_gives_the_wrong_answer():
    cases = example()
    for urgent in (SEAL, TEXTILE):
        alone = reserve([urgent, LAMP], [], **ARGS)
        assert alone["disposition"] == "FIRST" and alone["latest_if_first"]["lamp"] == 8
        assert alone["slots"]["lamp"] == {"start": 6, "finish": 8}
    assert cases["one_urgent"] == reserve([SEAL, LAMP], [], **ARGS)
    both = cases["two_urgent"]
    assert both["plan"]["latest_if_first"] == {"seal": 7, "textile": 7}
    assert both["plan"]["disposition"] == "LATER"
    assert both["plan"]["slots"] == {"seal": {"start": 6, "finish": 9},
                                     "textile": {"start": 9, "finish": 12},
                                     "lamp": {"start": 12, "finish": 14}}
    assert both["plan"]["planned_minutes"] == 11
    assert all(row["status"] == "FEASIBLE" for row in both["outcomes"].values())
    assert cases["revoked"]["plan"] == both["plan"]
    assert cases["revoked"]["outcomes"]["seal"]["status"] == "HOLD"
    for row in [both["plan"], *both["outcomes"].values()]:
        assert row["synthetic"] and not row["authorizes_apply"]
    for order in permutations(BATCH):
        assert reserve(order, [], **ARGS) == both["plan"]


@pytest.mark.parametrize("intake,first,held", [
    (5, "lamp", {}), (6, "seal", {}), (7, "seal", {}), (8, "lamp", {"textile": "no joint opening"}),
])
def test_exact_boundary_and_one_minute_late(intake, first, held):
    batch = [replace(p, loan=replace(p.loan, intake=intake)) for p in BATCH]
    plan = reserve(batch, [], **ARGS)
    assert plan["order"][0] == first and plan["holds"] == held
    if intake == 7:
        assert plan["slots"]["textile"]["finish"] == 13


def test_deadline_order_must_yield_to_a_short_job_before_a_fixed_booking():
    long = packet("long", 4, 15)
    short = packet("short", 2, 16)
    result = reserve([long, short], [busy(8, 11)], preferred="long", screened_at=4, budget=8)
    assert result["order"] == ["short", "long"]
    assert result["latest_if_first"] == {"short": 6}
    assert result["slots"]["long"] == {"start": 11, "finish": 15}


def test_preferred_order_cannot_backfill_an_earlier_gap():
    result = reserve([LAMP, packet("comb", 1, 19)], [busy(7, 10)], **ARGS)
    assert result["slots"] == {"lamp": {"start": 10, "finish": 12},
                               "comb": {"start": 12, "finish": 13}}
    assert result["planned_minutes"] == 5


@pytest.mark.parametrize("budget,planned,unreserved", [(10, 9, 2), (3, 3, 8), (0, 3, 8)])
def test_budget_keeps_preparation_and_cannot_evict_urgent_work(budget, planned, unreserved):
    result = reserve(BATCH, [], **{**ARGS, "budget": budget})
    assert result["disposition"] == "HOLD"
    assert result["holds"]["lamp"] == "staff budget exceeded"
    assert result["planned_minutes"] == planned and result["unreserved_reviews"] == unreserved
    assert result["full_work_shortfall"] == 11 - budget


@pytest.mark.parametrize("change", [
    {"grant": replace(LAMP.grant, expires=10)},
    {"revocations": (Revocation(6, 10),)},
])
def test_known_authority_boundary_can_move_a_later_deadline_to_the_front(change):
    limited = replace(LAMP, **change)
    plan = reserve([limited, SEAL], [], **ARGS)
    assert plan["latest_if_first"] == {"lamp": 7}
    assert reserve([limited], [busy(6, 8)], **ARGS)["disposition"] == "HOLD"


def test_missing_second_source_and_unknown_calendar_cannot_create_a_reservation():
    missing = replace(LAMP, history=LAMP.history[:1])
    assert reserve([missing], [], **ARGS)["holds"]["lamp"] == "two independent origins required"
    invalid = reserve(BATCH, [busy(8, 8)], **ARGS)
    assert not invalid["slots"] and len(invalid["holds"]) == 3


@pytest.mark.parametrize("at,status", [(7, "HOLD"), (12, "HOLD"), (14, "HOLD"), (15, "FEASIBLE")])
def test_changed_evidence_before_start_at_start_and_at_finish(at, status):
    later = Entry("new", replace(LAMP.history[0].finding, received=at), replaces="studio")
    changed = replace(LAMP, history=(*LAMP.history, later))
    receipts = {"lamp": Review(LAMP.loan.scope, 12, 14)}
    result = replay([SEAL, TEXTILE, changed], [], receipts=receipts, **ARGS)
    assert result["plan"] == reserve(BATCH, [], **ARGS)
    assert result["outcomes"]["lamp"]["status"] == status
    assert result["outcomes"]["seal"]["status"] == "HOLD"


@pytest.mark.parametrize("at,status", [(8, "HOLD"), (12, "HOLD"), (14, "HOLD"), (15, "FEASIBLE")])
def test_revocation_at_the_boundary_does_not_rewrite_the_plan(at, status):
    changed = replace(LAMP, revocations=(Revocation(at, at),))
    receipts = {"lamp": Review(LAMP.loan.scope, 12, 14)}
    result = replay([SEAL, TEXTILE, changed], [], receipts=receipts, **ARGS)
    assert result["plan"] == reserve(BATCH, [], **ARGS)
    assert result["outcomes"]["lamp"]["status"] == status


@pytest.mark.parametrize("receipt", [None, Review(SEAL.loan.scope, 12, 14),
                                     Review(LAMP.loan.scope, 10, 12), Review(LAMP.loan.scope, 12, 13)])
def test_receipt_requires_the_planned_scope_and_whole_interval(receipt):
    result = replay(BATCH, [], receipts={"lamp": receipt}, **ARGS)
    assert result["outcomes"]["lamp"]["status"] == "HOLD"
    assert result["plan"]["slots"]["lamp"]["start"] == 12


def test_refuse_ambiguous_or_oversized_inputs():
    with pytest.raises(ValueError):
        reserve([SEAL], [], **ARGS)
    with pytest.raises(ValueError):
        reserve([LAMP, packet(" Lamp ", 3, 18)], [], **ARGS)
    with pytest.raises(ValueError):
        reserve([LAMP] + [packet(str(i), 1, 19) for i in range(8)], [], **ARGS)
    with pytest.raises(ValueError):
        replay(BATCH, [], receipts={"other": None}, **ARGS)


def enumerate_first(jobs, calendar):
    """Enumerate start times independently of the solver, including intentional waits."""
    blocked = set().union(*(range(b.start, b.finish) for b in calendar))
    latest = {}
    intervals = [range(p.loan.intake, p.loan.deadline - p.loan.review_minutes + 1) for p in jobs]
    for starts in product(*intervals):
        used = blocked.copy()
        for p, start in zip(jobs, starts):
            minutes = range(start, start + p.loan.review_minutes)
            if not used.isdisjoint(minutes):
                break
            used.update(minutes)
        else:
            first = jobs[starts.index(min(starts))].loan.scope.item
            latest[first] = max(latest.get(first, -1), min(starts))
    return latest


@pytest.mark.parametrize("calendar", [[], [busy(8, 10)], [busy(7, 9), busy(8, 10)],
                                      [busy(9, 12), busy(6, 7)], [busy(5, 8), busy(10, 13)]])
def test_group_limits_match_independent_enumeration(calendar):
    for lengths in product((1, 2, 3), repeat=3):
        jobs = [packet(name, cost, deadline) for name, cost, deadline in
                zip(("a", "b", "lamp"), lengths, (10, 11, 13))]
        plan = reserve(jobs, calendar, preferred="lamp", screened_at=4, budget=20)
        accepted = []
        for job in jobs:
            if enumerate_first([*accepted, job], calendar):
                accepted.append(job)
        assert set(plan["order"]) == {p.loan.scope.item for p in accepted}
        if not accepted:
            assert plan["latest_if_first"] == {}
            continue
        latest = enumerate_first(accepted, calendar)
        assert plan["latest_if_first"] == latest
        assert (plan["order"][0] == "lamp") == ("lamp" in latest)
        cursor = 6
        for item in plan["order"]:
            slot = plan["slots"][item]
            assert cursor <= slot["start"] < slot["finish"]
            assert all(slot["finish"] <= b.start or slot["start"] >= b.finish for b in calendar)
            cursor = slot["finish"]
