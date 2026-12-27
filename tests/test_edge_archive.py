"""Check every archive entry without executing historical applications."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re

import pytest
from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
GALLERY = ROOT / "public_demo/edge"
ARCHIVE = GALLERY / "archive"
REDIRECTS = {
    "Deep_Sigma_Genesis_Demonstration_EDGE_v1_0_0_RC7_1.html": "genesis.html",
    "MP_Action_Doctrine_Runtime_Canvas_v0_9_0_38.html": "doctrine-canvas.html",
    "Deep_Sigma_NAT_LAB_SIM_v0_4_1.html": "nat-lab.html",
    "WORKBENCH.html": "workbench.html",
}


def inventory():
    source = (ARCHIVE / "catalog.js").read_text(encoding="utf-8")
    assert source.startswith("const archiveCatalog = ") and source.endswith(";\n")
    return json.loads(source.removeprefix("const archiveCatalog = ").removesuffix(";\n"))


def test_withdrawn_builds_stay_out_of_distribution():
    # Restoring these archived builds requires a separate distribution review.
    prefixes = ("ps2e_", "poly_policy_semantic_similarity_engine_")
    for path in ARCHIVE.rglob("*"):
        assert not path.name.casefold().startswith(prefixes)
    for row in inventory()["files"]:
        for name in [row["name"], *row["aliases"]]:
            assert not name.casefold().startswith(prefixes)
    for guide in (GALLERY / "FILES.md", ARCHIVE / "README.md"):
        text = guide.read_text(encoding="utf-8").casefold()
        assert all(prefix not in text for prefix in prefixes)


def test_archive_totals_follow_the_catalog():
    data = inventory()
    files = data["files"]
    groups = Counter(row["group"] for row in files)
    kinds = Counter(row["kind"] for row in files)
    guide = (GALLERY / "FILES.md").read_text(encoding="utf-8")
    intro = (ARCHIVE / "README.md").read_text(encoding="utf-8")
    featured = re.findall(r"^\| \[[^\]]+\]\(([^/()]+\.html)\)", guide, re.M)
    assert f"**{len(files) + len(featured)} files**" in guide
    assert f"{len(files)} archived items." in guide
    assert f"**{len(files)} distinct files.**" in intro
    for kind, label in (("HTML", "HTML pages"), ("Fragment", "fragments"),
                        ("Reference", "supporting files")):
        assert f" {kinds[kind]} {label}" in intro
    for key, topic in data["groups"].items():
        assert f"[{topic}]({key}/) | {groups[key]} |" in intro
        assert re.search(rf"^- \[{re.escape(topic)}\]\(#[^)]+\) · {groups[key]}$", guide, re.M)


def test_archive_bytes_and_paths():
    data = inventory()
    files = data["files"]
    assert files and set(data["groups"]) == {f["group"] for f in files}
    paths = {f["path"] for f in files}
    assert len(files) == len({p.casefold() for p in paths}) == len({f["sha256"] for f in files})
    assert paths == {p.relative_to(ARCHIVE).as_posix() for p in ARCHIVE.rglob("*")
                     if p.is_file() and p.parent != ARCHIVE}
    for item in files:
        key = item["path"]
        assert re.fullmatch(r"[a-z-]+/[a-zA-Z0-9_.-]+", key)
        assert key.split("/")[0] == item["group"]
        path = ARCHIVE / key
        assert path.resolve() == path and path.is_file()
        if item["kind"] in ("HTML", "Fragment"):
            assert path.suffix == ".html"
        else:
            assert item["kind"] == "Reference" and item["group"] == "reference"
        raw = path.read_bytes()
        assert len(raw) == item["bytes"] > 0, key
        assert hashlib.sha256(raw).hexdigest() == item["sha256"], key


def test_root_bookmarks_are_forwarders():
    for old, new in REDIRECTS.items():
        content = (ROOT / old).read_text(encoding="utf-8")
        assert f'content="0; url=public_demo/edge/{new}"' in content
        assert f'href="public_demo/edge/{new}"' in content
        assert "<script" not in content.lower()
        assert (GALLERY / new).is_file()


@pytest.mark.parametrize("width", [1366, 390, 320])
def test_offline_archive_search_and_navigation(width):
    data = inventory()
    files = data["files"]
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(executable_path=os.getenv("EDGE_CHROMIUM"))
        ctx = browser.new_context(offline=True, service_workers="block",
                                  viewport={"width": width, "height": 840})
        page = ctx.new_page()
        page.set_default_timeout(5000)
        errors = []
        allowed = {(GALLERY / "index.html").as_uri(), (ARCHIVE / "index.html").as_uri(),
                   (ARCHIVE / "catalog.js").as_uri()}
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda req: errors.append(req.url) if req.url not in allowed else None)
        page.goto((GALLERY / "index.html").as_uri())
        links = page.locator(".more a")
        assert [a.get_attribute("href") for a in links.all()] == [
            "workbench.html", "nat-lab.html", "doctrine-canvas.html", "archive/index.html"]
        links.last.click()
        expect(page.locator("#count")).to_have_text(f"{len(files)} of {len(files)} files")
        found = []
        while True:
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            found.extend(page.locator("#results a").evaluate_all("rows => rows.map(a=>a.getAttribute('href'))"))
            if page.is_disabled("#next"):
                break
            assert len(found) < len(files)
            page.click("#next")
        assert found == [r["path"] for r in files]
        page.fill("#query", "Genesis")
        expect(page.locator("#results a").first).to_be_visible()
        page.fill("#query", "zzzznomatches")
        expect(page.locator("#empty")).to_be_visible()
        page.click("button[type=reset]")
        expect(page.locator("#empty")).to_be_hidden()
        page.select_option("#group", "rdf")
        expect(page.locator("#results a").first).to_have_attribute("href", re.compile("rdf/"))
        page.select_option("#group", "")
        page.select_option("#kind", "Edited")
        count = sum(row["edited"] for row in files)
        expect(page.locator("#count")).to_have_text(f"{count} of {len(files)} files")
        page.locator("#results summary").first.click()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator("nav a").click()
        expect(page).to_have_url((GALLERY / "index.html").as_uri())
        browser.close()
        assert not errors


def test_archive_versions_aliases_and_builds():
    files = inventory()["files"]
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(executable_path=os.getenv("EDGE_CHROMIUM"))
        page = browser.new_page(offline=True, viewport={"width": 320, "height": 800})
        page.goto((ARCHIVE / "index.html").as_uri())

        def results(query):
            page.fill("#query", query)
            return page.locator("#results a").evaluate_all("rows => rows.map(a=>a.getAttribute('href'))")

        expected = [row["path"] for row in files
                    if re.search(r"(?i)(?:^|[^a-z0-9])v0[._]8[._]2(?!\d)", row["name"])]
        assert expected and len(expected) <= 25
        for version in ("0.8.2", "v0_8_2", "V0.8.2"):
            assert results(version) == expected
        assert results("RESONATOR 0.8.2") == [path for path in expected if "RESONATOR" in path]
        alias = "NatLabCoOps_EDGE_v1.4.5.txt"
        assert results(alias) == [row["path"] for row in files if alias in row["aliases"]]
        expect(page.locator("#results .alias").first).to_contain_text(alias)
        name = "CERPA_APPA_v3.html"
        builds = [row for row in files if row["name"] == name]
        assert len(builds) > 1 and results(name) == [row["path"] for row in builds]
        for row in builds:
            prefix = row["sha256"][:10]
            expect(page.locator("#results a").filter(has_text=prefix)).to_have_count(1)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        first = builds[0]
        for query in (first["path"], first["sha256"], "sha256:" + first["sha256"][:10]):
            assert results(query) == [first["path"]]
        expect(page.locator("#results .path")).to_have_text(first["path"])
        page.fill("#query", "")
        page.select_option("#kind", "Notes")
        flagged = [item for item in files if item.get("loadNote")]
        assert flagged
        expect(page.locator("#count")).to_have_text(f"{len(flagged)} of {len(files)} files")
        expect(page.locator("#results .note").first).to_have_text(flagged[0]["loadNote"])
        browser.close()



def test_quick_checkout_instructions(tmp_path):
    page_path = tmp_path / "index.html"
    page_path.write_bytes((ARCHIVE / "index.html").read_bytes())
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(executable_path=os.getenv("EDGE_CHROMIUM"))
        page = browser.new_page(offline=True, viewport={"width": 320, "height": 800})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(page_path.as_uri())
        expect(page.locator("#setup")).to_be_visible()
        expect(page.locator("#setup pre")).to_have_text(
            "git sparse-checkout set --no-cone '/README.md' '/public_demo/'")
        expect(page.locator("#filters")).to_be_hidden()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors
        browser.close()


def test_github_directory_includes_every_build():
    guide = (GALLERY / "FILES.md").read_text(encoding="utf-8")
    paths = re.findall(r"\]\(archive/([a-z-]+/[^()]+)\)", guide)
    files = inventory()["files"]
    assert sorted(paths) == sorted(item["path"] for item in files)
    for item in files:
        assert item["name"] in guide
        if item.get("loadNote"):
            assert item["loadNote"] in guide
        assert item["sha256"][:10] in guide
        for alias in item["aliases"]:
            assert alias in guide
    for page in [*REDIRECTS.values(), "policy-fence.html", "decision-memory.html", "coherence-ops.html"]:
        assert f"]({page})" in guide


def test_sequoia_companion_names():
    for item in inventory()["files"]:
        if item["name"].startswith("NGA_SEQUOIA_"):
            page = ARCHIVE / item["path"]
            links = re.findall(r"NGA_SEQUOIA_[A-Za-z0-9_]+\.html", page.read_text(encoding="utf-8"))
            for name in set(links):
                assert (page.parent / name).is_file(), (page, name)
