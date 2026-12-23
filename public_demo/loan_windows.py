"""Test whether a corrected fictional loan still fits a curator's calendar."""
from __future__ import annotations

from dataclasses import replace
import json

from .feasibility import Finding, Review, Revocation, Scope, _minute
from .loan_corrections import Entry, _calendar, _snapshot, check
from .loan_handoff import Receipt, _accepted
from .loan_intake import _validate
from .loan_sources import _ready_at, records, screen


def _openings(loan, occupied, limit):
    """Find both boundaries without assuming that free minutes are consecutive."""
    start, capacity = _calendar(replace(loan, deadline=limit), occupied)
    if start is None:
        return None, None, capacity
    end = limit
    for busy in sorted(occupied, key=lambda row: row.finish, reverse=True):
        if busy.start < end and busy.finish > end - loan.review_minutes:
            end = busy.start
    return start, end - loan.review_minutes, capacity


def replay(packet, *, confirmations, acceptance, occupied, screened_at, budget, receipt=None):
    """Preserve the screen and reservation even if the recorded review later fails."""
    _validate([packet], occupied, screened_at=screened_at, budget=budget)
    loan = packet.loan
    item = loan.scope.item
    submission = screen([packet], confirmations={item: confirmations},
                        acceptances={item: acceptance}, screened_at=screened_at, budget=budget)
    result = dict(synthetic=True, authorizes_apply=False, status="HOLD", screened_at=screened_at,
                  required_minutes=submission["required_minutes"],
                  staff_shortfall=submission["staff_shortfall"],
                  preparation_shortfall=submission["desk_shortfall"],
                  capacity=None, latest_start=None, reservation=None, escalations={})
    issues = result["escalations"]
    if submission["staff_shortfall"]:
        issues["staff"] = "cover the full work estimate"
    if submission["holds"]:
        issues["evidence"] = submission["holds"][item]
        return result
    if submission["desk_shortfall"]:
        issues["preparation"] = "preparation missed the submission cutoff"

    # The deadline is inclusive. A report, grant or delegation ending at finish
    # cannot support a completed review. Later news only enters the replay below.
    active = _snapshot(packet.history, loan.scope, screened_at)
    limits = [loan.deadline, packet.grant.expires - 1]
    limits.extend(c.expires - 1 for c in confirmations
                  if c.received <= screened_at and c.report.key in active)
    limits.extend(r.effective - 1 for r in packet.revocations if r.received <= screened_at)
    start, latest, capacity = _openings(loan, occupied, min(limits))
    result.update(capacity=capacity, latest_start=latest)
    if start is None:
        issues["calendar"] = ("too few free minutes" if capacity["shortfall"]
                              else "no uninterrupted opening")
    if issues:
        return result

    finish = start + loan.review_minutes
    result["reservation"] = {"start": start, "finish": finish}
    for at in (start, finish):
        reports = _snapshot(packet.history, loan.scope, at)
        if reports != active:
            issues["evidence"] = "reports changed after screening"
            return result
        _, problem = _ready_at(packet, reports, acceptance, confirmations, at)
        if problem:
            issues["evidence"] = problem
            return result

    # Bind the actual review to the same accepted grant and reports.
    if (not isinstance(receipt, Receipt) or receipt.acceptance != acceptance
            or not _accepted(packet, receipt.acceptance, screened_at)
            or not isinstance(receipt.review, Review)
            or not _minute(receipt.review.start) or not _minute(receipt.review.finish)
            or receipt.review != Review(loan.scope, start, finish)):
        issues["receipt"] = "missing or mismatched review receipt"
        return result
    final = check(loan, packet.grant, packet.history, packet.revocations,
                  occupied, at=finish, receipt=receipt.review)
    if final["status"] != "FEASIBLE":
        issues["receipt"] = final["reason"]
        return result
    result["status"] = "FEASIBLE"
    return result


def bowl():
    """A four-minute review with a separate booking at the start of intake."""
    batch = records()
    packet = batch["packets"][0]
    curator = packet.loan.scope.reviewer
    accepted = batch["acceptances"]["bowl"]
    busy = Review(Scope("vase", "conservation", curator), 7, 8)
    return dict(packet=packet, confirmations=batch["confirmations"]["bowl"],
                acceptance=accepted, occupied=[busy], screened_at=6, budget=6,
                receipt=Receipt(accepted, Review(packet.loan.scope, 8, 12)))


def example():
    args = bowl()
    packet, busy = args["packet"], args["occupied"][0]
    objection = Entry("lab3", Finding("bowl", "exhibition", "lab", 12, False), "lab2")
    return {
        "original": replay(**{**args, "screened_at": 3}),
        "unconfirmed": replay(**{**args, "confirmations": args["confirmations"][:-1]}),
        "last_opening": replay(**args),
        "interrupted": replay(**{**args, "occupied": [replace(busy, start=9, finish=10)]}),
        "two_shortfalls": replay(**{**args, "occupied": [replace(busy, finish=9)], "budget": 5}),
        "late_objection": replay(**{**args, "packet": replace(
            packet, history=(*packet.history, objection))}),
        "revoked": replay(**{**args, "packet": replace(
            packet, revocations=(Revocation(12, 12),))}),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
