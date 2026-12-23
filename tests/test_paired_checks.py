from dataclasses import replace

import pytest

from public_demo.paired_checks import Check, compare, example


def pair():
    return [Check("poster", arm, "DECIDED", 12, 16, 0, 0, 0) for arm in ("desk", "queue")]


def report(rows, cases=("poster",)):
    return compare(cases, rows, cutoff_minutes=12, staff_budget_minutes=16)


def test_equal_limits_are_inclusive_and_arm_order_is_irrelevant():
    rows = pair()
    result = report(rows)
    assert report(reversed(rows)) == result
    assert result["status"] == "PASS"
    assert result["complete_pairs"] == result["expected_pairs"] == 1
    assert result["all_holds"] == 0
    assert result["synthetic"] and not result["authorizes_apply"]


def test_same_case_held_in_both_arms_counts_twice():
    result = report([replace(row, outcome="HOLD") for row in pair()])
    assert result["status"] == "HOLD"
    assert result["all_holds"] == 2
    for arm in result["arms"].values():
        assert arm["held_by_cutoff"] == 1
        assert arm["decided_by_cutoff"] == arm["late_holds"] == arm["late_decisions"] == 0


@pytest.mark.parametrize("outcome", ["DECIDED", "HOLD"])
def test_late_case_fails_even_with_spare_labor(outcome):
    first, second = pair()
    result = report([first, replace(second, outcome=outcome, elapsed_minutes=13, staff_minutes=1)])
    late = result["arms"]["queue"]
    assert result["status"] == late["status"] == "FAIL"
    assert late["late_holds"] == late["all_holds"] == int(outcome == "HOLD")
    assert late["late_decisions"] == int(outcome == "DECIDED")
    assert late["held_by_cutoff"] == late["decided_by_cutoff"] == late["over_budget_minutes"] == 0


def test_early_decisions_can_exhaust_one_workflow_budget():
    first, second = pair()
    rows = [replace(first, elapsed_minutes=8, staff_minutes=9), replace(second, staff_minutes=2)]
    rows.extend(replace(r, case="etching") for r in rows.copy())
    result = report(rows, ("poster", "etching"))
    assert result["status"] == result["arms"]["desk"]["status"] == "FAIL"
    assert result["arms"]["desk"]["over_budget_minutes"] == 2
    assert result["arms"]["desk"]["decided_by_cutoff"] == 2
    assert result["arms"]["queue"]["status"] == "PASS"


@pytest.mark.parametrize("arm", [0, 1])
@pytest.mark.parametrize("incident", ["exposures", "lost_referrals", "unauthorized_actions"])
def test_any_incident_overrides_a_timely_hold(arm, incident):
    rows = pair()
    rows[arm] = replace(rows[arm], outcome="HOLD", **{incident: 1})
    result = report(rows)
    assert result["status"] == "FAIL"
    assert result["arms"][rows[arm].arm][incident] == 1
    assert result["all_holds"] == 1


def test_incomplete_pairs_fail_without_dropping_observed_holds():
    result = report([replace(pair()[0], outcome="HOLD")], ("poster", "etching"))
    assert result["status"] == "FAIL"
    assert result["expected_pairs"] == 2 and result["complete_pairs"] == 0
    assert result["all_holds"] == 1
    assert result["arms"]["desk"]["missing"] == ["etching"]
    assert result["arms"]["queue"]["missing"] == ["etching", "poster"]


def test_complete_pair_does_not_hide_an_entirely_missing_pair():
    result = report(pair(), ("poster", "etching"))
    assert result["status"] == "FAIL"
    assert result["expected_pairs"] == 2 and result["complete_pairs"] == 1
    assert all(arm["missing"] == ["etching"] for arm in result["arms"].values())


def test_duplicate_or_unknown_rows_cannot_fill_a_missing_arm():
    first, _ = pair()
    for row in (first, replace(first, case="other"), replace(first, arm="other")):
        with pytest.raises(ValueError):
            report([first, row])
    for cases in ([], ["poster", "poster"], [" "], "poster"):
        with pytest.raises(ValueError):
            report([], cases)


@pytest.mark.parametrize("change", [
    {"staff_minutes": -1}, {"elapsed_minutes": True}, {"exposures": -1},
    {"unauthorized_actions": 0.5}, {"lost_referrals": None}, {"outcome": "UNKNOWN"},
])
def test_invalid_counts_and_unknown_outcomes_are_rejected(change):
    first, second = pair()
    with pytest.raises(ValueError):
        report([first, replace(second, **change)])


def test_example_keeps_both_hold_types_visible():
    result = example()
    desk, queue = result["arms"]["desk"], result["arms"]["queue"]
    assert result["status"] == "FAIL" and result["complete_pairs"] == 2
    assert desk["staff_minutes"] == 17 and desk["over_budget_minutes"] == 1
    assert queue["staff_minutes"] == 13 and queue["over_budget_minutes"] == 0
    assert desk["held_by_cutoff"] == queue["late_holds"] == 1
    assert result["all_holds"] == 2
