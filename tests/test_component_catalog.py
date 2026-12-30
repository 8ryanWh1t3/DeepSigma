"""Exercise catalog drift without changing the checked-in guide or any package."""
import json
import re
from urllib.parse import unquote, urlsplit

import pytest

from tools import component_catalog as catalog
from tools.diagrams import slug


@pytest.fixture
def data():
    return json.loads(catalog.CATALOG.read_text(encoding="utf-8"))


def find(data, path):
    return next(row for row in data["components"] if row["path"] == path)


def test_current_guide_and_links(data):
    catalog.sync("check")
    rows = catalog.validate(data)
    body = catalog.render(rows)
    assert f"**{len(rows)} components.**" in body
    assert body.count("| Component | Version |") == len(catalog.SECTIONS)
    for link in re.findall(r"\]\(([^)]+)\)", body):
        url = urlsplit(link)
        target = (catalog.GUIDE.parent / unquote(url.path)).resolve() if url.path else catalog.GUIDE
        assert target.is_relative_to(catalog.ROOT) and target.exists(), link
        if url.fragment:
            headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
            assert unquote(url.fragment) in {slug(h) for h in headings}, link


def test_stale_or_missing_guide_requires_explicit_refresh(tmp_path, monkeypatch):
    guide = tmp_path / "components.md"
    monkeypatch.setattr(catalog, "GUIDE", guide)
    with pytest.raises(ValueError, match="stale guide"):
        catalog.sync("check")
    assert not guide.exists()
    guide.write_text("Old content", encoding="utf-8")
    with pytest.raises(ValueError, match="stale guide"):
        catalog.sync("check")
    assert guide.read_text(encoding="utf-8") == "Old content"
    catalog.sync("refresh")
    first = guide.read_bytes()
    catalog.sync("check")
    catalog.sync("refresh")
    assert guide.read_bytes() == first


@pytest.mark.parametrize("path", [
    "archive/DOO-0.2", "archive/vinculum-pylib-0.5.0", "archive/vinculum-runtime-0.5.0",
    "public_demo/edge/doctrine-canvas.html", "pyCART_v0_1_0",
    "pyAltCog", "pyVSA", "public_demo", "public_demo/edge/workbench.html", "vinculum-pylib-v0.7.0",
    "VINCULUM_FOLDING_ADDON_v0.1.0", "DOO_v0.3", "v82_VINCULUM.zip",
])
def test_missing_component(data, path):
    data["components"].remove(find(data, path))
    with pytest.raises(ValueError, match="Missing components"):
        catalog.validate(data)


@pytest.mark.parametrize("field", ["id", "path"])
def test_unique_identity(data, field):
    find(data, "pyDOGE")[field] = find(data, "pyAltCog")[field]
    with pytest.raises(ValueError, match="duplicate component"):
        catalog.validate(data)


@pytest.mark.parametrize("field,value", [
    ("id", "Mixed Case"), ("version", ""), ("purpose", "  "), ("name", None),
    ("layers", []), ("layers", ["Other"]), ("layers", ["Physics", "Physics"]),
    ("status", "approved"), ("verification", "manual"), ("test_command", "other"),
    ("path", "../outside"), ("path", "DOO/../pyAltCog"), ("path", "pyAltCog/"),
    ("path", "pyaltcog"), ("path", "C:/outside"), ("notice", "https://example.org"),
    ("notice", "pyAltCog"), ("notice", "missing-license.txt"),
])
def test_bad_metadata_and_paths(data, field, value):
    find(data, "pyAltCog")[field] = value
    with pytest.raises(ValueError):
        catalog.validate(data)


def test_required_field_and_schema(data):
    row = find(data, "pyAltCog")
    del row["notice"]
    with pytest.raises(ValueError, match="fields"):
        catalog.validate(data)
    data["schema_version"] = True
    with pytest.raises(ValueError, match="schema"):
        catalog.validate(data)


@pytest.mark.parametrize("path,field", [
    ("archive/vinculum-pylib-0.4.0", "version"),
    ("pyAltCog", "version"), ("P2PC2", "license"), ("v82_VINCULUM.zip", "version"),
    ("v82_VINCULUM.zip", "status"),
])
def test_disagreement_with_package_metadata(data, path, field):
    find(data, path)[field] = "active" if field == "status" else "mismatch"
    with pytest.raises(ValueError, match="mismatch"):
        catalog.validate(data)


def test_versions_have_one_visible_role(data):
    rows = catalog.validate(data)
    body = catalog.render(rows)
    groups = dict(re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", body, re.M | re.S))
    assert body.index("## Active") < body.index("## Reference") < body.index("## Archive")
    for row in rows:
        if row["verification"] == "dependency":
            heading = "Required inputs"
        elif row["status"] == "historical":
            heading = "Archive"
        else:
            heading = row["status"].title()
        entry = "| " + catalog.link(row["name"], row["path"]) + " |"
        assert body.count(entry) == 1 and entry in groups[heading]
    assert "v82_VINCULUM.zip" in groups["Candidate"]
    assert "vinculum-pylib-v0.7.0" in groups["Required inputs"]
    assert "OPENSHELL/dist/" in groups["Required inputs"]
    assert "archive/" not in groups["Active"]


@pytest.mark.parametrize("path,status", [
    ("archive/DOO-0.2", "reference"), ("archive/vinculum-pylib-0.5.2", "active"),
    ("vinculum-pylib-v0.7.0", "active"), ("pyDOGE", "historical"),
])
def test_archive_boundary(data, path, status):
    find(data, path)["status"] = status
    with pytest.raises(ValueError, match="Historical status"):
        catalog.validate(data)


def test_one_active_source_per_distribution(data, monkeypatch):
    parse = catalog.tomllib.loads

    def duplicate_package(text):
        config = parse(text)
        if config["project"]["name"] == "deep-sigma-pydoge":
            config["project"]["name"] = "DEEP_sigma.PYONTOLOGY"
        return config

    monkeypatch.setattr(catalog.tomllib, "loads", duplicate_package)
    with pytest.raises(ValueError, match="Multiple active versions"):
        catalog.validate(data)
