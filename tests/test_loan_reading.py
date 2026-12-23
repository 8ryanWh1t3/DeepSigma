"""Read the source words, then test what was known before each cutoff."""
from dataclasses import replace
from itertools import permutations

import pytest

from public_demo.feasibility import Revocation
from public_demo.loan_pair import pair
from public_demo.loan_reading import Note, example, read_notes, review


PHOTO = Note("lab", "plate 1", 6, "Continuous")
SKETCH = Note("curator", "sketch", 7, "unbroken")
LOG = Note("courier", "log", 12, "split")


def replay(*notes, canceled=None):
    return review(pair(), notes, canceled={} if canceled is None else canceled)


def test_examples_and_no_permission():
    results = example()
    assert {name for name, r in results.items() if r["status"] == "CONSISTENT"} == {
        "agreement", "other_item", "after_noon"
    }
    assert {name for name, r in results.items() if r["status"] == "HOLD"} == {
        "copy", "unclear", "at_noon"
    }
    assert all(r["synthetic"] and not r["authorizes_apply"] for r in results.values())


def test_original_words_and_origin_survive_reordering_and_translation():
    expected = replay(PHOTO, SKETCH, LOG)
    for order in permutations((PHOTO, SKETCH, LOG)):
        assert review(pair(), iter(order), canceled={}) == expected
    start, finish = expected["readings"]
    assert start["at"] == 8 and finish["at"] == 12
    assert start["question"] == finish["question"]
    assert start["passages"] == finish["passages"][:2]
    assert [(p["origin"], p["words"], p["answer"]) for p in finish["passages"]] == [
        ("plate 1", "Continuous", "intact"), ("sketch", "unbroken", "intact"),
        ("log", "split", "crack")
    ]


@pytest.mark.parametrize("changes", [{"item": "tile"}, {"feature": "foot"}])
def test_a_different_question_cannot_block_or_corroborate(changes):
    assert replay(PHOTO, SKETCH, replace(LOG, **changes)) == replay(PHOTO, SKETCH)
    assert replay(PHOTO, replace(SKETCH, **changes))["status"] == "HOLD"


def test_a_copy_cannot_count_twice():
    start = replay(PHOTO, replace(SKETCH, origin=" PLATE   1 "))["readings"][0]
    assert start["origins_in_support"] == ["plate 1"]
    assert start["issues"] == ["need two independent observations"]
    assert len(start["passages"]) == 2


def test_a_late_positive_cannot_repair_the_start():
    result = replay(PHOTO, replace(SKETCH, received=9))
    start, finish = result["readings"]
    assert start["issues"] and not finish["issues"]
    assert result["status"] == "HOLD"


@pytest.mark.parametrize(("minute", "blocks"), [(7, True), (8, True), (11, True),
                                                (12, True), (13, False)])
def test_objections_count_through_completion_even_on_a_canceled_request(minute, blocks):
    note = replace(LOG, received=minute)
    result = replay(PHOTO, SKETCH, note, canceled={"courier": 9})
    start, finish = result["readings"]
    assert bool(start["issues"]) == (minute <= 8)
    assert bool(finish["issues"]) == blocks
    assert (result["status"] == "HOLD") == blocks
    if blocks:
        row = next(p for p in finish["passages"] if p["ticket"] == "courier")
        assert row["canceled"] and row["answer"] == "crack"
    else:
        assert result == replay(PHOTO, SKETCH)


@pytest.mark.parametrize("when", [7, 8, 12, 13])
def test_canceling_a_supporting_request_removes_its_weight(when):
    r = replay(PHOTO, SKETCH, canceled={"curator": when})
    assert (r["status"] == "HOLD") == (when <= 12)
    assert bool(r["readings"][0]["issues"]) == (when <= 8)


def test_more_votes_cannot_overrule_a_disagreement():
    extra = [Note(str(i), f"source {i}", 7, "unbroken") for i in range(20)]
    result = replay(*extra, replace(LOG, words="fissure"))
    assert result["status"] == "HOLD"
    assert result["readings"][1]["issues"] == ["conflicting observations"]


def test_unknown_is_distinct_from_conflict_and_silence():
    assert replay()["status"] == "HOLD"
    finish = replay(PHOTO, SKETCH, replace(LOG, words="no split"))["readings"][1]
    assert finish["issues"] == ["uninterpreted wording"]
    assert "crack reported" in replay(LOG)["readings"][1]["issues"]


@pytest.mark.parametrize("bad", [replace(SKETCH, ticket="lab"), replace(SKETCH, ticket=" LAB "),
                                  replace(SKETCH, origin=" "), replace(SKETCH, received=True),
                                  replace(SKETCH, received=-1), replace(SKETCH, words="")])
def test_invalid_records_fail_closed(bad):
    with pytest.raises(ValueError):
        replay(PHOTO, bad)


@pytest.mark.parametrize(("at", "canceled"), [(True, {}), (12, None), (12, {"lab": -1}),
                                              (12, {" Lab ": 3}), (12, {"lab": True})])
def test_invalid_checkpoint_or_journal(at, canceled):
    with pytest.raises(ValueError):
        read_notes([PHOTO], at=at, canceled=canceled)


def test_notes_never_override_funding_or_grants():
    r = review(dict(pair(), budget=10), (PHOTO, SKETCH), canceled={})
    assert r["status"] == "HOLD" and not r["readings"]
    assert r["joint"]["escalations"]["funding"] == 1
    batch = pair()
    bowl, tile = batch["packets"]
    batch["packets"] = [bowl, replace(tile, revocations=(Revocation(12, 12),))]
    r = review(batch, (PHOTO, SKETCH), canceled={})
    assert all(not reading["issues"] for reading in r["readings"])
    assert r["joint"]["status"] == r["status"] == "HOLD"


def test_notes_cannot_be_applied_to_a_different_pair():
    batch = pair()
    batch["packets"] = batch["packets"][:1]
    with pytest.raises(ValueError):
        review(batch, (PHOTO, SKETCH), canceled={})
