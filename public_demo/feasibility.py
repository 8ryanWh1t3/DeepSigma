"""Replay one fictional museum loan against a declared reviewer opening."""
from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Scope:
    item: str
    purpose: str
    reviewer: str


@dataclass(frozen=True)
class Loan:
    scope: Scope
    intake: int
    deadline: int
    review_minutes: int


@dataclass(frozen=True)
class Grant:
    scope: Scope
    received: int
    effective: int
    expires: int


@dataclass(frozen=True)
class Finding:
    item: str
    purpose: str
    origin: str
    received: int
    supports: bool


@dataclass(frozen=True)
class Revocation:
    received: int
    effective: int


@dataclass(frozen=True)
class Review:
    scope: Scope
    start: int
    finish: int


def _minute(value):
    return type(value) is int and value >= 0


def _label(value):
    return isinstance(value, str) and bool(value.strip())


def _blocker(loan, grant, findings, revocations, at, finish):
    """Consult only records received by this checkpoint, including ties."""
    if grant.received > at or grant.scope != loan.scope:
        return "missing or out-of-scope grant"
    if not _minute(grant.effective) or not _minute(grant.expires) or not grant.effective <= at < grant.expires:
        return "grant inactive"
    if finish >= grant.expires:
        return "review reaches grant expiry"
    for change in revocations:
        if not isinstance(change, Revocation) or not _minute(change.received):
            return "unknown revocation record"
        if change.received <= at:
            if not _minute(change.effective) or change.effective <= max(at, finish):
                return "grant revoked or unavailable through review"

    origins = set()
    for finding in findings:
        if not isinstance(finding, Finding) or not _minute(finding.received):
            return "unknown evidence record"
        if finding.received > at:
            continue
        if (finding.item, finding.purpose) != (loan.scope.item, loan.scope.purpose):
            return "evidence outside request scope"
        if not _label(finding.origin) or type(finding.supports) is not bool:
            return "incomplete evidence"
        if not finding.supports:
            return "conflicting evidence"
        origins.add(" ".join(finding.origin.casefold().split()))
    if len(origins) < 2:
        return "two independent origins required"
    return None


def assess(loan, grant, findings, revocations, *, at, opening, free_until, receipt=None):
    """Reconstruct intake, then recheck at the requested minute. No booking or approval occurs."""
    def result(status, reason, slot=None):
        return {"status": status, "reason": reason, "slot": slot,
                "synthetic": True, "authorizes_apply": False}

    if (not isinstance(loan, Loan) or not isinstance(loan.scope, Scope)
            or not all(_label(x) for x in (loan.scope.item, loan.scope.purpose, loan.scope.reviewer))
            or not isinstance(grant, Grant) or not _minute(grant.received)
            or not isinstance(findings, (list, tuple)) or not isinstance(revocations, (list, tuple))):
        return result("HOLD", "incomplete intake")
    clocks = at, opening, free_until, loan.intake, loan.deadline, loan.review_minutes
    if not all(map(_minute, clocks)) or not loan.review_minutes or at < loan.intake:
        return result("HOLD", "invalid clock or duration")

    start = max(loan.intake, opening)
    finish = start + loan.review_minutes
    # Later evidence cannot retroactively justify the intake reservation.
    for checkpoint in (loan.intake, at):
        reason = _blocker(loan, grant, findings, revocations, checkpoint, finish)
        if reason:
            return result("HOLD", reason)
    if finish > min(free_until, loan.deadline) or at > loan.deadline:
        return result("HOLD", "insufficient review time or missed deadline")

    slot = {"start": start, "finish": finish}
    if at < finish:
        return result("RESERVED", "awaiting full review", slot)
    if (not isinstance(receipt, Review) or not _minute(receipt.start) or not _minute(receipt.finish)
            or receipt != Review(loan.scope, start, finish)):
        return result("HOLD", "missing or mismatched review receipt")
    return result("FEASIBLE", "review recorded and authority rechecked", slot)


def example():
    scope = Scope("etching", "gallery loan", "registrar")
    loan = Loan(scope, intake=2, deadline=12, review_minutes=5)
    grant = Grant(scope, received=1, effective=1, expires=13)
    records = [Finding("etching", "gallery loan", "collections", 1, True),
               Finding("etching", "gallery loan", "conservation", 2, True)]
    receipt = Review(scope, 7, 12)
    change = Revocation(received=12, effective=12)
    window = {"opening": 7, "free_until": 12}
    return {
        "intake": assess(loan, grant, records, [change], at=2, **window),
        "unchanged_grant": assess(loan, grant, records, [], at=12, receipt=receipt, **window),
        "revoked_at_finish": assess(loan, grant, records, [change], at=12, receipt=receipt, **window),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
