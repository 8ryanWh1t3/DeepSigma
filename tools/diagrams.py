"""Tie each public Mermaid drawing to the version of its supporting evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs/diagram-reviews.json"
REPLAY = ("public_demo/replay.py", "public_demo/world.ttl", "public_demo/episode.json")
DECISIONS = (*REPLAY, "tests/test_reconciliation.py", "tests/test_advisory.py")
FEASIBILITY = ("public_demo/feasibility.py", "tests/test_feasibility.py")
CORRECTIONS = (*FEASIBILITY, "public_demo/loan_corrections.py", "tests/test_loan_corrections.py")
INTAKE = (*CORRECTIONS, "public_demo/loan_intake.py", "tests/test_loan_intake.py")
QUEUE = (*INTAKE, "public_demo/loan_queue.py", "tests/test_loan_queue.py")
HANDOFF = (*QUEUE, "public_demo/loan_handoff.py", "tests/test_loan_handoff.py")
SUBMISSION = (*HANDOFF, "public_demo/loan_sources.py", "tests/test_loan_sources.py")
WINDOWS = (*SUBMISSION, "public_demo/loan_windows.py", "tests/test_loan_windows.py")
PAIR = (*SUBMISSION, "public_demo/loan_pair.py", "tests/test_loan_pair.py")
READING = (*PAIR, "public_demo/loan_reading.py", "tests/test_loan_reading.py")
PREFLIGHT = (*READING, "public_demo/loan_preflight.py", "tests/test_loan_preflight.py")
# One entry per drawing. Paths are relative to the public checkout.
SOURCES = {
    "README.md#follow-one-decision": REPLAY,
    "docs/decision-replay.md#what-decides-the-result": DECISIONS,
    "docs/decision-replay.md#why-a-return-to-baseline-still-matters": DECISIONS,
    "docs/paired-checks.md#did-both-workflows-meet-the-limits": (
        "public_demo/paired_checks.py", "tests/test_paired_checks.py"),
    "docs/feasibility.md#does-the-grant-cover-the-request": FEASIBILITY,
    "docs/feasibility.md#are-the-findings-independent": FEASIBILITY,
    "docs/feasibility.md#will-the-full-review-fit": FEASIBILITY,
    "docs/loan-corrections.md#who-can-correct-the-finding": CORRECTIONS,
    "docs/loan-corrections.md#does-the-calendar-have-enough-room": CORRECTIONS,
    "docs/loan-corrections.md#what-makes-the-receipt-count": CORRECTIONS,
    "docs/loan-intake.md#which-reports-count-before-intake": INTAKE,
    "docs/loan-intake.md#which-request-gets-the-last-opening": INTAKE,
    "docs/loan-intake.md#where-do-the-staff-minutes-go": INTAKE,
    "docs/loan-queue.md#can-the-lamp-go-first": QUEUE,
    "docs/loan-queue.md#when-must-the-first-review-start": QUEUE,
    "docs/loan-queue.md#does-the-reservation-still-count": QUEUE,
    "docs/loan-handoff.md#which-report-did-ari-accept": HANDOFF,
    "docs/loan-handoff.md#can-the-curators-share-the-work": HANDOFF,
    "docs/loan-handoff.md#what-happens-when-the-grant-ends": HANDOFF,
    "docs/loan-sources.md#which-source-can-clear-the-objection": SUBMISSION,
    "docs/loan-sources.md#are-the-confirmations-independent": SUBMISSION,
    "docs/loan-sources.md#when-does-the-desk-run-out-of-time": SUBMISSION,
    "docs/loan-windows.md#what-changed-after-the-first-hold": WINDOWS,
    "docs/loan-windows.md#where-is-the-last-uninterrupted-opening": WINDOWS,
    "docs/loan-windows.md#who-needs-to-act-on-a-shortfall": WINDOWS,
    "docs/loan-pair.md#what-must-the-lab-correct-before-intake": PAIR,
    "docs/loan-pair.md#when-are-all-three-calendars-free": PAIR,
    "docs/loan-pair.md#which-shortage-needs-attention": PAIR,
    "docs/loan-reading.md#which-notes-answer-the-same-question": READING,
    "docs/loan-reading.md#do-two-reports-provide-independent-support": READING,
    "docs/loan-reading.md#what-if-the-courier-replies-at-noon": READING,
    "docs/loan-preflight.md#which-notes-arrived-before-submission": PREFLIGHT,
    "docs/loan-preflight.md#how-long-must-authority-last": PREFLIGHT,
    "docs/loan-preflight.md#where-does-the-stock-check-fit": PREFLIGHT,
    "docs/evidence.md#what-closes-the-catalog-case": DECISIONS,
    "docs/evidence.md#what-would-lock-vinculum-082": (
        "v82_ACCEPTANCE.md", "v82_RELEASE.json", "v82_VALIDATION.md"),
    "docs/coherence.md#when-can-we-report-a-coherence-index": (
        "public_demo/ci8.py", "tests/test_reconciliation.py"),
    "docs/build-checks.md#when-does-a-score-need-refreshing": (
        "pyAltCog/src/pyaltcog/scoring.py", "pyAltCog/src/pyaltcog/models.py",
        "pyAltCog/src/pyaltcog/engine.py", "pyAltCog/src/pyaltcog/lifecycle.py",
        "pyAltCog/src/pyaltcog/ids.py", "pyAltCog/src/pyaltcog/serde.py",
        "pyAltCog/tests/test_scoring.py"),
    "docs/build-checks.md#when-can-a-term-be-reused": (
        "pyONTOLOGY/pyontology/fabric.py", "pyONTOLOGY/pyontology/module.py",
        "pyONTOLOGY/pyontology/util.py", "pyONTOLOGY/pyontology/similarity.py",
        "pyONTOLOGY/tests/test_pyontology.py"),
    "docs/build-checks.md#what-does-a-missing-route-mean": (
        "pyCART_v0_1_0/src/deepsigma_cartography/navigation.py",
        "pyCART_v0_1_0/src/deepsigma_cartography/models.py",
        "pyCART_v0_1_0/src/deepsigma_cartography/atlas.py",
        "pyCART_v0_1_0/docs/ARCHITECTURE.md", "pyCART_v0_1_0/tests/test_navigation.py",
        "tests/test_cartography.py"),
    "docs/diagrams.md#what-the-test-runner-proves": (
        "pyCART_v0_1_0/tests/test_native_optional.py", "pyCART_v0_1_0/pyproject.toml",
        "tools/verify.py", "tests/test_builds.py", "OPENSHELL/prepare_core.py", "components.json",
        "OPENSHELL/tests/test_core_data.py", "pyCONTRAST/tests/test_status_and_evidence.py",
        "pyDOGE/tests/test_pydoge.py",
        "VINCULUM_FOLDING_ADDON_v0.1.0/tests/test_host_integration.py"),
    "PUBLIC_SYNC.md#how-an-update-reaches-main": (
        ".github/workflows/verify.yml", "tools/public_sync.py", "tests/test_distribution_hold.py"),
}


def slug(title):
    return re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")


def drawings(name, text):
    heading, fence, block = "", None, []
    for line_no, line in enumerate(text.splitlines(), 1):
        if fence is not None:
            if line.strip() == fence:
                if block:
                    key = f"{name}#{heading}"
                    if not heading or not any(s.strip() for s in block[1:]):
                        raise ValueError(f"Missing heading or empty Mermaid at {name}:{line_no}")
                    yield key, "\n".join(block[1:])
                fence, block = None, []
            elif block:
                block.append(line)
            continue
        start = re.match(r"^ {0,3}([\x60]{3,}|~{3,})\s*(.*)$", line)
        if start:
            fence = start[1]
            if start[2].strip().lower() == "mermaid":
                block = ["mermaid"]
        elif re.match(r"^#{1,6} ", line):
            heading = slug(line.lstrip("# "))
    if fence and block:
        raise ValueError(f"Unclosed Mermaid in {name}")


def signature(block, evidence, root=ROOT):
    digest = hashlib.sha256(block.encode("utf-8"))
    for name in sorted(evidence):
        text = (root / name).read_text(encoding="utf-8")
        digest.update(b"\0" + name.encode("utf-8") + b"\0" + text.encode("utf-8"))
    return digest.hexdigest()


def current():
    found = {}
    index = (ROOT / "docs/diagrams.md").read_text(encoding="utf-8")
    for page in (ROOT / "README.md", ROOT / "PUBLIC_SYNC.md", *sorted((ROOT / "docs").rglob("*.md"))):
        name = page.relative_to(ROOT).as_posix()
        for key, block in drawings(name, page.read_text(encoding="utf-8")):
            if key in found or key not in SOURCES:
                raise ValueError(f"Duplicate or unregistered diagram: {key}")
            target = key.removeprefix("docs/") if name.startswith("docs/") else "../" + key
            if name == "docs/diagrams.md":
                target = "#" + key.split("#", 1)[1]
            if f"]({target})" not in index:
                raise ValueError(f"Missing from diagram guide: {key}")
            found[key] = signature(block, SOURCES[key])
    missing = SOURCES.keys() - found.keys()
    if missing:
        raise ValueError(f"Missing diagrams: {sorted(missing)}")
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="action", required=True)
    modes.add_parser("check")
    modes.add_parser("review").add_argument("id", choices=SOURCES)
    args = parser.parse_args()
    live = current()
    saved = json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.exists() else {}
    if args.action == "review":
        saved[args.id] = live[args.id]
        RECORD.write_text(json.dumps(saved, indent=2, sort_keys=True) + "\n",
                          encoding="utf-8", newline="\n")
        print("Recorded review:", args.id)
        return
    changed = [k for k in sorted(saved.keys() | live.keys()) if saved.get(k) != live.get(k)]
    if changed:
        raise SystemExit("Diagram review required:\n" + "\n".join(changed))
    print(f"Verified {len(live)} diagrams against their reviewed inputs.")


if __name__ == "__main__":
    main()

