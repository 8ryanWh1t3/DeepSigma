"""Exercise the public EDGE files in an offline Chromium context."""
import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
GALLERY = ROOT / "public_demo/edge"
INDEX = (GALLERY / "index.html").as_uri()
GENESIS = ROOT / "Deep_Sigma_Genesis_Demonstration_EDGE_v1_0_0_RC7_1.html"
DEMOS = [GALLERY / name for name in ("policy-fence.html", "decision-memory.html", "coherence-ops.html")]
DEMOS.append(GENESIS)


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as automation:
        instance = automation.chromium.launch(executable_path=os.getenv("EDGE_CHROMIUM"))
        yield instance
        instance.close()


@pytest.fixture(params=[1366, 390, 320], ids=lambda width: f"{width}px")
def page(browser, request):
    """Record unexpected loads as well as script errors. Never follow remote links."""
    width = request.param
    ctx = browser.new_context(offline=True, service_workers="block", accept_downloads=False,
                              viewport={"width": width, "height": 850})
    problems = []
    allowed = {INDEX, *(path.as_uri() for path in DEMOS)}
    ctx.on("request", lambda req: problems.append(req.url) if req.url not in allowed else None)
    tab = ctx.new_page()
    tab.set_default_timeout(5000)
    tab.on("pageerror", lambda error: problems.append(str(error)))
    tab.on("console", lambda msg: problems.append(msg.text) if msg.type == "error" else None)
    yield tab
    ctx.close()
    assert not problems


def fits(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url


def test_gallery_round_trip(page):
    page.goto(INDEX)
    expect(page.locator("main a")).to_have_count(len(DEMOS))
    for i, path in enumerate(DEMOS):
        fits(page)
        page.locator("main a").nth(i).click()
        expect(page).to_have_url(path.as_uri())
        fits(page)
        page.get_by_role("link", name="EDGE gallery").click()
        expect(page).to_have_url(INDEX)


def test_policy_fence(page):
    page.goto(DEMOS[0].as_uri())
    status = page.locator("#status")
    expect(page.locator("#selftest")).to_have_text("22/22 passed")
    expect(status).to_have_text("FAIL")
    expect(page.locator("#demoSign")).to_be_hidden()
    page.click("form summary")
    edits = {"candText": "Revised", "pDim": "Lobby", "pOp": "<=", "pVal": "82",
             "pUnit": "in", "pAuth": "expired", "pSrc": "Old record"}
    for field, value in edits.items():
        for button, result in [("demoPass", "PASS"), ("demoVerify", "SOURCE CHECKED"),
                               ("demoSign", "APPROVED"), ("demoApply", "HOLD")]:
            page.click("#" + button)
            expect(status).to_have_text(result)
        receipt = json.loads(page.text_content("#receipt"))
        assert receipt["approval"]["signature"] and receipt["appliedBy"]
        assert receipt["independentObservation"] is None and receipt["lesson"] is None
        if field == "candText":
            page.click("#record summary")
            assert page.eval_on_selector("#receipt", "el => el.scrollWidth <= el.clientWidth")
            fits(page)
        if field in {"pOp", "pUnit", "pAuth"}:
            page.select_option("#" + field, value)
        else:
            page.fill("#" + field, value)
        expect(status).to_have_text("UNCHECKED")
        expect(page.locator("#demoSign")).to_be_hidden()
        expect(page.locator("#demoApply")).to_be_hidden()
        expect(page.locator("#receipt")).to_be_empty()
        page.click("#run")
        assert status.inner_text() in ("FAIL", "HOLD")


def test_decision_memory(page):
    page.goto(DEMOS[1].as_uri())
    expect(page.locator("#expected")).to_have_text("+10–12%")
    expect(page.locator("#actual")).to_have_text("−22%")
    page.click("#history summary")
    for case in ["DC-001", "DC-002", "DC-003"]:
        page.fill("#whysearch", case)
        page.click(f'[data-why="{case}"]')
        expect(page.locator("#caseId")).to_contain_text(case)
        expect(page.locator("#timeline li")).to_have_count(8)
        for observed, lesson in [(False, True), (False, False), (True, False), (True, True)]:
            page.locator("#includeObservation").set_checked(observed)
            page.locator("#includeLesson").set_checked(lesson)
            expect(page.locator("#status")).to_have_text("CLOSED" if observed and lesson else "HOLD")
            expect(page.locator("#timeline .missing")).to_have_count(2 - observed - lesson)
            fits(page)


def test_coherence_operations(page):
    page.goto(DEMOS[2].as_uri())
    status = page.locator("#status")
    # Walk every case, operating state and step without a later observation.
    views = page.evaluate("""() => {
        const get = id => document.getElementById(id);
        const views = [];
        for (const item of get('thread').options) {
          get('thread').value = item.value;
          get('thread').dispatchEvent(new Event('change'));
          for (const state of get('state').options) {
            get('state').value = state.value;
            get('state').dispatchEvent(new Event('change'));
            for (const step of get('steps').children) {
              step.click();
              views.push([get('summary').innerText, get('title').innerText,
                          get('status').innerText, get('history').children.length]);
            }
          }
        }
        return views;
    }""")
    assert len(views) == len({(case, title) for case, title, *_ in views}) == 72
    for _, _, result, count in views:
        assert result == ("REVIEW" if count < 6 else "HOLD")
    for observation in ("self", "mismatch", "failed", "independent"):
        page.select_option("#observation", observation)
        expect(status).to_have_text("HOLD")
        page.click('[data-step="7"]')
        expect(status).to_have_text("HOLD")
        page.check("#lesson")
        expect(status).to_have_text("CLOSED" if observation == "independent" else "HOLD")
        fits(page)
    page.uncheck("#authority")
    expect(status).to_have_text("HOLD")
    expect(page.locator("#lesson")).not_to_be_checked()
    expect(page.locator("#observation")).to_have_value("missing")
    page.select_option("#observation", "independent")
    page.check("#lesson")
    expect(status).to_have_text("HOLD")
    page.click("#reset")
    expect(status).to_have_text("HOLD")


def test_genesis(page):
    page.goto(GENESIS.as_uri())
    verdict = page.locator("#verdict")
    for change in ("model", "evidence", "assumption", "contradiction"):
        page.click(f'[data-trigger="{change}"]')
        for step in ("review", "patch", "approve", "apply"):
            expect(verdict).to_have_text("REVIEW")
            assert page.is_enabled("#apply") == (step == "apply")
            page.click("#" + step)
        expect(verdict).to_have_text("HOLD")
        for observation in ("self", "mismatch", "missing"):
            page.select_option("#observe", observation)
            expect(page.locator("#verify")).to_be_disabled()
            expect(page.locator("#lesson")).to_be_disabled()
            expect(verdict).to_have_text("HOLD")
        page.select_option("#observe", "independent")
        expect(page.locator("#lesson")).to_be_disabled()
        page.click("#verify")
        expect(verdict).to_have_text("HOLD")
        page.click("#lesson")
        expect(verdict).to_have_text("CLOSED")
        fits(page)
        page.reload()
        expect(verdict).to_have_text("CLOSED")
        page.select_option("#observe", "self")
        expect(verdict).to_have_text("HOLD")
        page.select_option("#observe", "independent")
        expect(page.locator("#lesson")).to_be_disabled()
    page.click("#btnReset")
    expect(verdict).to_have_text("READY")


def test_genesis_replays_saved_evidence(page):
    """An old verdict or a record from another patch cannot restore closure."""
    page.goto(GENESIS.as_uri())
    page.click('[data-trigger="model"]')
    patch = page.evaluate("JSON.parse(localStorage.getItem('dsedge.genesis.v2')).patch")
    events = ["review", "patch", "approve", "apply", "observe:independent", "verify", "lesson"]
    for trace in ({"sealed": True}, ["model", "apply"], ["assumption", *events],
                  ["model", *events[:4], "observe:self", "verify", "lesson"]):
        page.evaluate("""data => localStorage.setItem('dsedge.genesis.v2', JSON.stringify(data))""",
                      {"patch": patch, "events": trace})
        page.reload()
        expect(page.locator("#verdict")).to_have_text("READY")
    # The observer grant expires before the reviewer can verify this long history.
    history = ["model", *events[:4], *(["observe:self"] * 32), "observe:independent"]
    page.evaluate("""data => localStorage.setItem('dsedge.genesis.v2', JSON.stringify(data))""",
                  {"patch": patch, "events": history})
    page.reload()
    expect(page.locator("#verdict")).to_have_text("HOLD")
    expect(page.locator("#verify")).to_be_disabled()
