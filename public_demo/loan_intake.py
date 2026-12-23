"""Plan a fictional museum intake. No external bookings or approvals."""
from __future__ import annotations

import json
from dataclasses import dataclass, replace

from .feasibility import Finding, Grant, Loan, Review, Revocation, Scope, _label, _minute, assess
from .loan_corrections import Entry, _name, _snapshot, check


@dataclass(frozen=True)
class Packet:
    loan: Loan
    grant: Grant
    history: tuple[Entry, ...]
    preparation: int
    revocations: tuple[Revocation, ...] = ()


def _propose(packet, screened_at, calendar):
    """Screen strictly before intake. Never repair that screen with a later arrival."""
    loan = packet.loan

    def hold(reason):
        return {"status": "HOLD", "reason": reason, "slot": None,
                "synthetic": True, "authorizes_apply": False}

    if not isinstance(packet.history, (tuple, list)):
        return hold("missing report history")
    try:
        early = _snapshot(packet.history, loan.scope, screened_at)
        # Only grant, reports and revocations visible at the screen can qualify.
        screen = assess(replace(loan, intake=screened_at), packet.grant,
                        list(early.values()), packet.revocations, at=screened_at,
                        opening=loan.intake, free_until=loan.deadline)
        if screen["status"] != "RESERVED":
            return screen
        if _snapshot(packet.history, loan.scope, loan.intake) != early:
            return hold("reports changed since screening")
    except ValueError as exc:
        return hold(str(exc))
    # Check authority again through the actual opening, including existing bookings.
    return check(loan, packet.grant, packet.history, packet.revocations, calendar, at=loan.intake)


def _validate(packets, occupied, *, screened_at, budget):
    """Require distinct items, one reviewer, one intake and known staff charges."""
    if (not isinstance(packets, (list, tuple)) or not packets
            or not isinstance(occupied, (list, tuple))
            or not _minute(screened_at) or not _minute(budget)):
        raise ValueError("invalid batch, calendar, screening time or budget")
    items = set()
    for p in packets:
        if (not isinstance(p, Packet) or not isinstance(p.loan, Loan)
                or not isinstance(p.loan.scope, Scope)
                or not all(map(_minute, (p.preparation, p.loan.intake,
                                         p.loan.deadline, p.loan.review_minutes)))
                or not p.loan.review_minutes or screened_at >= p.loan.intake):
            raise ValueError("invalid packet, screening order or staff minutes")
        scope = p.loan.scope
        if (not all(map(_label, (scope.item, scope.purpose, scope.reviewer)))
                or _name(scope.item) in items or p.loan.intake != packets[0].loan.intake
                or scope.reviewer != packets[0].loan.scope.reviewer):
            raise ValueError("expected distinct items, one intake and one reviewer")
        items.add(_name(scope.item))

    for booking in occupied:
        if (not isinstance(booking, Review) or not isinstance(booking.scope, Scope)
                or not _label(booking.scope.item) or not _label(booking.scope.purpose)
                or _name(booking.scope.item) in items):
            raise ValueError("invalid booking or item already on the calendar")


def plan(packets, occupied, *, screened_at, budget):
    """One reviewer, one intake. Include all preparation in the batch staff minutes."""
    _validate(packets, occupied, screened_at=screened_at, budget=budget)
    calendar = list(occupied)
    preparation = sum(p.preparation for p in packets)
    requested = sum(p.loan.review_minutes for p in packets)
    reserved = 0
    results = {}
    for packet in sorted(packets, key=lambda p: (p.loan.deadline, _name(p.loan.scope.item))):
        loan = packet.loan
        proposal = _propose(packet, screened_at, calendar)
        if proposal["status"] == "RESERVED":
            if preparation + reserved + loan.review_minutes > budget:
                proposal.update(status="HOLD", reason="staff budget exceeded", slot=None)
            else:
                calendar.append(Review(loan.scope, **proposal["slot"]))
                reserved += loan.review_minutes
        results[loan.scope.item] = proposal
    return {"synthetic": True, "authorizes_apply": False, "items": results,
            "preparation": preparation, "reserved_reviews": reserved,
            "planned_minutes": preparation + reserved, "budget": budget,
            "unreserved_reviews": requested - reserved,
            "full_work_shortfall": max(0, preparation + requested - budget)}


def example():
    def packet(item, deadline, duration):
        scope = Scope(item, "study loan", "curator")
        history = (Entry("C1", Finding(item, scope.purpose, "catalog", 1, True)),
                   Entry("L1", Finding(item, scope.purpose, "paper lab", 2, True)))
        return Packet(Loan(scope, 6, deadline, duration), Grant(scope, 1, 1, 20), history, 1)

    chart = packet("chart", 11, 4)
    fan = packet("fan", 15, 3)
    plate = packet("plate", 17, 3)
    catalog, report = fan.history
    objection = replace(report, finding=replace(report.finding, supports=False))
    fix = Entry("L2", replace(report.finding, received=5), replaces="L1")
    fan = replace(fan, history=(catalog, objection, fix))
    packets = [plate, fan, chart]
    calendar = [Review(Scope("scroll", "display", "curator"), 10, 12)]
    return {
        "early": plan(packets, calendar, screened_at=4, budget=13),
        "corrected": plan(packets, calendar, screened_at=5, budget=13),
        "tight": plan(packets, calendar, screened_at=5, budget=9),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
