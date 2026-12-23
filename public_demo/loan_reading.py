"""A syntopical reading of fictional museum notes about one bowl."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import json

from .feasibility import _label, _minute
from .loan_corrections import _name
from .loan_pair import compare, pair


QUESTION = "What condition did observers report for the bowl's rim?"
TERMS = {"continuous": "intact", "unbroken": "intact", "fissure": "crack", "split": "crack"}


@dataclass(frozen=True)
class Note:
    ticket: str
    origin: str  # The original observation, even on a forwarded message.
    received: int
    words: str
    item: str = "bowl"
    feature: str = "rim"


def _ticket(value):
    return _label(value) and value == _name(value)


def read_notes(notes, *, at, canceled):
    """Answer a common question from the records visible at a checkpoint."""
    if not _minute(at) or not isinstance(canceled, dict) or any(
        not _ticket(ticket) or not _minute(time) for ticket, time in canceled.items()
    ):
        raise ValueError("expected a checkpoint and a cancellation journal")
    seen = set()
    passages = []
    support = set()
    for note in notes:
        if not isinstance(note, Note) or not _minute(note.received):
            raise ValueError("unknown receipt time")
        if note.received > at:
            continue
        if not all(map(_label, (note.ticket, note.origin, note.words, note.item, note.feature))):
            raise ValueError("incomplete source note")
        if not _ticket(note.ticket) or note.ticket in seen:
            raise ValueError("invalid or duplicate ticket")
        seen.add(note.ticket)
        if (_name(note.item), _name(note.feature)) != ("bowl", "rim"):
            continue

        answer = TERMS.get(_name(note.words), "unknown")
        withdrawn = note.ticket in canceled and canceled[note.ticket] <= at
        if answer == "intact" and not withdrawn:
            support.add(_name(note.origin))
        passages.append(dict(**asdict(note), answer=answer, canceled=withdrawn))

    answers = {p["answer"] for p in passages}
    issues = []
    if "crack" in answers:
        issues.append("conflicting observations" if "intact" in answers else "crack reported")
    if "unknown" in answers:
        issues.append("uninterpreted wording")
    if len(support) < 2:
        issues.append("need two independent observations")
    return {
        "question": QUESTION, "at": at, "issues": issues,
        "origins_in_support": sorted(support),
        "passages": sorted(passages, key=lambda p: (p["received"], p["ticket"])),
    }


def review(batch, notes, *, canceled):
    """Read the bowl notes at both ends of the recorded joint review."""
    if {p.loan.scope.item for p in batch["packets"]} != {"bowl", "tile"}:
        raise ValueError("expected the bowl and tile")
    joint = compare(**batch)
    result = {"synthetic": True, "authorizes_apply": False, "status": "HOLD",
              "joint": joint, "readings": []}
    if joint["reservation"] is None:
        return result
    notes = tuple(notes)
    for edge in ("start", "finish"):
        at = joint["reservation"][edge]
        result["readings"].append(read_notes(notes, at=at, canceled=canceled))
    if joint["status"] == "FEASIBLE" and not any(r["issues"] for r in result["readings"]):
        result["status"] = "CONSISTENT"
    return result


def example():
    batch = pair()
    photo = Note("lab", "macro photo", 6, "continuous")
    drawing = Note("curator", "field sketch", 7, "unbroken")
    courier = Note("courier", "unpacking log", 12, "split")

    def run(*notes):
        return review(batch, notes, canceled={"courier": 9})

    return {
        "agreement": run(photo, drawing),
        "copy": run(photo, replace(drawing, origin=photo.origin)),
        "unclear": run(photo, drawing, replace(courier, words="line")),
        "other_item": run(photo, drawing, replace(courier, item="tile")),
        "at_noon": run(photo, drawing, courier),
        "after_noon": run(photo, drawing, replace(courier, received=13)),
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2))
