"""Check version declarations and public artifact digests. Never stage or publish files."""
from pathlib import Path
import argparse
import hashlib
import json
import tomllib

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "public-baseline.json"
# Explicitly bound the public surface. Newly approved modules require a review of this list.
COMPONENTS = {
    "pyAltCog": ["src/pyaltcog", "tests"],
    "pyCONTRAST": ["src/deepsigma_contrast", "tests"],
    "pyDOGE": ["src/pydoge", "tests"],
    "pyONTOLOGY": ["pyontology", "tests"],
    "OPENSHELL": ["src/core/openshell", "tests"],
}
FILES = [
    "README.md", "WORKBENCH.html", "Deep_Sigma_NAT_LAB_SIM_v0_4_1.html",
    "OPENSHELL/src/core/scoring.py", "OPENSHELL/prepare_core.py", "OPENSHELL/setup.py",
    "OPENSHELL/dist/deepsigma-2.1.2-py3-none-any.whl", "OPENSHELL/MANIFEST.in",
    "OPENSHELL/docs/architecture/openshell_integration.md", "OPENSHELL/LICENSE",
    "v82_RELEASE.json", "v82_ACCEPTANCE.md", "v82_VALIDATION.md", "v82_VINCULUM.zip",
    "tools/requirements-test.txt", "tools/verify.py", "tools/public_sync.py",
    ".github/workflows/verify.yml", "PUBLIC_SYNC.md",
    "docs/README.md", "docs/decision-replay.md", "docs/coherence.md", "docs/design-status.md",
    "tools/starter.py", "tools/check_starter_install.py", "starter/.gitattributes",
    "starter/README.md", "starter/NOTICE.md", "starter/requirements.txt",
    "starter/deep-sigma-starter.zip", "starter/deep-sigma-starter.zip.sha256",
]


def digest(path):
    data = path.read_bytes()
    if path.suffix not in (".zip", ".whl"):
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def inventory():
    files = {ROOT / name for name in FILES}
    folders = [ROOT / "public_demo", ROOT / "tests"]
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
        files.update(f for f in folder.rglob("*") if f.suffix in {".py", ".json", ".ttl", ".cjs"}
                     and not any(p.startswith(".") or p == "__pycache__" for p in f.relative_to(folder).parts))
    for f in files:
        if f.is_symlink() or not f.resolve().is_relative_to(ROOT):
            raise ValueError("Expected regular public files inside the checkout")
    release = json.loads((ROOT / "v82_RELEASE.json").read_text(encoding="utf-8"))
    return {
        # Advance the implemented reference only after the relevant scope is accepted.
        "reference_design": "1.57",
        "reviewed_design": "1.58",
        "design_review": {
            "implemented": ["synthetic_decision_replay", "independent_ci8_example"],
            "advisory": ["pyTONNETZ_displacement_warning"],
            "deferred": ["operational_qualification"],
            "private": ["evaluation_records"],
            "evidence": "docs/design-status.md",
        },
        "scope": "Public decision components, synthetic replay, CI8 and VINCULUM candidate",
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

