"""Check the museum's source records and desk time before submitting a loan batch."""
from __future__ import annotations

from dataclasses import dataclass, replace
import json

from .feasibility import Finding, Grant, _blocker, _label, _minute
from .loan_corrections import Entry, _name, _snapshot
from .loan_handoff import _accepted, exhibition
from .loan_intake import _validate


@dataclass(frozen=True)
class Confirmation:
    report: Entry
    root: str
    received: int
    expires: int


def _ready_at(packet, reports, decision, records, at):
    """Return the earliest preparation time or a specific reason to keep the item back."""
    loan, grant = packet.loan, packet.grant
    finish = loan.intake + loan.review_minutes
    if not isinstance(grant, Grant) or not _minute(grant.received):
        return None, "missing grant"
    problem = _blocker(loan, grant, list(reports.values()), packet.revocations, at, finish)
    if problem:
        return None, problem
    if finish > loan.deadline:
        return None, "review would miss deadline"
    known = {e.key: e for e in packet.history if e.finding.received <= at}
    origins, roots, seen = {}, set(), set()
    ready = max(grant.received, grant.effective)
    for record in records:
        if not isinstance(record, Confirmation) or not _minute(record.received):
            raise ValueError("invalid source record or receipt time")
        if record.received > at:
            continue
        row = record.report
        if (not isinstance(row, Entry) or not _label(row.key)
                or not isinstance(row.finding, Finding)
                or not _minute(row.finding.received) or type(row.finding.supports) is not bool):
            raise ValueError("invalid confirmed report")
        if row != known.get(row.key) or row.key in seen:
            return None, "mismatched or duplicate confirmation"
        if (record.received < row.finding.received or not _minute(record.expires)
                or record.expires <= record.received):
            return None, "invalid confirmation dates"
        seen.add(row.key)
        if not _label(record.root):
            return None, "missing source lineage"
        origin, root = _name(row.finding.origin), _name(record.root)
        if origins.setdefault(origin, root) != root:
            return None, "inconsistent source lineage"
        if row.key not in reports:
            # An earlier confirmation cannot stand in for the active replacement.
            continue
        if record.expires <= finish:
            return None, "confirmation outside the review window"
        if root in roots or root == _name(loan.scope.reviewer):
            return None, "independent sources required"
        roots.add(root)
        ready = max(ready, record.received)
    if reports.keys() - seen:
        return None, "missing source confirmation"
    if not _accepted(packet, decision, at) or decision.received < ready:
        return None, "curator must accept the confirmed reports"
    return ready, None


def screen(packets, *, confirmations, acceptances, screened_at, budget):
    """Replay a single preparation desk with a common submission cutoff and no prior bookings."""
    if (not isinstance(packets, (list, tuple)) or not packets
            or not isinstance(confirmations, dict) or not isinstance(acceptances, dict)):
        raise ValueError("expected a batch and two item-indexed records")
    jobs, holds, items = [], {}, set()
    preparation = corrections = reviews = 0
    for packet in packets:
        _validate([packet], [], screened_at=screened_at, budget=budget)
        loan = packet.loan
        item = loan.scope.item
        records = confirmations.get(item, ())
        if (_name(item) in items or loan.intake != packets[0].loan.intake
                or not all(isinstance(x, (list, tuple))
                           for x in (packet.history, packet.revocations, records))):
            raise ValueError("ambiguous item, different intake or invalid records")
        items.add(_name(item))
        reports = _snapshot(packet.history, loan.scope, screened_at)
        revisions = sum(e.finding.received <= screened_at and e.replaces is not None
                        for e in packet.history)
        preparation += packet.preparation
        corrections += revisions
        reviews += loan.review_minutes
        ready, problem = _ready_at(packet, reports, acceptances.get(item), records, screened_at)
        if problem:
            holds[item] = problem
        else:
            jobs.append((ready, item, packet.preparation + revisions))
    if (confirmations.keys() | acceptances.keys()) - {p.loan.scope.item for p in packets}:
        raise ValueError("unknown item in journal")

    cost = preparation + corrections + reviews
    result = {"synthetic": True, "authorizes_apply": False, "status": "HOLD",
              "holds": holds, "preparation": preparation, "corrections": corrections,
              "reviews": reviews, "required_minutes": cost, "staff_shortfall": max(0, cost - budget),
              "desk_shortfall": None, "desk": {}}
    if holds:
        return result

    # With one empty desk and a common cutoff, processing by release time
    # avoids idle time whenever a job is available. This minimizes the final finish.
    cursor = 0
    for ready, item, work in sorted(jobs):
        start = max(ready, cursor)
        cursor = start + work
        result["desk"][item] = {"ready": ready, "start": start, "finish": cursor}
    result["desk_shortfall"] = max(0, cursor - screened_at)
    if not result["desk_shortfall"] and not result["staff_shortfall"]:
        result["status"] = "READY"
    return result


def records():
    """A fictional source journal, including the original objection to the bowl."""
    batch = exhibition()
    bowl, tile = batch["packets"]
    confirmations = {
        "bowl": (Confirmation(bowl.history[0], "register", 1, 15),
                 Confirmation(bowl.history[1], "exam", 2, 15),
                 Confirmation(bowl.history[2], "exam", 4, 15)),
        "tile": (Confirmation(tile.history[0], "register", 1, 15),
                 Confirmation(tile.history[1], "exam", 2, 15)),
    }
    return dict(packets=batch["packets"], acceptances=batch["acceptances"],
                confirmations=confirmations, screened_at=batch["screened_at"], budget=batch["budget"])


def example():
    batch = records()
    journal = batch["confirmations"]
    catalog, exam = journal["tile"]

    def change(**entries):
        return screen(**{**batch, "confirmations": {**journal, **entries}})

    return {
        "objection": screen(**{**batch, "screened_at": 3}),
        "old_confirmation": change(bowl=journal["bowl"][:2]),
        "copied_report": change(tile=(catalog, replace(exam, root=catalog.root))),
        "late_return": change(tile=(catalog, replace(exam, received=4))),
        "short_budget": screen(**{**batch, "budget": 10}),
        "on_time": screen(**batch),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
