"""Check source history, honest capacity and receipt boundaries in the loan example."""
from dataclasses import replace
from itertools import combinations, permutations

import pytest

from public_demo.feasibility import Finding, Grant, Loan, Review, Revocation, Scope
from public_demo.loan_corrections import Entry, check, example


SCOPE = Scope("print", "loan", "registrar")
LOAN = Loan(SCOPE, intake=3, deadline=10, review_minutes=3)
GRANT = Grant(SCOPE, received=1, effective=1, expires=11)
FIRST = Entry("a", Finding("print", "loan", "collection", 1, True))
DENIAL = Entry("b", Finding("print", "loan", "repair lab", 2, False))
UPDATE = Entry("c", Finding("print", "loan", "Repair  Lab ", 3, True), replaces="b")
HISTORY = [FIRST, DENIAL, UPDATE]
OTHER = replace(SCOPE, item="vase")
RECEIPT = Review(SCOPE, 3, 6)


def run(**changes):
    inputs = dict(loan=LOAN, grant=GRANT, history=HISTORY, revocations=[], occupied=[],
                  at=6, receipt=RECEIPT)
    result = check(**{**inputs, **changes})
    assert result["synthetic"] and not result["authorizes_apply"]
    return result


def test_documented_example():
    outputs = example()
    assert outputs["initial"]["status"] == "HOLD"
    assert outputs["reopened"]["status"] == "RESERVED"
    assert outputs["reopened"]["slot"] == {"start": 8, "finish": 12}
    assert outputs["recorded"]["status"] == "FEASIBLE"
    assert outputs["fragmented"]["capacity"] == {
        "free_minutes": 6, "longest_opening": 3, "shortfall": 0}
    assert outputs["fragmented"]["reason"] == "no uninterrupted opening"
    assert outputs["overbooked"]["capacity"]["shortfall"] == 3
    assert outputs["overbooked"]["reason"] == "too few free minutes"


def test_source_can_correct_only_prospectively():
    earlier = replace(LOAN, intake=2)
    assert run(loan=earlier, at=2)["active_at_intake"] == ["a", "b"]
    assert run(loan=earlier, at=5, receipt=Review(SCOPE, 2, 5))["reason"] == "conflicting evidence"
    for sequence in permutations(HISTORY):
        assert run(history=sequence)["status"] == "FEASIBLE"
        assert run(history=sequence)["active_at_intake"] == ["a", "c"]
    assert not DENIAL.finding.supports


@pytest.mark.parametrize("row", [
    replace(UPDATE, key="a"),
    replace(UPDATE, replaces="missing"),
    replace(UPDATE, replaces="c"),
    replace(UPDATE, replaces=None),
    replace(UPDATE, finding=replace(UPDATE.finding, origin="curator")),
    replace(UPDATE, finding=replace(UPDATE.finding, item="vase")),
    replace(UPDATE, finding=replace(UPDATE.finding, purpose="sale")),
    replace(UPDATE, finding=replace(UPDATE.finding, received=2)),
    replace(UPDATE, finding=replace(UPDATE.finding, received=1)),
    replace(UPDATE, finding=replace(UPDATE.finding, supports=1)),
])
def test_stale_out_of_scope_or_ambiguous_corrections_hold(row):
    assert run(history=[FIRST, DENIAL, row])["status"] == "HOLD"


def test_no_fork_or_silent_update_after_reservation():
    later = Entry("d", replace(UPDATE.finding, received=6), replaces="c")
    assert run(history=[*HISTORY, later], at=5) == run(at=5)
    assert run(history=[*HISTORY, later])["reason"].startswith("findings changed")
    reopened = replace(LOAN, intake=6)
    assert run(history=[*HISTORY, later], loan=reopened, at=9, receipt=Review(SCOPE, 6, 9))["status"] == "FEASIBLE"
    fork = replace(later, replaces="b")
    assert run(history=[*HISTORY, fork], loan=reopened, at=9, receipt=Review(SCOPE, 6, 9))["status"] == "HOLD"


def test_independence_cannot_be_gained_by_revisions_or_renaming():
    assert run(history=[DENIAL, UPDATE])["status"] == "HOLD"
    reviewer = replace(FIRST, finding=replace(FIRST.finding, origin=" REGISTRAR "))
    assert run(history=[reviewer, DENIAL, UPDATE])["reason"] == "reviewer also supplied evidence"
    copy = replace(FIRST, finding=replace(FIRST.finding, origin="REPAIR LAB"))
    assert run(history=[copy, DENIAL, UPDATE])["status"] == "HOLD"


@pytest.mark.parametrize("changes", [
    {"history": None}, {"occupied": None}, {"occupied": [Review(OTHER, 5, 5)]},
    {"occupied": [Review(replace(OTHER, reviewer="another"), 6, 8)]},
    {"loan": replace(LOAN, intake=True)}, {"at": 2}, {"revocations": None},
    {"revocations": [Revocation(6, 6)]}, {"grant": replace(GRANT, expires=6)},
    {"receipt": None}, {"receipt": Review(OTHER, 3, 6)}, {"occupied": [Review(OTHER, 3, 4)], "at": 7},
])
def test_incomplete_or_changed_conditions_fail_closed(changes):
    assert run(**changes)["status"] == "HOLD"


def test_every_two_bookings_against_a_minute_by_minute_calendar():
    # Include overlapping, adjacent and out-of-window bookings.
    slots = [Review(OTHER, s, t) for s, t in combinations(range(12), 2)]
    for x, y in combinations(slots, 2):
        free = {m for m in range(3, 10) if not any(b.start <= m < b.finish for b in (x, y))}
        openings = [s for s in sorted(free) if {s, s + 1, s + 2} <= free]
        result = run(at=3, occupied=[y, x])
        assert result["capacity"]["free_minutes"] == len(free)
        assert result["capacity"]["shortfall"] == max(0, 3 - len(free))
        if openings:
            assert result["status"] == "RESERVED"
            assert result["slot"] == {"start": openings[0], "finish": openings[0] + 3}
        else:
            assert result["status"] == "HOLD"
