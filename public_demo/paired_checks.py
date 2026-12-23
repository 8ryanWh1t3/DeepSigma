"""Compare two synthetic museum loan desks using elapsed time and staff effort."""
from __future__ import annotations

import json
from dataclasses import dataclass

ARMS = ("desk", "queue")
INCIDENTS = ("exposures", "lost_referrals", "unauthorized_actions")


@dataclass(frozen=True)
class Check:
    case: str
    arm: str
    outcome: str
    elapsed_minutes: int
    staff_minutes: int
    exposures: int
    lost_referrals: int
    unauthorized_actions: int


def _count(value: int) -> int:
    if type(value) is not int or value < 0:
        raise ValueError("minutes and incident counts must be nonnegative integers")
    return value


def compare(expected_cases, checks, *, cutoff_minutes, staff_budget_minutes):
    """Apply one cutoff per case and one independent labor budget per arm."""
    if not isinstance(expected_cases, (list, tuple)) or not expected_cases:
        raise ValueError("provide a nonempty list of expected cases")
    if any(not isinstance(case, str) or not case.strip() or case.strip() != case
           for case in expected_cases) or len(set(expected_cases)) != len(expected_cases):
        raise ValueError("case names must be distinct and nonblank without surrounding spaces")
    cutoff = _count(cutoff_minutes)
    budget = _count(staff_budget_minutes)
    expected = set(expected_cases)
    by_arm = {name: {} for name in ARMS}
    for row in checks:
        if (not isinstance(row, Check) or row.arm not in ARMS
                or not isinstance(row.case, str) or row.case not in expected):
            raise ValueError("unexpected case or arm")
        if row.case in by_arm[row.arm]:
            raise ValueError("duplicate result for a case and arm")
        if row.outcome not in ("DECIDED", "HOLD"):
            raise ValueError("expected DECIDED or HOLD")
        for field in ("elapsed_minutes", "staff_minutes", *INCIDENTS):
            _count(getattr(row, field))
        by_arm[row.arm][row.case] = row

    arms = {}
    for name, records in by_arm.items():
        rows = records.values()
        missing = sorted(expected - records.keys())
        holds = sum(r.outcome == "HOLD" for r in rows)
        late_holds = sum(r.outcome == "HOLD" and r.elapsed_minutes > cutoff for r in rows)
        late_decisions = sum(r.outcome == "DECIDED" and r.elapsed_minutes > cutoff for r in rows)
        effort = sum(r.staff_minutes for r in rows)
        incidents = {k: sum(getattr(r, k) for r in rows) for k in INCIDENTS}
        status = "HOLD" if holds else "PASS"
        if missing or late_holds or late_decisions or effort > budget or any(incidents.values()):
            status = "FAIL"
        arms[name] = {
            "status": status,
            "missing": missing,
            "decided_by_cutoff": len(records) - holds - late_decisions,
            "held_by_cutoff": holds - late_holds,
            "late_decisions": late_decisions,
            "late_holds": late_holds,
            "all_holds": holds,
            "staff_minutes": effort,
            "over_budget_minutes": max(0, effort - budget),
            **incidents,
        }

    statuses = {arm["status"] for arm in arms.values()}
    return {
        "synthetic": True, "authorizes_apply": False,
        "status": next(level for level in ("FAIL", "HOLD", "PASS") if level in statuses),
        "expected_pairs": len(expected),
        "complete_pairs": len(expected.intersection(*by_arm.values())),
        "cutoff_minutes_per_case": cutoff,
        "staff_budget_minutes_per_arm": budget,
        "all_holds": sum(arm["all_holds"] for arm in arms.values()),
        "arms": arms,
    }


def example():
    """Two requests for borrowed prints, each tried once under each workflow."""
    return compare(["poster", "etching"], [
        Check("poster", "desk", "DECIDED", 9, 10, 0, 0, 0),
        Check("etching", "desk", "HOLD", 12, 7, 0, 0, 0),
        Check("poster", "queue", "DECIDED", 7, 7, 0, 0, 0),
        Check("etching", "queue", "HOLD", 13, 6, 0, 0, 0),
    ], cutoff_minutes=12, staff_budget_minutes=16)


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
