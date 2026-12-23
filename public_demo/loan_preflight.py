"""Protect one joint review and a stock check before submitting two museum loans."""
from __future__ import annotations

from dataclasses import replace
import json

from .feasibility import Revocation, _minute
from .loan_corrections import _name
from .loan_pair import _joint_limit, _opening, pair
from .loan_reading import Note, read_notes, review
from .loan_sources import screen


def _blocks(entries):
    if not isinstance(entries, (tuple, list)):
        raise ValueError("missing calendar")
    for interval in entries:
        if (not isinstance(interval, (tuple, list)) or len(interval) != 2
                or not all(map(_minute, interval)) or interval[0] >= interval[1]):
            raise ValueError("invalid calendar interval")
        yield tuple(interval)


def preflight(batch, notes, *, canceled, fixed_stock=None):
    """Replay one minute of checks by both curators before the submission cutoff."""
    packets = batch["packets"]
    at, budget = batch["screened_at"], batch["budget"]
    if (not _minute(at) or at == 0 or len(packets) != 2
            or {p.loan.scope.item for p in packets} != {"bowl", "tile"}):
        raise ValueError("expected a bowl, a tile and time for preflight")

    def inspect(time):
        return screen(packets, confirmations=batch["confirmations"],
                      acceptances=batch["acceptances"], screened_at=time, budget=budget)

    early = inspect(at - 1)
    source = inspect(at)
    loans = {p.loan.scope.item: p.loan for p in packets}
    bowl, tile = loans["bowl"], loans["tile"]
    people = {loan.scope.reviewer for loan in loans.values()}
    if (len({_name(person) for person in people}) != 2 or set(batch["calendars"]) != people
            or bowl.review_minutes != tile.review_minutes or bowl.scope.purpose != tile.scope.purpose):
        raise ValueError("expected two distinct curators for the same review")
    busy = {person: list(_blocks(slots)) for person, slots in batch["calendars"].items()}
    lamp = list(_blocks(batch["lamp"]))
    owner = busy[bowl.scope.reviewer]
    if fixed_stock is not None:
        if not _minute(fixed_stock) or not bowl.intake <= fixed_stock < bowl.deadline:
            raise ValueError("stock check outside the bowl window")

    # Keep the full price even when evidence or the calendar prevents submission.
    notes = tuple(notes)
    opening, submission = [read_notes(notes, at=t, canceled=canceled) for t in (at - 1, at)]
    extra_minutes = len(people) + 1  # One per curator and one for the stock check.
    required = source["required_minutes"] + extra_minutes
    issues = {}
    result = dict(synthetic=True, authorizes_apply=False, status="HOLD",
                  preflight=opening, submission=submission, issues=issues,
                  required_minutes=required, stock=None, replay=None)
    if opening["issues"] or submission["issues"]:
        issues["reading"] = "resolve missing support or contrary wording"
    if early["holds"] or source["holds"]:
        issues["records"] = {"preflight": early["holds"], "submission": source["holds"]}
    if source["desk_shortfall"]:
        issues["preparation"] = source["desk_shortfall"]
    if required > budget:
        issues["staff"] = required - budget
    if any(begin < at and end > at - 1 for rows in busy.values() for begin, end in rows):
        issues["preflight"] = "curator busy before submission"
    if issues:
        return result

    # Only known records set the horizon. Keep future receipts out of planning.
    if fixed_stock is not None:
        if any(start <= fixed_stock < end for start, end in owner):
            issues["stock"] = "stock check overlaps another booking"
            return result
        owner.append((fixed_stock, fixed_stock + 1))
    obstacles = [*lamp, *(block for rows in busy.values() for block in rows)]
    deadline = min(bowl.deadline, tile.deadline)
    slot = _opening(obstacles, bowl.intake, deadline, bowl.review_minutes)["first"]
    if slot is None:
        issues["calendar"] = "no common opening"
        return result
    finish = slot + bowl.review_minutes
    if finish > _joint_limit(packets, batch["confirmations"], at):
        issues["coverage"] = "grant or confirmation ends before review clears"
        return result

    # Every feasible review consumes the same number of free bowl-curator minutes.
    # A flexible one-minute stock check can use any remaining minute in that window.
    stock = fixed_stock
    if stock is None:
        stock = _opening([*owner, (slot, finish)], bowl.intake, bowl.deadline, 1)["first"]
        if stock is None:
            issues["stock"] = "no minute left for the stock check"
            return result
        owner.append((stock, stock + 1))

    result["stock"] = {"reviewer": bowl.scope.reviewer, "start": stock, "finish": stock + 1}
    replay = review(dict(batch, calendars=busy, budget=budget - extra_minutes), notes, canceled=canceled)
    result["replay"] = replay
    if replay["status"] == "CONSISTENT":
        result["status"] = "CONSISTENT"
    else:
        issues["review"] = "inspect the joint receipts and both readings"
    return result


def example():
    batch = dict(pair(), budget=14)
    bowl, tile = batch["packets"]
    photo = Note("lab", "macro photo", 4, "continuous")
    sketch = Note("curator", "field sketch", 5, "unbroken")
    split = Note("courier", "unpacking log", 12, "split")

    def run(*extra, fixed=None, drawing=sketch, **changes):
        return preflight(dict(batch, **changes), [photo, drawing, *extra],
                         canceled={"courier": 5}, fixed_stock=fixed)

    return {
        "fixed": run(fixed=9),
        "flexible": run(),
        "stock_conflict": run(fixed=7, calendars={"Ari": [(7, 8)], "Bea": []}),
        "late_sketch": run(drawing=replace(sketch, received=6)),
        "known_revocation": run(packets=[replace(bowl, revocations=(Revocation(5, 12),)), tile]),
        "late_revocation": run(packets=[replace(bowl, revocations=(Revocation(12, 12),)), tile]),
        "short_budget": run(budget=13),
        "early_warning": run(replace(split, received=5)),
        "at_noon": run(split),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
