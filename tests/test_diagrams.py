"""The visual guide must track current behavior and keep its evidence links."""
import json

import pytest

from tools import diagrams


def test_all_diagrams_match_reviewed_evidence():
    assert diagrams.current() == json.loads(diagrams.RECORD.read_text(encoding="utf-8"))


@pytest.mark.parametrize("source", [
    "## Test\n```mermaid\nflowchart TD",
    "# Test\n```mermaid\n```",
    "```mermaid\nflowchart TD\n```",
])
def test_bad_fences_or_missing_heading(source):
    with pytest.raises(ValueError):
        list(diagrams.drawings("example.md", source))


def test_nested_code_examples_are_not_drawings():
    example = "# Title\n````markdown\n```mermaid\nflowchart TD\n```\n````"
    assert list(diagrams.drawings("example.md", example)) == []


def test_diagram_or_evidence_change_requires_review(tmp_path):
    evidence = tmp_path / "source.py"
    evidence.write_bytes(b"before\r\n")
    args = ([evidence.name], tmp_path)
    first = diagrams.signature("original", *args)
    evidence.write_bytes(b"before\n")
    assert first == diagrams.signature("original", *args)
    assert first != diagrams.signature("revised", *args)
    evidence.write_bytes(b"after\n")
    assert first != diagrams.signature("original", *args)

