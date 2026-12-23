"""Exercise the same installed Core entry point from editable and wheel builds."""
import json
from pathlib import Path
import sys

import pytest

from core import cli


SAMPLE = str(Path(cli.__file__).parent / "examples" / "sample_episodes.json")
LABEL = "Legacy Core diagnostic (4 dimensions)"


@pytest.fixture
def invoke(monkeypatch, capsys):
    def run(*args):
        monkeypatch.setattr(sys, "argv", ["coherence", *args])
        cli.main()
        return capsys.readouterr().out
    return run


def check_metadata(metadata):
    assert metadata["formula"] == "core_diagnostic_4_legacy"
    assert metadata["organizational_ci"] is False


def test_demo_preserves_legacy_score_and_labels(invoke):
    assert LABEL in invoke("demo")
    report = json.loads(invoke("demo", "--json"))
    for state, expected in (("baseline", 90.0), ("drift", 85.75), ("patch", 90.0)):
        assert report[state]["overall_score"] == expected
        check_metadata(report[state]["metadata"])


def test_score_and_metrics_keep_provenance(invoke):
    assert LABEL in invoke("score", SAMPLE)
    assert LABEL in invoke("metrics", SAMPLE)
    score = json.loads(invoke("score", SAMPLE, "--json"))
    metrics = json.loads(invoke("metrics", SAMPLE, "--json"))
    point = next(m for m in metrics["metrics"] if m["name"] == "coherence_score")
    assert point["value"] == score["overall_score"]
    check_metadata(score["metadata"])
    check_metadata(point["details"])


def test_iris_status_labels_legacy_score(invoke):
    status = json.loads(invoke("iris", "query", "--type", "STATUS", SAMPLE, "--json"))
    assert LABEL in status["summary"]
    check_metadata(status["data"]["score_metadata"])
