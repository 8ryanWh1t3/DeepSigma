"""Exercise dated screening and competing requests against one fixed calendar."""
from dataclasses import replace
from itertools import permutations

import pytest

from public_demo.feasibility import Finding, Grant, Loan, Review, Revocation, Scope
from public_demo.loan_corrections import Entry
from public_demo.loan_intake import Packet, example, plan


def packet(item="map", duration=3, deadline=14):
    scope = Scope(item, "loan", "registrar")
    findings = tuple(Entry(source, Finding(item, "loan", source, 2, True))
                     for source in ("archive", "lab"))
    return Packet(Loan(scope, 5, deadline, duration), Grant(scope, 1, 1, 16), findings, 1)


MAP = packet()
FIRST, LAB = MAP.history
BUSY = Review(Scope("clock", "display", "registrar"), 5, 8)


def result(p=MAP, occupied=()):
    response = plan([p], occupied, screened_at=4, budget=8)
    row = response["items"]["map"]
    for obj in (row, response):
        assert obj["synthetic"] and not obj["authorizes_apply"]
    assert row["status"] in {"RESERVED", "HOLD"}
    return row


def test_three_plans_match_guide_and_carry_all_unreserved_work():
    cases = example()
    for batch in cases.values():
        assert batch["preparation"] == 3
        assert batch["planned_minutes"] + batch["unreserved_reviews"] == 13
        assert batch["items"]["chart"]["slot"] == {"start": 6, "finish": 10}
    assert cases["early"]["items"]["fan"]["reason"] == "conflicting evidence"
    assert cases["early"]["items"]["plate"]["slot"] == {"start": 12, "finish": 15}
    corrected = cases["corrected"]
    assert corrected["items"]["fan"]["active_at_intake"] == ["C1", "L2"]
    assert corrected["items"]["fan"]["slot"] == {"start": 12, "finish": 15}
    assert corrected["items"]["plate"]["capacity"]["shortfall"] == 1
    assert corrected["full_work_shortfall"] == 0
    tight = cases["tight"]
    assert tight["planned_minutes"] == 7 and tight["full_work_shortfall"] == 4
    for key in ("fan", "plate"):
        assert tight["items"][key]["reason"] == "staff budget exceeded"
        assert tight["items"][key]["slot"] is None


@pytest.mark.parametrize("history", [
    None, (), (FIRST,), (FIRST, FIRST),
    (FIRST, replace(LAB, finding=replace(LAB.finding, received=5))),
    (FIRST, replace(LAB, finding=replace(LAB.finding, supports=False))),
    (FIRST, replace(LAB, finding=replace(LAB.finding, origin=" Archive "))),
    (FIRST, replace(LAB, finding=replace(LAB.finding, origin="REGISTRAR"))),
    (FIRST, replace(LAB, finding=replace(LAB.finding, purpose="exchange"))),
    (FIRST, LAB, Entry("x", replace(LAB.finding, received=3), replaces="archive")),
])
def test_inadequate_or_misbound_reports_hold(history):
    assert result(replace(MAP, history=history))["status"] == "HOLD"


def test_change_at_intake_requires_another_screen_and_future_changes_are_invisible():
    agreed = Entry("new", replace(LAB.finding, received=5), replaces="lab")
    altered = replace(MAP, history=(*MAP.history, agreed))
    assert result(altered)["reason"] == "reports changed since screening"
    later = replace(agreed, finding=replace(agreed.finding, received=6, supports=False))
    assert result(replace(MAP, history=(*MAP.history, later))) == result()


@pytest.mark.parametrize("bad", [
    replace(MAP, grant=None),
    replace(MAP, grant=replace(MAP.grant, received=5)),
    replace(MAP, grant=replace(MAP.grant, effective=5)),
    replace(MAP, grant=replace(MAP.grant, expires=11)),
    replace(MAP, grant=replace(MAP.grant, scope=BUSY.scope)),
    replace(MAP, revocations=(Revocation(4, 11),)),
    replace(MAP, revocations=(Revocation(5, 5),)),
])
def test_authority_must_cover_screen_intake_and_actual_finish(bad):
    assert result(bad, [BUSY])["status"] == "HOLD"
    assert result(MAP, [BUSY])["slot"] == {"start": 8, "finish": 11}


def test_budget_holds_do_not_claim_calendar_time_or_hide_preparation():
    long = packet("book", duration=4, deadline=12)
    batch = plan([long, MAP], [BUSY], screened_at=4, budget=5)
    assert batch["items"]["book"]["status"] == "HOLD"
    assert batch["items"]["map"]["slot"] == {"start": 8, "finish": 11}
    assert batch["planned_minutes"] == 5 and batch["full_work_shortfall"] == 4
    over = plan([MAP], [], screened_at=4, budget=0)
    assert over["planned_minutes"] == 1 and over["reserved_reviews"] == 0


def test_dispatch_is_stable_and_disjoint_across_every_order_and_budget():
    packets = [MAP, packet("book", 2, 12), packet("rug", 1, 12)]
    calendar = [BUSY, replace(BUSY, start=6, finish=9)]
    for budget in range(11):
        expected = plan(packets, calendar, screened_at=4, budget=budget)
        assert list(expected["items"]) == ["book", "rug", "map"]
        for order in permutations(packets):
            assert plan(order, calendar, screened_at=4, budget=budget) == expected
        used = set(range(5, 9))
        for p in packets:
            row = expected["items"][p.loan.scope.item]
            if row["status"] == "RESERVED":
                slot = row["slot"]
                minutes = set(range(slot["start"], slot["finish"]))
                assert minutes.isdisjoint(used) and len(minutes) == p.loan.review_minutes
                assert 5 <= slot["start"] < slot["finish"] <= p.loan.deadline
                used.update(minutes)
        assert expected["planned_minutes"] == len(used) - 4 + 3 <= max(3, budget)
        assert expected["full_work_shortfall"] == max(0, 9 - budget)
        assert len(calendar) == 2


@pytest.mark.parametrize("change", [
    {"packets": []}, {"packets": [MAP, packet(" MAP ")]},
    {"packets": [MAP, replace(MAP, loan=replace(packet("x").loan, intake=6))]},
    {"packets": [MAP, replace(MAP, loan=Loan(Scope("x", "loan", "second"), 5, 12, 2))]},
    {"packets": [replace(MAP, preparation=-1)]},
    {"packets": [replace(MAP, preparation=True)]},
    {"screened_at": 5}, {"screened_at": -1}, {"budget": True}, {"budget": 3.0},
    {"occupied": [Review(MAP.loan.scope, 9, 12)]}, {"occupied": None},
])
def test_ambiguous_batch_or_unknown_charges_raise_without_a_plan(change):
    with pytest.raises(ValueError):
        plan(**{**dict(packets=[MAP], occupied=[], screened_at=4, budget=8), **change})
