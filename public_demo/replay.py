"""Pure, synthetic decision replay. No live connectors or authority side effects."""
from __future__ import annotations

import json
import math
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import RDF

HERE = Path(__file__).resolve().parent
EX = Namespace("urn:demo:")
DOO = Namespace("https://decisionoperations.org/ontology/core#")
STAGES = ("CLAIM", "EVENT", "REVIEW", "PATCH", "APPROVE", "APPLY", "VERIFY", "LESSON")
COORDS = ("intent", "owner", "basis")
DRIFT_THRESHOLD = 2


def example():
    return json.loads((HERE / "episode.json").read_text(encoding="utf-8"))


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _clock(value):
    return type(value) in (int, float) and 0 <= value <= 10 ** 9 and math.isfinite(value)


def _binding(graph, subject, predicate):
    values = list(graph.objects(subject, predicate))
    if len(values) != 1 or not _text(str(values[0])):
        raise ValueError("missing or ambiguous world model binding")
    return str(values[0])


def _odin27(case, graph):
    """Check episode identity, acceptance and the declared authority window."""
    if (EX.episode, RDF.type, DOO.DecisionEpisode) not in graph:
        raise ValueError("unknown episode")
    for name in ("run", "panel", "model", "policy"):
        if case.get(name) != _binding(graph, EX.episode, EX[name]):
            raise ValueError("episode context mismatch")
    if (case.get("id") != _binding(graph, EX.episode, DOO.identifier)
            or case.get("id") != _binding(graph, EX.decision, DOO.identifier)
            or _binding(graph, EX.episode, DOO.resultsInDecision) != str(EX.decision)
            or _binding(graph, EX.decision, DOO.authorizedBy) != str(EX.grant)
            or _binding(graph, EX.episode, EX.baseline) != str(EX.original)):
        raise ValueError("decision binding mismatch")
    if case.get("accepted") is not True or case.get("conflict") is not False:
        raise ValueError("missing or conflicting acceptance")
    if not all(_clock(case.get(k)) for k in ("deadline", "expires")):
        raise ValueError("missing clock")
    if "revoked_at" not in case or (case["revoked_at"] is not None and not _clock(case["revoked_at"])):
        raise ValueError("unknown authority state")
    roles = {key: _binding(graph, EX.grant, EX[key]) for key in ("approver", "applier", "verifier")}
    if (not _text(case.get("backup")) or len(set(roles.values()) | {case["backup"]}) != 4):
        raise ValueError("roles and backup must be independent")
    return roles


def _oak(events, original, receipts):
    """Preserve prior state and compare each observed coordinate against the fixed baseline."""
    prior = original
    for event in events:
        if not isinstance(event, dict) or not _text(event.get("id")):
            raise ValueError("missing event ID")
        if any(k in event for k in COORDS):
            current = tuple(event.get(k) for k in COORDS)
            if not all(map(_text, current)):
                raise ValueError("incomplete observation")
        else:
            current = prior
        receipts.append({
            "id": event["id"], "previous": receipts[-1]["id"] if receipts else None,
            "stage": event.get("stage"), "hour": event.get("hour"),
            "actor": event.get("actor"), "source": event.get("source"),
            "coordinates": current,
            "step": sum(a != b for a, b in zip(prior, current)),
            "displacement": sum(a != b for a, b in zip(original, current)),
        })
        prior = current
    if not receipts or any(k not in events[0] for k in COORDS) or receipts[0]["coordinates"] != original:
        raise ValueError("original claim differs from the fixed reference")


def _aarc(case, roles):
    """Verify the observed record, including independent retest and the lesson."""
    events = case["events"]
    if tuple(e.get("stage") for e in events) != STAGES:
        raise ValueError("incomplete or out-of-order decision history")
    if len({e["id"] for e in events}) != len(events):
        raise ValueError("duplicate event ID")
    sources = case.get("sources")
    if not isinstance(sources, dict):
        raise ValueError("missing source register")
    previous = -1
    for event in events:
        hour = event.get("hour")
        if not _clock(hour) or hour <= previous or hour > min(case["deadline"], 38):
            raise ValueError("invalid sequence or missed deadline")
        if hour >= case["expires"] or (case["revoked_at"] is not None and hour >= case["revoked_at"]):
            raise ValueError("expired or revoked authority")
        if not _text(event.get("actor")) or not _text(event.get("source")) or not _text(sources.get(event["source"])):
            raise ValueError("missing evidence or actor")
        previous = hour
    claim, _, review, patch, approval, apply, verify, lesson = events
    if (review["actor"] != roles["approver"] or approval["actor"] != roles["approver"]
            or approval["actor"] in (claim["actor"], patch["actor"])
            or apply["actor"] != roles["applier"] or verify["actor"] != roles["verifier"]
            or verify["actor"] in (patch["actor"], claim["actor"])):
        raise ValueError("authority or independence mismatch")
    # Every owner change is explicit. A later handoff cannot erase a conflict.
    if any(event.get("owner") == verify["actor"] for event in events[:-1]):
        raise ValueError("verifier owned the case")
    if any(e.get("patch") != patch["id"] for e in (approval, apply, verify)):
        raise ValueError("different patch referenced")
    if (verify.get("verified") is not True or not _text(verify.get("observed"))
            or sources[verify["source"]] in {sources[e["source"]] for e in events[:6]}
            or not _text(lesson.get("record"))):
        raise ValueError("missing independent observation or lesson")


def _advisory(receipts):
    """Describe displacement in the receipts collected, even for a held history."""
    affected = [r["id"] for r in receipts if r["displacement"] >= DRIFT_THRESHOLD]
    return {
        "advisory_only": True,
        "signal": bool(affected) if receipts else None,
        "threshold": DRIFT_THRESHOLD,
        "peak_displacement": max((r["displacement"] for r in receipts), default=None),
        "receipt_ids": affected,
        "limits": ["no_approval", "no_patch_execution", "no_baseline_reset", "no_ci8_change"],
    }


def replay(case, graph=None):
    """The input is an exported history. A replay cannot approve or execute a patch."""
    receipts = []
    if graph is None:
        graph = Graph().parse(HERE / "world.ttl", format="turtle")
    try:
        if not isinstance(case, dict) or not isinstance(case.get("events"), list):
            raise ValueError("invalid case")
        roles = _odin27(case, graph)
        _oak(case["events"], tuple(_binding(graph, EX.original, EX[k]) for k in COORDS), receipts)
        _aarc(case, roles)
    except ValueError as error:
        status, reason = "HOLD", str(error)
    else:
        status, reason = "CLOSED", "verified and recorded"
    advisory = _advisory(receipts)
    if status != "HOLD" and advisory["signal"]:
        status, reason = "REVIEW", "cumulative drift"
    return {"status": status, "reason": reason, "receipts": receipts, "advisory": advisory,
            "binding": {k: case.get(k) for k in ("id", "run", "panel", "model", "policy")}
            if isinstance(case, dict) else {}, "synthetic": True, "authorizes_apply": False}


if __name__ == "__main__":
    print(json.dumps(replay(example()), indent=2))

