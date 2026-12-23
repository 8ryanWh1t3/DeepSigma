"""Confirm that the documented commands run against the actual public examples."""
import json
from pathlib import Path
import subprocess
import sys

from public_demo.ci8 import score_ci8
from public_demo.replay import example, replay


ROOT = Path(__file__).resolve().parents[1]


def run(module, *args):
    result = subprocess.run(
        [sys.executable, "-B", "-m", module, *args], cwd=ROOT,
        text=True, capture_output=True, check=True, timeout=30,
    )
    assert not result.stderr
    return result.stdout


def cases(*args):
    output = json.loads(run("public_demo", *args, "--json"))
    assert output["synthetic"] is True
    assert output["authorizes_apply"] is False
    assert all(case["authorizes_apply"] is False for case in output["cases"].values())
    return output["cases"]


def test_text_replay():
    text = run("public_demo")
    assert all(label in text for label in ("CLOSED", "HOLD", "REVIEW"))
    assert "observation is missing" in text
    assert "peaked at 2 and ended at 0" in text


def test_json_replay_and_original_entry_point():
    results = cases()
    assert {k: v["status"] for k, v in results.items()} == {
        "complete": "CLOSED", "missing_observation": "HOLD", "drift_return": "REVIEW",
    }
    assert results["complete"] == json.loads(run("public_demo.replay"))
    missing = example()
    del missing["events"][6]["observed"]
    assert results["missing_observation"] == json.loads(json.dumps(replay(missing)))
    assert len(results["missing_observation"]["receipts"]) == 8
    receipts = results["drift_return"]["receipts"]
    assert [r["displacement"] for r in receipts] == [0, 1, 2, 0, 0, 0, 0, 0]
    assert receipts[0]["coordinates"] == receipts[-1]["coordinates"]


def test_text_ci8():
    text = run("public_demo", "ci8")
    assert all(label in text for label in ("MEASURED", "84.5/100", "WITHHELD"))
    assert "10% weight contributed 7 points" in text
    assert "Without patch latency" in text


def test_json_ci8():
    results = cases("ci8")
    full = results["complete"]
    partial = results["missing_patch_latency"]
    assert full["status"] == "MEASURED" and full["total"] == 84.5
    assert partial["status"] == "WITHHELD" and partial["total"] is None
    assert full == score_ci8(full["inputs"])
    assert partial == score_ci8({k: v for k, v in full["inputs"].items() if k != "patch_latency"})
    assert set(partial["problems"]) == {"patch_latency"}
    assert len(partial["scores"]) == 7
