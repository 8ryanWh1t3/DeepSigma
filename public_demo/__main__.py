"""Run the offline decision replay or the separate organizational CI8 example."""
from __future__ import annotations

import argparse
import json


def decision_cases():
    from .replay import example, replay

    missing = example()
    del missing["events"][6]["observed"]

    drift = example()
    claim, _, review, patch = drift["events"][:4]
    review.update(intent="reindex", owner="curator", basis="ticket")
    patch.update({key: claim[key] for key in ("intent", "owner", "basis")})

    return {
        "complete": replay(example()),
        "missing_observation": replay(missing),
        "drift_return": replay(drift),
    }


def cohort_cases():
    from .ci8 import score_ci8

    # Independent synthetic cohort. Each row declares numerator, denominator and ceiling.
    measures = {
        "drift_velocity": (2, 10, 1),
        "decision_coverage": (9, 10, None),
        "assumption_health": (8, 10, None),
        "contradiction_rate": (1, 1000, 10),
        "provenance_coverage": (10, 10, None),
        "loop_closure": (8, 10, None),
        "patch_latency": (6, 2, 10),
        "calibration": (1, 10, None),
    }
    rows = {
        name: {
            "cohort": "demo", "window": "2026-Q3", "world_model": "demo-v1",
            "complete": True, "evidence_ids": ["record-" + name],
            "numerator": n, "denominator": d, "ceiling": ceiling,
        }
        for name, (n, d, ceiling) in measures.items()
    }
    return {
        "complete": score_ci8(rows),
        "missing_patch_latency": score_ci8({k: v for k, v in rows.items() if k != "patch_latency"}),
    }


def show_decisions(cases):
    complete = cases["complete"]
    missing = cases["missing_observation"]
    drift = cases["drift_return"]
    distances = [r["displacement"] for r in drift["receipts"]]
    print("Deep Sigma | One catalog correction, three synthetic histories")
    print(f"{complete['status']:<10}The auditor verified the correction and recorded a lesson.")
    print(f"{missing['status']:<10}All {len(missing['receipts'])} records remain. The auditor's observation is missing.")
    print(f"{drift['status']:<10}At review, intent and evidence basis both differed from the claim.")
    print(f"          Differences from the original peaked at {max(distances)} and ended at {distances[-1]}.")
    print("This replay cannot authorize or apply a change.")


def show_cohort(cases):
    full = cases["complete"]
    partial = cases["missing_patch_latency"]
    score = full["scores"]["patch_latency"]
    weight = full["weights_pct"]["patch_latency"]
    print("Deep Sigma | Organizational CI8 | Independent synthetic cohort")
    print(f"{full['status']:<10}{full['total']:g}/100 across {len(full['scores'])} measures with fixed weights.")
    print(f"          Patch latency scored {score:g}/100. Its {weight}% weight contributed {score * weight / 100:g} points.")
    print(f"{partial['status']:<10}Without patch latency, {len(partial['scores'])} scores remain visible and the total is withheld.")
    print("This score cannot authorize a change.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demo", nargs="?", choices=("replay", "ci8"), default="replay")
    parser.add_argument("--json", action="store_true", help="Print complete results as JSON")
    args = parser.parse_args()
    cohort = args.demo == "ci8"
    cases = cohort_cases() if cohort else decision_cases()
    if args.json:
        print(json.dumps({
            "synthetic": True,
            "authorizes_apply": any(case["authorizes_apply"] for case in cases.values()),
            "cases": cases,
        }, indent=2, allow_nan=False))
    elif cohort:
        show_cohort(cases)
    else:
        show_decisions(cases)


if __name__ == "__main__":
    main()
