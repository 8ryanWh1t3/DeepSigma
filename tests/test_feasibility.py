"""Boundaries of a fictional museum loan review."""
from dataclasses import replace

import pytest

from public_demo.feasibility import (
    Finding, Grant, Loan, Review, Revocation, Scope, assess, example,
)


SCOPE = Scope("etching", "gallery loan", "registrar")
LOAN = Loan(SCOPE, intake=2, deadline=12, review_minutes=5)
GRANT = Grant(SCOPE, received=1, effective=1, expires=13)
FIRST = Finding("etching", "gallery loan", "Collection Desk", 1, True)
SECOND = replace(FIRST, origin="conservation", received=2)
RECEIPT = Review(SCOPE, 7, 12)


def check(**changes):
    inputs = dict(loan=LOAN, grant=GRANT, findings=[FIRST, SECOND], revocations=[],
                  at=12, opening=7, free_until=12, receipt=RECEIPT)
    result = assess(**{**inputs, **changes})
    assert result["synthetic"] is True and result["authorizes_apply"] is False
    return result


def test_example_holds_if_revoked_at_the_same_minute():
    outcomes = example()
    assert outcomes["intake"]["status"] == "RESERVED"
    assert outcomes["intake"]["slot"] == {"start": 7, "finish": 12}
    assert outcomes["unchanged_grant"]["status"] == "FEASIBLE"
    assert outcomes["revoked_at_finish"]["status"] == "HOLD"


@pytest.mark.parametrize("field", ["item", "purpose", "reviewer"])
def test_grant_matches_the_entire_scope(field):
    other = replace(SCOPE, **{field: "other"})
    assert check(grant=replace(GRANT, scope=other))["status"] == "HOLD"


def test_late_support_cannot_repair_intake():
    assert check(grant=replace(GRANT, received=3))["status"] == "HOLD"
    assert check(grant=replace(GRANT, effective=3))["status"] == "HOLD"
    assert check(findings=[FIRST, replace(SECOND, received=3)])["status"] == "HOLD"


def test_copies_do_not_count_and_conflicts_cannot_be_outvoted():
    copy = replace(FIRST, origin="  COLLECTION   Desk ")
    assert check(findings=[FIRST, copy])["status"] == "HOLD"
    assert check(findings=[FIRST, copy, SECOND])["status"] == "FEASIBLE"
    conflict = replace(copy, supports=False, received=12)
    records = [FIRST, SECOND, conflict]
    assert check(at=11, findings=records) == check(at=11)
    assert check(findings=records)["reason"] == "conflicting evidence"
    assert check(findings=records[::-1])["status"] == "HOLD"


def test_revoke_only_when_known_and_effective_by_review_or_decision():
    assert check(at=2, revocations=[Revocation(2, 12)])["status"] == "HOLD"
    assert check(at=2, revocations=[Revocation(3, 12)]) == check(at=2)
    assert check(revocations=[Revocation(13, 11)]) == check()
    assert check(revocations=[Revocation(12, 13)])["status"] == "FEASIBLE"
    assert check(at=13, loan=replace(LOAN, deadline=14), grant=replace(GRANT, expires=15),
                 revocations=[Revocation(13, 13)])["status"] == "HOLD"


def test_full_slot_may_end_at_deadline_but_must_precede_expiry():
    assert check()["status"] == "FEASIBLE"
    assert check(at=2, opening=0)["slot"] == {"start": 2, "finish": 7}
    assert check(at=2, opening=8)["status"] == "HOLD"
    assert check(at=2, free_until=11)["status"] == "HOLD"
    assert check(at=2, grant=replace(GRANT, expires=12))["status"] == "HOLD"
    assert check(at=13, grant=replace(GRANT, expires=15))["status"] == "HOLD"
    assert check(at=13, loan=replace(LOAN, deadline=15))["status"] == "HOLD"


@pytest.mark.parametrize("changes", [
    {"receipt": None}, {"receipt": replace(RECEIPT, start=8)},
    {"receipt": replace(RECEIPT, scope=replace(SCOPE, reviewer="docent"))},
    {"loan": replace(LOAN, review_minutes=0)}, {"opening": True}, {"at": 1},
    {"grant": None}, {"grant": replace(GRANT, expires=None)}, {"revocations": None},
    {"revocations": [Revocation(2, None)]}, {"findings": None},
    {"findings": [FIRST, replace(SECOND, item="vase")]},
    {"findings": [FIRST, replace(SECOND, supports=1)]},
    {"findings": [FIRST, replace(SECOND, origin=" ")]},
])
def test_missing_or_invalid_inputs_hold(changes):
    assert check(**changes)["status"] == "HOLD"
