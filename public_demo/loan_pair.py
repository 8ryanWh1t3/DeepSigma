"""Replay a fictional side-by-side color check with two curators and one lamp."""
from __future__ import annotations

from dataclasses import replace
import json

from .feasibility import Finding, Review, Revocation, _minute
from .loan_corrections import Entry, _name, _snapshot
from .loan_handoff import Receipt, _accepted
from .loan_sources import _ready_at, records, screen


def _opening(busy, start, limit, duration):
    """Find the first uninterrupted gap and the longest gap across all resources."""
    first = None
    longest = 0
    cursor = start
    for begin, end in sorted(busy) + [(limit, limit)]:
        gap = max(0, min(begin, limit) - cursor)
        longest = max(longest, gap)
        if first is None and gap >= duration:
            first = cursor
        cursor = max(cursor, end)
        if cursor >= limit:
            break
    return {"first": first, "longest": longest}


def _joint_limit(packets, confirmations, at):
    """Only known cutoffs constrain the proposed reservation."""
    limits = []
    for p in packets:
        loan = p.loan
        active = _snapshot(p.history, loan.scope, at)
        limits.extend((loan.deadline, p.grant.expires - 1))
        limits.extend(c.expires - 1 for c in confirmations[loan.scope.item]
                      if c.received <= at and c.report.key in active)
        limits.extend(r.effective - 1 for r in p.revocations if r.received <= at)
    return min(limits)


def _check_review(p, reports, acceptance, receipt, screened_at, start, finish):
    """Keep the original acceptance and test later news only at replay time."""
    scope = p.loan.scope
    selected = _snapshot(p.history, scope, screened_at)
    for at in (start, finish):
        active = _snapshot(p.history, scope, at)
        if active != selected:
            return "reports changed after screening"
        _, problem = _ready_at(p, active, acceptance, reports, at)
        if problem:
            return problem
    if (not isinstance(receipt, Receipt) or receipt.acceptance != acceptance
            or not _accepted(p, receipt.acceptance, screened_at)
            or not isinstance(receipt.review, Review)
            or not _minute(receipt.review.start) or not _minute(receipt.review.finish)
            or receipt.review != Review(scope, start, finish)):
        return "missing or mismatched joint receipt"
    return None


def compare(packets, *, confirmations, acceptances, screened_at, budget,
            calendars, lamp, receipts):
    """Require both curators under the same lamp for the entire interval."""
    if not isinstance(packets, (list, tuple)) or len(packets) != 2:
        raise ValueError("expected a pair")
    # One submission record prices preparation, corrections and both reviews.
    # The reservation reads that record without charging for another intake.
    source = screen(packets, confirmations=confirmations, acceptances=acceptances,
                    screened_at=screened_at, budget=budget)
    first, second = (p.loan for p in packets)
    if first.review_minutes != second.review_minutes or first.scope.purpose != second.scope.purpose:
        raise ValueError("expected the same comparison duration and purpose")
    people = {first.scope.reviewer, second.scope.reviewer}
    if (not isinstance(calendars, dict) or set(calendars) != people
            or not isinstance(receipts, dict)
            or receipts.keys() - {first.scope.item, second.scope.item}):
        raise ValueError("expected a calendar per curator and only known receipts")
    busy = []
    for blocks in [*calendars.values(), lamp]:
        if not isinstance(blocks, (list, tuple)):
            raise ValueError("missing calendar")
        for block in blocks:
            if (not isinstance(block, (tuple, list)) or len(block) != 2
                    or not all(map(_minute, block)) or block[0] >= block[1]):
                raise ValueError("invalid booking")
            busy.append(tuple(block))

    issues = {}
    result = {"synthetic": True, "authorizes_apply": False, "status": "HOLD",
              "source": source, "opening": None, "reservation": None, "escalations": issues}
    if source["staff_shortfall"]:
        issues["funding"] = source["staff_shortfall"]
    if len({_name(person) for person in people}) < 2:
        issues["curators"] = "two distinct curators required"
    if source["holds"]:
        issues["evidence"] = source["holds"]
        return result
    if source["desk_shortfall"]:
        issues["preparation"] = source["desk_shortfall"]

    limit = _joint_limit(packets, confirmations, screened_at)
    opening = _opening(busy, first.intake, limit, first.review_minutes)
    result["opening"] = opening
    start = opening["first"]
    if start is None:
        issues["calendar"] = "no common opening before cutoff"
    if issues:
        return result

    finish = start + first.review_minutes
    result["reservation"] = {"start": start, "finish": finish}
    for p in packets:
        item = p.loan.scope.item
        problem = _check_review(p, confirmations[item], acceptances[item],
                                receipts.get(item), screened_at, start, finish)
        if problem:
            issues.setdefault("review", {})[item] = problem
    if not issues:
        result["status"] = "FEASIBLE"
    return result


def pair():
    """At minute seven a photographer still needs the lamp for one minute."""
    batch = records()
    receipts = {}
    for packet in batch["packets"]:
        scope = packet.loan.scope
        receipts[scope.item] = Receipt(batch["acceptances"][scope.item], Review(scope, 8, 12))
    return dict(**batch, calendars={"Ari": [], "Bea": []}, lamp=[(7, 8)], receipts=receipts)


def example():
    args = pair()
    bowl, tile = args["packets"]
    journal = args["confirmations"]
    objection = Entry("lab3", Finding("bowl", "exhibition", "lab", 12, False), "lab2")
    split = {"Ari": [(7, 8)], "Bea": [(11, 12)]}

    def run(**changes):
        return compare(**{**args, **changes})

    return {
        "first_screen": run(screened_at=3),
        "unconfirmed": run(confirmations={**journal, "bowl": journal["bowl"][:2]}),
        "together": run(),
        "staggered": run(calendars=split),
        "underfunded": run(budget=10),
        "both_gaps": run(calendars=split, budget=10),
        "late_objection": run(packets=[replace(bowl, history=(*bowl.history, objection)), tile]),
        "revoked": run(packets=[bowl, replace(tile, revocations=(Revocation(12, 12),))]),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
