"""Check the public guide's local destinations, including heading fragments."""
from pathlib import Path
import json
import re
from urllib.parse import unquote, urlsplit

import pytest

from tools.diagrams import slug

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["public_demo/edge/FILES.md", "public_demo/edge/archive/README.md", "README.md", "public_demo/edge/README.md", "PUBLIC_SYNC.md", "docs/README.md",
         "docs/decision-replay.md", "docs/coherence.md", "docs/design-status.md",
         "docs/images/README.md", "docs/components.md", "docs/diagrams.md", "docs/evidence.md", "docs/build-checks.md",
         "docs/paired-checks.md", "docs/feasibility.md", "docs/loan-corrections.md",
         "docs/loan-intake.md", "docs/loan-queue.md", "docs/loan-handoff.md",
         "docs/loan-sources.md", "docs/loan-windows.md", "docs/loan-pair.md", "docs/loan-reading.md",
         "docs/loan-preflight.md", "pyONTOLOGY/docs/ARCHITECTURE.md",
         "archive/README.md", "pyAltCog/README.md", "pyDOGE/README.md", "pyONTOLOGY/README.md",
         "starter/README.md", "starter/NOTICE.md"]


@pytest.mark.parametrize("name", PAGES)
def test_guide_links(name):
    page = ROOT / name
    body = page.read_text(encoding="utf-8")
    links = re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", body)
    assert links, f"No navigation links in {name}"
    for link in links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (page.parent / unquote(url.path)).resolve() if url.path else page
        assert target.is_relative_to(ROOT) and target.exists(), link
        if url.fragment:
            headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
            assert unquote(url.fragment) in {
                slug(heading) for heading in headings
            }, link



def test_design_comparison_keeps_implementation_and_review_distinct():
    manifest = json.loads((ROOT / "public-baseline.json").read_text(encoding="utf-8"))
    status = (ROOT / manifest["design_review"]["evidence"]).read_text(encoding="utf-8")
    assert f"comparison now covers design **{manifest['reviewed_design']}**" in status
    assert f"implemented reference remains **{manifest['reference_design']}**" in status
    assert "operational_qualification" in manifest["design_review"]["deferred"]


def test_demo_setup_matches_the_pinned_dependency():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    setup = readme.split("## Run the example", 1)[1].split("## Follow one decision", 1)[0]
    requirements = (ROOT / "tools/requirements-test.txt").read_text(encoding="utf-8")
    pin, = (line for line in requirements.splitlines() if line.startswith("rdflib=="))
    for python in (".venv/bin/python", r".\.venv\Scripts\python.exe"):
        assert f"{python} -m pip install {pin}\n{python} -m public_demo\n" in setup
