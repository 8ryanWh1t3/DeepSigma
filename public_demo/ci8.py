"""Eight-dimensional organizational diagnostic over a declared reporting cohort."""
from __future__ import annotations

import math
from types import MappingProxyType

FORMULA = "organizational_ci_8_v1"
WEIGHTS = MappingProxyType({
    "drift_velocity": 20, "decision_coverage": 15,
    "assumption_health": 15, "contradiction_rate": 15,
    "provenance_coverage": 10, "loop_closure": 10,
    "patch_latency": 10, "calibration": 5,
})
ADVERSE = {"drift_velocity": 1, "contradiction_rate": 1000, "patch_latency": 1}
SCOPE = ("cohort", "world_model", "window")


def _number(n):
    return type(n) in (float, int) and 0 <= n <= 1.7976931348623157e308 and math.isfinite(n)


def _text(v):
    return isinstance(v, str) and bool(v.strip())


def _normalize(name, row):
    n, d = row.get("numerator"), row.get("denominator")
    if not _number(n) or not _number(d) or d <= 0:
        raise ValueError("invalid or missing numerator or denominator")
    if name in ADVERSE:
        ceiling = row.get("ceiling")
        if not _number(ceiling) or ceiling <= 0:
            raise ValueError("missing positive policy ceiling")
        raw = ADVERSE[name] * (n / d)
        if not math.isfinite(raw):
            raise ValueError("invalid rate")
        return 100 * max(0.0, 1.0 - raw / ceiling)
    if n > d:
        raise ValueError("ratio outside unit interval")
    # Calibration uses the sum of squared binary forecast errors over resolved forecasts.
    return 100 * (1 - n / d if name == "calibration" else n / d)


def score_ci8(rows):
    """Return diagnostics even if incomplete. Never impute missing evidence or reweight."""
    scores, errors = {}, {}
    scope = None
    if not isinstance(rows, dict):
        rows = {}
    if set(rows) - WEIGHTS.keys():
        errors["inputs"] = "unexpected dimension"
    for name in WEIGHTS:
        row = rows.get(name)
        if not isinstance(row, dict):
            errors[name] = "missing measurement"
            continue
        key = tuple(row.get(k) for k in SCOPE)
        evidence = row.get("evidence_ids")
        if not all(map(_text, key)):
            errors[name] = "missing scope"
        elif scope is not None and key != scope:
            errors[name] = "inconsistent cohort, world model or reporting window"
        elif row.get("complete") is not True:
            errors[name] = "collection coverage unknown or incomplete"
        elif not isinstance(evidence, list) or not evidence or not all(map(_text, evidence)):
            errors[name] = "missing evidence ID"
        else:
            scope = key
            try:
                scores[name] = _normalize(name, row)
            except (OverflowError, ValueError) as exc:
                errors[name] = str(exc)
    total = None if errors else round(math.fsum(
        scores[k] * weight / 100 for k, weight in WEIGHTS.items()
    ), 2)
    return {"formula": FORMULA, "status": "WITHHELD" if errors else "MEASURED",
            "total": total, "weights_pct": dict(WEIGHTS), "scores": scores,
            "scope": dict(zip(SCOPE, scope)) if scope else None,
            "inputs": rows, "problems": errors, "authorizes_apply": False}

