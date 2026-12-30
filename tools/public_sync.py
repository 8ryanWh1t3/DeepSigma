"""Check version declarations and public artifact digests. Never stage or publish files."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import tomllib

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "public-baseline.json"
LIDDELL = "WK38 LIDDELL LENS/DEEP_SIGMA_Liddell_Lens_v1_0_0"
# Explicitly bound the public surface. Newly approved modules require a review of this list.
COMPONENTS = {
    "P2PC2": ["src/deep_sigma_p2pc2", "tests"],
    "pyAltCog": ["src/pyaltcog", "tests"],
    "pyCART_v0_1_0": ["src/deepsigma_cartography", "tests", "schemas"],
    "pyCONTRAST": ["src/deepsigma_contrast", "tests"],
    "pyDOGE": ["src/pydoge", "tests"],
    "pyONTOLOGY": ["pyontology", "tests"],
    "OPENSHELL": ["src/core/openshell", "tests"],
    "VINCULUM_FOLDING_ADDON_v0.1.0": ["src/vinculum_folding", "tests"],
    "vinculum-pylib-v0.7.0": ["src/vinculum", "tests"],
}
FILES = [
    "public_demo/edge/genesis.html",
    "public_demo/edge/doctrine-canvas.html",
    "public_demo/edge/nat-lab.html",
    "public_demo/edge/workbench.html",
    "MP_Action_Doctrine_Runtime_Canvas_v0_9_0_38.html",
    "public_demo/edge/FILES.md",
    "public_demo/edge/AI_RMF_CORRECTION.md",
    "public_demo/edge/archive/README.md", "public_demo/edge/archive/index.html",
    "public_demo/edge/archive/catalog.js", "public_demo/edge/archive/.gitattributes",
    "Deep_Sigma_Genesis_Demonstration_EDGE_v1_0_0_RC7_1.html",
    "public_demo/edge/policy-fence.html", "public_demo/edge/decision-memory.html",
    "public_demo/edge/coherence-ops.html",
    "public_demo/edge/README.md", "public_demo/edge/index.html",
    "README.md", "WORKBENCH.html", "Deep_Sigma_NAT_LAB_SIM_v0_4_1.html",
    "archive/README.md", "docs/images/README.md", "docs/workbook-graphics.md",
    "docs/images/workbook-gallery/cerpa-protocol.png",
    "docs/images/workbook-gallery/coherence-in-systems.png",
    "docs/images/workbook-gallery/cross-domain-vision.jpg",
    "docs/images/workbook-gallery/data-coherence.png",
    "docs/images/workbook-gallery/engineering-the-fundamentals.png",
    "docs/images/workbook-gallery/foundations-to-action.png",
    "docs/images/workbook-gallery/self-training-and-the-harness.jpg",
    "docs/images/workbook-gallery/six-foundation-questions.jpg",
    "components.json", "docs/components.md", "docs/evidence.md", "docs/build-checks.md", "docs/paired-checks.md",
    "docs/feasibility.md", "docs/loan-corrections.md", "docs/loan-intake.md", "docs/loan-queue.md",
    "docs/loan-handoff.md", "docs/loan-sources.md", "docs/loan-windows.md", "docs/loan-pair.md", "docs/loan-reading.md",
    "docs/loan-preflight.md",
    "pyONTOLOGY/docs/ARCHITECTURE.md", "pyONTOLOGY/CHANGELOG.md",
    "pyAltCog/CHANGELOG.md", "pyCONTRAST/CHANGELOG.md",
    "docs/diagrams.md", "docs/diagram-reviews.json", "tools/check_mermaid.mjs",
    "tools/diagrams.py", "tests/test_diagrams.py",
    "tools/component_catalog.py", "tests/test_component_catalog.py",
    "P2PC2/PACKAGE_SCOPE.txt", "VINCULUM_FOLDING_ADDON_v0.1.0/NOTICE.md",
    "pyAltCog/LICENSE", "pyCONTRAST/LICENSE", "pyDOGE/LICENSE", "pyONTOLOGY/LICENSE",
    "pyCART_v0_1_0/LICENSE", "pyCART_v0_1_0/MANIFEST.in",
    "pyCART_v0_1_0/docs/ARCHITECTURE.md",
    "pyDOGE/examples/agency.json",
    "pyONTOLOGY/examples/manifests/coherence_ops_v2.module.json",
    "pyONTOLOGY/examples/manifests/coherence_ops_lenses_v2.1.module.json",
    "pyONTOLOGY/examples/ontologies/coherence_ops_v2.ttl",
    "pyONTOLOGY/examples/ontologies/coherence_ops_lenses_v2.1.ttl",
    "vinculum-pylib-v0.7.0/examples/bakery_pipeline.json",
    "vinculum-pylib-v0.7.0/examples/coverage_pipeline.json",
    "vinculum-pylib-v0.7.0/examples/cross_order_pipeline.json",
    "vinculum-pylib-v0.7.0/examples/cross_order_scenario.json",
    f"{LIDDELL}/README.md", f"{LIDDELL}/CONTRACT.md",
    f"{LIDDELL}/index.html", f"{LIDDELL}/css/style.css",
    f"{LIDDELL}/examples/benefit.json", f"{LIDDELL}/examples/incomplete.json",
    f"{LIDDELL}/examples/overhead.json",
    "OPENSHELL/.gitignore", "OPENSHELL/src/core/feeds/contracts/routing_table.json",
    "OPENSHELL/src/core/schemas/primitives/atomic_claim.schema.json",
    "OPENSHELL/src/core/schemas/primitives/decision_episode.schema.json",
    "OPENSHELL/src/core/schemas/primitives/drift_signal_primitive.schema.json",
    "OPENSHELL/src/core/schemas/primitives/patch.schema.json",
    "OPENSHELL/src/core/fixtures/primitives/atomic_claim_example.json",
    "OPENSHELL/src/core/fixtures/primitives/decision_episode_example.json",
    "OPENSHELL/src/core/fixtures/primitives/drift_signal_example.json",
    "OPENSHELL/src/core/fixtures/primitives/patch_example.json",
    "OPENSHELL/src/core/scoring.py", "OPENSHELL/prepare_core.py", "OPENSHELL/setup.py",
    "OPENSHELL/dist/deepsigma-2.1.2-py3-none-any.whl", "OPENSHELL/MANIFEST.in",
    "OPENSHELL/docs/architecture/openshell_integration.md", "OPENSHELL/LICENSE",
    "v82_RELEASE.json", "v82_ACCEPTANCE.md", "v82_VALIDATION.md", "v82_VINCULUM.zip",
    "tools/requirements-test.txt", "tools/verify.py", "tools/public_sync.py",
    ".github/workflows/verify.yml", "PUBLIC_SYNC.md",
    "docs/README.md", "docs/decision-replay.md", "docs/coherence.md", "docs/design-status.md",
    "starter/README.md", "starter/NOTICE.md", "starter/requirements.txt",
]


def liddell_version():
    # This standalone tool declares its version in both engines, without a pyproject.
    version = LIDDELL.rsplit("_v", 1)[1].replace("_", ".")
    for filename in ("python/liddell_lens.py", "js/engine.js", "js/cli.js"):
        header = (ROOT / LIDDELL / filename).read_text(encoding="utf-8").splitlines()[:3]
        found = re.search(r"DEEP SIGMA Liddell Lens (\d+\.\d+\.\d+)\b", "\n".join(header))
        if not found or found[1] != version:
            raise ValueError(f"Liddell Lens version mismatch in {filename}")
    return version


def digest(path):
    data = path.read_bytes()
    if path.suffix.lower() not in (".zip", ".whl", ".png", ".jpg", ".jpeg"):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def inventory():
    files = {ROOT / name for name in FILES}
    folders = [ROOT / "public_demo", ROOT / "tests"]
    folders.extend(ROOT / LIDDELL / name for name in ("python", "js", "tests"))
    versions = {}
    for folder, sources in COMPONENTS.items():
        project = ROOT / folder
        config = project / "pyproject.toml"
        info = tomllib.loads(config.read_text(encoding="utf-8"))["project"]
        versions[info["name"]] = info["version"]
        files.update([config, project / "README.md"])
        folders.extend(project / name for name in sources)
    for folder in folders:
        if not folder.is_dir():
            raise ValueError(f"Missing directory {folder.name}")
        files.update(f for f in folder.rglob("*")
                     if (f.suffix in {".py", ".json", ".ttl", ".cjs", ".js"} or f.name == "py.typed")
                     and not any(p.startswith(".") or p.endswith(".egg-info")
                                 or p in {"__pycache__", "build", "dist", "node_modules", "wheelhouse"}
                                 for p in f.relative_to(folder).parts))
    # The manifest pins the index. The archive test verifies each indexed payload.
    for f in files:
        if f.is_symlink() or not f.is_file() or not f.resolve().is_relative_to(ROOT):
            raise ValueError("Expected regular public files inside the checkout")
    versions["liddell-lens"] = liddell_version()
    release = json.loads((ROOT / "v82_RELEASE.json").read_text(encoding="utf-8"))
    return {
        # Advance the implemented reference only after the relevant scope is accepted.
        "reference_design": "1.57",
        "reviewed_design": "1.70.48",
        "starter_distribution": "paused",
        "design_review": {
            "implemented": ["synthetic_decision_replay", "independent_ci8_example"],
            "examples": ["offline_edge_gallery"],
            "advisory": ["pyTONNETZ_displacement_warning"],
            "deferred": ["operational_qualification"],
            "private": ["evaluation_records"],
            "evidence": "docs/design-status.md",
        },
        "scope": "Public catalog, diagrams and teaching graphics, runner dependencies, EDGE gallery, synthetic replay, CI8 and VINCULUM candidate",
        "source_versions": versions,
        "vinculum": {"version": release["version"], "status": release["release_status"]},
        "sha256": {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(files)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "refresh"))
    mode = parser.parse_args().mode
    current = inventory()
    if mode == "refresh":
        MANIFEST.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n",
                            encoding="utf-8", newline="\n")
        print("Refreshed local manifest. Review the diff before committing.")
        return
    saved = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if saved != current:
        for key in sorted((saved.keys() | current.keys()) - {"sha256"}):
            if key not in saved or key not in current or saved[key] != current[key]:
                print("Changed metadata:", key)
        prev, now = saved.get("sha256", {}), current["sha256"]
        for f in sorted(prev.keys() | now.keys()):
            if prev.get(f) != now.get(f):
                print("Changed:", f)
        raise SystemExit("Public baseline differs. Review the source, metadata and release evidence.")
    print("Verified", len(current["sha256"]), "public files and component versions.")


if __name__ == "__main__":
    main()

