"""Reopen a fictional loan after a source issues a correction. No external effects."""
from __future__ import annotations

import json
from dataclasses import dataclass, replace

from .feasibility import Finding, Grant, Loan, Review, Scope, _label, _minute, assess


@dataclass(frozen=True)
class Entry:
    key: str
    finding: Finding
    replaces: str | None = None


def _name(text):
    return " ".join(text.casefold().split())


def _snapshot(history, scope, at):
    """Resolve explicit, same-origin corrections as of one minute, keeping the input intact."""
    known = {}
    for row in history:
        if not isinstance(row, Entry) or not isinstance(row.finding, Finding) or not _minute(row.finding.received):
            raise ValueError("unknown receipt time")
        f = row.finding
        if f.received > at:
            continue
        if not _label(row.key) or row.key in known or not _label(f.origin) or type(f.supports) is not bool:
            raise ValueError("invalid or duplicate entry")
        if (f.item, f.purpose) != (scope.item, scope.purpose):
            raise ValueError("wrong item or purpose")
        if _name(f.origin) == _name(scope.reviewer):
            raise ValueError("reviewer also supplied evidence")
        known[row.key] = row

    active = dict(known)
    for row in sorted(known.values(), key=lambda r: (r.finding.received, r.key)):
        if row.replaces is None:
            continue
        old = active.get(row.replaces) if _label(row.replaces) else None
        if (old is None or old.finding.received >= row.finding.received
                or _name(old.finding.origin) != _name(row.finding.origin)):
            raise ValueError("missing, stale or unrelated predecessor")
        del active[row.replaces]
    return {key: active[key].finding for key in sorted(active)}


def _calendar(loan, occupied):
    """Subtract the union of half-open busy intervals from the remaining decision window."""
    intervals = []
    for booking in occupied:
        if (not isinstance(booking, Review) or not isinstance(booking.scope, Scope)
                or booking.scope.reviewer != loan.scope.reviewer
                or not _minute(booking.start) or not _minute(booking.finish)
                or booking.finish <= booking.start):
            raise ValueError("invalid reviewer calendar")
        intervals.append((booking.start, booking.finish))
    cursor = loan.intake
    free = longest = 0
    start = None
    # The deadline closes the final free interval.
    for begin, end in sorted(intervals) + [(loan.deadline, loan.deadline)]:
        gap = max(0, min(begin, loan.deadline) - cursor)
        free += gap
        longest = max(longest, gap)
        if start is None and gap >= loan.review_minutes:
            start = cursor
        cursor = max(cursor, end)
        if cursor >= loan.deadline:
            break
    return start, {"free_minutes": free, "longest_opening": longest,
                   "shortfall": max(0, loan.review_minutes - free)}


def check(loan, grant, history, revocations, occupied, *, at, receipt=None):
    """Replay a fresh intake against the named reviewer's fixed schedule and dated records."""
    def hold(reason):
        return {"status": "HOLD", "reason": reason, "slot": None,
                "synthetic": True, "authorizes_apply": False}

    if (not isinstance(loan, Loan) or not isinstance(loan.scope, Scope)
            or not _label(loan.scope.reviewer)
            or not all(_minute(t) for t in (loan.intake, loan.deadline, loan.review_minutes, at))
            or not loan.review_minutes or at < loan.intake or loan.deadline < loan.intake
            or not isinstance(history, (list, tuple)) or not isinstance(occupied, (list, tuple))):
        return hold("incomplete request or calendar")
    try:
        findings = _snapshot(history, loan.scope, loan.intake)
        start, capacity = _calendar(loan, occupied)
    except ValueError as exc:
        return hold(str(exc))

    context = {"active_at_intake": list(findings), "capacity": capacity}
    if start is None:
        reason = "too few free minutes" if capacity["shortfall"] else "no uninterrupted opening"
        return {**context, **hold(reason)}
    result = assess(loan, grant, list(findings.values()), revocations, at=at,
                    opening=start, free_until=start + loan.review_minutes, receipt=receipt)
    if result["status"] != "HOLD" and at > loan.intake:
        try:
            if _snapshot(history, loan.scope, at) != findings:
                result = hold("findings changed, reopen for a full review")
        except ValueError as exc:
            result = hold(str(exc))
    return {**context, **result}


def example():
    scope = Scope("linocut", "reading room loan", "curator")
    earlier = Loan(scope, intake=3, deadline=15, review_minutes=4)
    reopened = replace(earlier, intake=4)
    grant = Grant(scope, received=1, effective=1, expires=16)
    catalog = Finding(scope.item, scope.purpose, "collections", 1, True)
    report = Finding(scope.item, scope.purpose, "conservation", 2, False)
    history = [Entry("C1", catalog), Entry("R1", report),
               Entry("R2", replace(report, received=4, supports=True), replaces="R1")]
    other = Scope("vase", "display review", "curator")
    busy = [Review(other, 5, 8), Review(other, 12, 15)]
    receipt = Review(scope, 8, 12)
    return {
        "initial": check(earlier, grant, history, [], busy, at=3),
        "reopened": check(reopened, grant, history, [], busy, at=4),
        "recorded": check(reopened, grant, history, [], busy, at=12, receipt=receipt),
        "fragmented": check(reopened, grant, history, [], [Review(other, 7, 12)], at=4),
        "overbooked": check(reopened, grant, history, [], busy + [Review(other, 8, 12)], at=4),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
