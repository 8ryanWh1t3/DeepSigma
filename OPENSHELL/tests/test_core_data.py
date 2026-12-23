"""Exercise installed Core package data and the limits of local diagnostics."""
import json
from pathlib import Path

import pytest

import core
from core.examples import drift_patch_cycle, e2e_seal_to_report
from core.feeds.contracts import loader
from core.feeds.contracts.validator import validate_routing_table_integrity
from core.feeds.validate import validate_feed_event, validate_with_contract
from core.modes.authorityops import AuthorityOps
from core.modes.franops import FranOps
from core.modes.intelops import IntelOps
from core.modes.paradoxops import ParadoxOps
from core.modes.reflectionops import ReflectionOps
from core.primitives import validate_claim, validate_drift, validate_episode, validate_patch
from core.schema_validator import validate


def read(relative):
    return json.loads((Path(core.__file__).parent / relative).read_text(encoding="utf-8"))


@pytest.mark.parametrize("example,check", [
    ("atomic_claim", validate_claim), ("decision_episode", validate_episode),
    ("drift_signal", validate_drift), ("patch", validate_patch),
])
def test_primitive_schema_and_example(example, check):
    payload = read(f"fixtures/primitives/{example}_example.json")
    assert check(payload).valid
    assert not check({}).valid


def test_missing_schema_is_explicit():
    result = validate({}, "unavailable_demo")
    assert not result.valid
    assert result.schema_name == "unavailable_demo"
    assert "Validation did not run" in result.errors[0].message


def test_installed_routes_and_handlers():
    raw = read("feeds/contracts/routing_table.json")
    result = validate(raw, "routing_table")
    assert result.valid, result.errors
    table = loader.load_routing_table()
    assert validate_routing_table_integrity(table).valid
    domains = (IntelOps(), FranOps(), ReflectionOps(), AuthorityOps(), ParadoxOps())
    assert set(table.functions) == {key for mode in domains for key in mode.function_ids}
    for mode in domains:
        for key in mode.function_ids:
            declaration = table.functions[key]
            assert declaration.domain == mode.domain
            method = mode._handlers[key]
            assert callable(method)
            assert declaration.handler == f"{mode.__module__}.{method.__name__.removeprefix('_')}"
    # The zero placeholder provides no independent evidence of integrity.
    if table.contract_fingerprint != "sha256:" + "0" * 64:
        assert table.contract_fingerprint == loader.compute_table_fingerprint(raw)


@pytest.mark.parametrize("group,key,bad", [
    ("functions", "AUTH-F01", "UNKNOWN-F01"),
    ("functions", "PDX-F01", "PDX-F1"),
    ("events", "PDX-E01", "UNKNOWN-E01"),
    ("events", "AUTH-E01", "AUTH-E100"),
])
def test_undeclared_family_or_malformed_id_rejected(group, key, bad):
    raw = read("feeds/contracts/routing_table.json")
    raw[group][bad] = raw[group].pop(key)
    assert not validate(raw, "routing_table").valid


@pytest.mark.parametrize("group,key", [("functions", "PDX-F01"), ("events", "AUTH-E01")])
def test_unrecognized_domain_rejected(group, key):
    raw = read("feeds/contracts/routing_table.json")
    raw[group][key]["domain"] = "unknown"
    assert not validate(raw, "routing_table").valid


@pytest.mark.parametrize("field", ["emitsEvents", "consumesEvents"])
def test_event_reference_family_restricted(field):
    entry = read("feeds/contracts/routing_table.json")["functions"]["AUTH-F01"]
    entry[field] = ["PDX-E01", "AUTH-E01"]
    assert validate(entry, "event_contract").valid
    entry[field].append("UNKNOWN-E01")
    assert not validate(entry, "event_contract").valid


def test_no_default_route_on_missing_table(tmp_path, monkeypatch):
    event = read("fixtures/feeds/ts_golden.json")
    assert validate_feed_event(event).valid
    monkeypatch.setattr(loader, "_TABLE_PATH", tmp_path / "absent.json")
    with pytest.raises(FileNotFoundError, match="routing table unavailable"):
        loader.load_routing_table()
    result = validate_with_contract(event, "INTEL-F01")
    assert not result.valid and result.schema_name == "event_contract"
    assert "Contract validation did not run" in result.errors[0].message


def test_standalone_example_labels_and_repeated_scores(tmp_path, monkeypatch, capsys):
    label = "Legacy Core diagnostic (4 dimensions)"
    monkeypatch.setattr(drift_patch_cycle, "_REPO_ROOT", tmp_path)
    monkeypatch.setattr(drift_patch_cycle, "OUTPUT_DIR", tmp_path / "reports")
    for _ in range(2):
        drift_patch_cycle.main()
        assert label in capsys.readouterr().out
        directory = drift_patch_cycle.OUTPUT_DIR
        assert label in (directory / "loop.mmd").read_text(encoding="utf-8")
        for stage, expected in (("baseline", 90.0), ("drift", 85.75), ("after", 90.0)):
            report = json.loads((directory / f"report_{stage}.json").read_text(encoding="utf-8"))
            assert report["overall_score"] == expected and report["computed_at"]
            assert report["metadata"]["organizational_ci"] is False
    e2e_seal_to_report.example_happy_path()
    assert label in capsys.readouterr().out
