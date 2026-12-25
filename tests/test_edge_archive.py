"""Check every archive entry without executing historical applications."""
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
