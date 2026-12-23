"""Protect the last feasible start of a small group of fictional museum reviews."""
from __future__ import annotations

from dataclasses import replace
from functools import lru_cache
import json

from .feasibility import Finding, Grant, Loan, Review, Revocation, Scope
from .loan_corrections import Entry, _name, check
from .loan_intake import Packet, _propose, _validate


def _limit(packet):
    """Latest finish for an already screened packet. Only use facts known by intake."""
    loan = packet.loan
    limits = [loan.deadline, packet.grant.expires - 1]
    limits.extend(r.effective - 1 for r in packet.revocations if r.received <= loan.intake)
    return min(limits)


def _first_starts(items, occupied):
    """Return a solver for this curator's fixed calendar. Times are integer minutes."""
    busy = sorted(occupied, key=lambda b: b.finish, reverse=True)
    limits = {name: _limit(p) for name, p in items.items()}

    @lru_cache(maxsize=None)
    def starts(group):
        # For each possible first item, find its latest start that leaves room for
        # the whole suffix. All loans share an intake and can use earlier openings.
        options = {}
        for name in group:
            loan = items[name].loan
            end = limits[name]
            if len(group) > 1:
                suffix = starts(tuple(other for other in group if other != name))
                if not suffix:
                    continue
                end = min(end, max(suffix.values()))
            for booking in busy:
                if booking.start < end and booking.finish > end - loan.review_minutes:
                    end = booking.start
            start = end - loan.review_minutes
            if start >= loan.intake:
                options[name] = start
        return options

    return starts


def reserve(packets, occupied, *, preferred, screened_at, budget):
    """Try the requested first item only if all higher-priority work remains feasible."""
    _validate(packets, occupied, screened_at=screened_at, budget=budget)
    if len(packets) > 8 or preferred not in [p.loan.scope.item for p in packets]:
        raise ValueError("expected at most eight requests and an exact first choice")
    preparation = sum(p.preparation for p in packets)
    planned = preparation
    full = preparation + sum(p.loan.review_minutes for p in packets)
    eligible, holds = {}, {}
    for p in sorted(packets, key=lambda p: _name(p.loan.scope.item)):
        result = _propose(p, screened_at, occupied)
        if result["status"] == "RESERVED":
            eligible[p.loan.scope.item] = p
        else:
            holds[p.loan.scope.item] = result["reason"]

    starts = _first_starts(eligible, occupied)
    group = ()
    for name in sorted(eligible, key=lambda n: (_limit(eligible[n]), _name(n))):
        cost = eligible[name].loan.review_minutes
        if planned + cost > budget:
            holds[name] = "staff budget exceeded"
        elif not starts((*group, name)):
            holds[name] = "no joint opening"
        else:
            group += (name,)
            planned += cost

    # Place the proven order as early as possible. The reverse pass proves a
    # boundary, not an instruction to wait until the last possible minute.
    order, slots, calendar = [], {}, list(occupied)
    cursor = packets[0].loan.intake
    first_choices = starts(group)
    while group:
        choices = {n: t for n, t in starts(group).items() if t >= cursor}
        name = preferred if not order and preferred in choices else next(iter(choices))
        packet = eligible[name]
        result = _propose(packet, screened_at, calendar)
        if result["status"] != "RESERVED" or result["slot"]["start"] > choices[name]:
            raise RuntimeError("could not reproduce the calendar proof")
        slots[name] = result["slot"]
        order.append(name)
        # Close the whole prefix so a short job cannot backfill a gap ahead
        # of the requested first review. Idle minutes carry no labor charge.
        cursor = slots[name]["finish"]
        calendar.append(Review(packet.loan.scope, packet.loan.intake, cursor))
        group = tuple(other for other in group if other != name)

    disposition = "HOLD"
    if preferred in slots:
        disposition = "FIRST" if order[0] == preferred else "LATER"
    return {"synthetic": True, "authorizes_apply": False, "preferred": preferred,
            "disposition": disposition, "latest_if_first": first_choices,
            "order": order, "slots": slots, "holds": holds,
            "preparation": preparation, "planned_minutes": planned,
            "unreserved_reviews": full - planned, "full_work_shortfall": max(0, full - budget)}


def replay(packets, occupied, *, receipts, preferred, screened_at, budget):
    """Rebuild the intake plan, then check each reserved interval against dated events."""
    plan = reserve(packets, occupied, preferred=preferred, screened_at=screened_at, budget=budget)
    if not isinstance(receipts, dict) or receipts.keys() - plan["slots"].keys():
        raise ValueError("expected receipts keyed only by reserved items")
    items = {p.loan.scope.item: p for p in packets}
    outcomes, calendar = {}, list(occupied)
    for name in plan["order"]:
        packet = items[name]
        slot = Review(packet.loan.scope, **plan["slots"][name])
        args = packet.loan, packet.grant, packet.history, packet.revocations, calendar
        result = check(*args, at=slot.start)
        if result["status"] == "RESERVED":
            result = check(*args, at=slot.finish, receipt=receipts.get(name))
        outcomes[name] = result
        # A failed checkpoint cannot give its interval to an earlier request.
        calendar.append(Review(packet.loan.scope, packet.loan.intake, slot.finish))
    return {"plan": plan, "outcomes": outcomes}


def example():
    def packet(item, deadline, duration):
        scope = Scope(item, "study loan", "curator")
        history = tuple(Entry(origin, Finding(item, scope.purpose, origin, 2, True))
                        for origin in ("catalog", "studio"))
        return Packet(Loan(scope, 6, deadline, duration), Grant(scope, 1, 1, 21), history, 1)

    seal, textile, lamp = packet("seal", 13, 3), packet("textile", 13, 3), packet("lamp", 18, 2)
    options = dict(preferred="lamp", screened_at=4, budget=11)
    receipts = {"seal": Review(seal.loan.scope, 6, 9),
                "textile": Review(textile.loan.scope, 9, 12),
                "lamp": Review(lamp.loan.scope, 12, 14)}
    return {
        "one_urgent": reserve([seal, lamp], [], **options),
        "two_urgent": replay([seal, textile, lamp], [], receipts=receipts, **options),
        "revoked": replay([replace(seal, revocations=(Revocation(9, 9),)), textile, lamp],
                          [], receipts=receipts, **options),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
