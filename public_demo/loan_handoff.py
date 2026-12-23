"""Audit a fictional exhibition handoff across named curator calendars."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, replace
import json

from .feasibility import Finding, Grant, Loan, Review, Revocation, Scope, _minute
from .loan_corrections import Entry, _name, _snapshot
from .loan_intake import Packet, _validate
from .loan_queue import replay, reserve


@dataclass(frozen=True)
class Acceptance:
    grant: Grant
    reports: tuple[Entry, ...]
    received: int


@dataclass(frozen=True)
class Receipt:
    acceptance: Acceptance
    review: Review


def _accepted(packet, decision, screened_at):
    """The named curator must have seen the grant and every active report."""
    if (not isinstance(decision, Acceptance) or not _minute(decision.received)
            or decision.received > screened_at or not isinstance(decision.grant, Grant)):
        return False
    grant = decision.grant
    if (grant != packet.grant or grant.scope != packet.loan.scope
            or not all(map(_minute, (grant.received, grant.effective, grant.expires)))
            or grant.received > decision.received
            or not grant.effective <= decision.received < grant.expires):
        return False
    active = _snapshot(packet.history, packet.loan.scope, screened_at)
    known = {e.key: e for e in packet.history if e.finding.received <= screened_at}
    return (decision.reports == tuple(known[key] for key in active)
            and all(_minute(e.finding.received) and e.finding.received <= decision.received
                    and type(e.finding.supports) is bool for e in decision.reports))


def audit(packets, *, acceptances, receipts, screened_at, budget):
    """Check the entire proposed batch before replaying any recorded reviews."""
    if (not isinstance(packets, (list, tuple)) or not packets
            or not isinstance(acceptances, dict) or not isinstance(receipts, dict)):
        raise ValueError("expected a batch and two item-indexed records")
    groups, reviewers, items = defaultdict(list), {}, set()
    corrections = 0
    for p in packets:
        _validate([p], [], screened_at=screened_at, budget=budget)
        scope = p.loan.scope
        name = _name(scope.reviewer)
        if (reviewers.setdefault(name, scope.reviewer) != scope.reviewer
                or _name(scope.item) in items or p.loan.intake != packets[0].loan.intake):
            raise ValueError("ambiguous reviewer, repeated item or different intake")
        if not isinstance(p.history, (tuple, list)):
            raise ValueError("missing history")
        # Validate the full intake history before pricing one minute per revision.
        _snapshot(p.history, scope, p.loan.intake)
        corrections += sum(e.finding.received <= p.loan.intake and e.replaces is not None
                           for e in p.history)
        groups[scope.reviewer].append(p)
        items.add(_name(scope.item))
    names = {p.loan.scope.item for p in packets}
    if (acceptances.keys() | receipts.keys()) - names:
        raise ValueError("unknown item in handoff")
    preparation = sum(p.preparation for p in packets)
    reviews = sum(p.loan.review_minutes for p in packets)
    total = preparation + corrections + reviews
    result = {"synthetic": True, "authorizes_apply": False, "status": "HOLD",
              "preparation": preparation, "corrections": corrections, "reviews": reviews,
              "required_minutes": total, "staff_shortfall": max(0, total - budget),
              "holds": {}, "slots": {}, "outcomes": {}}
    calendars = []
    for curator, jobs in sorted(groups.items()):
        # Test the calendar independently. Funding is checked once for the whole group.
        args = dict(screened_at=screened_at, budget=total,
                    preferred=min(p.loan.scope.item for p in jobs))
        plan = reserve(jobs, [], **args)
        result["holds"].update(plan["holds"])
        for p in jobs:
            item = p.loan.scope.item
            if not _accepted(p, acceptances.get(item), screened_at):
                result["holds"].setdefault(item, "missing or stale acceptance")
        calendars.append((curator, jobs, args, plan))
    if result["staff_shortfall"] or result["holds"]:
        return result

    for curator, jobs, args, plan in calendars:
        matching = {}
        for p in jobs:
            item = p.loan.scope.item
            receipt = receipts.get(item)
            if (isinstance(receipt, Receipt) and receipt.acceptance == acceptances[item]
                    and _accepted(p, receipt.acceptance, screened_at)):
                matching[item] = receipt.review
        checked = replay(jobs, [], receipts=matching, **args)
        result["slots"][curator] = plan["slots"]
        result["outcomes"].update(checked["outcomes"])
    for item, outcome in result["outcomes"].items():
        if outcome["status"] != "FEASIBLE":
            result["holds"][item] = outcome["reason"]
    if not result["holds"]:
        result["status"] = "FEASIBLE"
    return result


def exhibition(*, shared=False):
    """Two independent fictional assignments, or both assigned to one curator."""
    packets, acceptances, receipts = [], {}, {}
    for item, curator in (("bowl", "Ari"), ("tile", "Ari" if shared else "Bea")):
        scope = Scope(item, "exhibition", curator)
        grant = Grant(scope, 1, 1, 15)
        catalog = Entry("catalog", Finding(item, scope.purpose, "registry", 1, True))
        lab = Entry("lab1", Finding(item, scope.purpose, "lab", 2, item != "bowl"))
        history = (catalog, lab)
        if item == "bowl":
            history += (Entry("lab2", replace(lab.finding, received=4, supports=True), "lab1"),)
        packets.append(Packet(Loan(scope, 7, 12, 4), grant, history, 1))
        acceptance = Acceptance(grant, (catalog, history[-1]), 5)
        acceptances[item] = acceptance
        receipts[item] = Receipt(acceptance, Review(scope, 7, 11))
    return dict(packets=packets, acceptances=acceptances, receipts=receipts,
                screened_at=6, budget=11)


def example():
    batch = exhibition()
    bowl, tile = batch["packets"]
    old = replace(batch["acceptances"]["bowl"], reports=bowl.history[:2], received=3)
    revoked = replace(bowl, revocations=(Revocation(11, 11),))
    return {
        "old_acceptance": audit(**{**batch, "acceptances": {**batch["acceptances"], "bowl": old}}),
        "same_curator": audit(**exhibition(shared=True)),
        "short_budget": audit(**{**batch, "budget": 10}),
        "accepted": audit(**batch),
        "revoked": audit(**{**batch, "packets": [revoked, tile]}),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
