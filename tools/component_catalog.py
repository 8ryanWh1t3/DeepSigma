"""Validate the public component catalog and render its Markdown guide."""
from __future__ import annotations

import argparse
from collections import Counter
from html import escape
import json
from pathlib import Path
import re
import tomllib
from urllib.parse import quote

if __package__:
    from .verify import PACKAGES
else:
    from verify import PACKAGES


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "components.json"
GUIDE = ROOT / "docs/components.md"
FIELDS = set("id name version purpose layers status path verification test_command license notice".split())
LAYERS = ("Activity", "Structure", "Physics")
STATUSES = {"active", "reference", "candidate", "historical"}
# Preserve the catalog schema. Show pinned inputs separately from archived experiments.
SECTIONS = {
    "active": ("Active", "Start here for maintained source and examples. For the Python libraries, "
               "use each source folder's setup instructions. The 0.1.0 wheels in the archive "
               "belong to earlier builds of pyAltCog, pyDOGE and pyONTOLOGY."),
    "reference": ("Reference", "Use these tools, prototypes and vocabularies for specific tasks. "
                  "Test coverage and maintenance status are separate."),
    "candidate": ("Candidate", "Release approval is pending. Read the [acceptance criteria]"
                  "(../v82_ACCEPTANCE.md) and [validation report](../v82_VALIDATION.md) before evaluation."),
    "dependency": ("Required inputs", "Keep these historical versions in place. The Core build "
                   "reads the base wheel. The Folding test imports the host for one handoff."),
    "historical": ("Archive", "See the [archive index](../archive/README.md) for former locations "
                   "and current alternatives. Compare pyLib versions in separate environments "
                   "because they share the same import name."),
}
CHECKS = {
    "tested": "The repository runner exercises selected behavior.",
    "dependency": "The runner uses this input while checking another component.",
    "manual": "A separate command is documented. Follow the component setup instructions first.",
    "unverified": "The repository runner provides no behavioral check for this entry.",
}
# verify.py runs these special cases outside its package loop.
TESTED = {
    "public_demo/edge/genesis.html", "public_demo/edge/doctrine-canvas.html",
    "public_demo/edge/policy-fence.html", "public_demo/edge/decision-memory.html",
    "public_demo/edge/coherence-ops.html",
    *PACKAGES, "public_demo", "OPENSHELL", "public_demo/edge/workbench.html",
    "public_demo/edge/nat-lab.html", "VINCULUM_FOLDING_ADDON_v0.1.0",
    "WK38 LIDDELL LENS/DEEP_SIGMA_Liddell_Lens_v1_0_0",
    "pyONTOLOGY/examples/ontologies/coherence_ops_v2.ttl",
    "pyONTOLOGY/examples/ontologies/coherence_ops_lenses_v2.1.ttl",
}
DEPENDENCIES = {"vinculum-pylib-v0.7.0", "OPENSHELL/dist/deepsigma-2.1.2-py3-none-any.whl"}
OTHER = {
    "archive/DOO-0.2", "DOO_v0.3", "archive/vinculum-runtime-0.5.0",
    "WK38_DEEP_SIGMA_ZIPF_COMPENSATOR", "v82_VINCULUM.zip",
    "archive/pyAltCog-0.1.0/dist/pyaltcog-0.1.0-py3-none-any.whl",
    "archive/pyDOGE-0.1.0/dist/deep_sigma_pydoge-0.1.0-py3-none-any.whl",
    "archive/pyONTOLOGY-0.1.0/dist/deep_sigma_pyontology-0.1.0-py3-none-any.whl",
}


def public_path(value: str) -> Path:
    """Require exact, portable, repository-relative paths without redirects."""
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_./+ -]+", value):
        raise ValueError(f"Invalid public path: {value!r}")
    path = ROOT
    for part in value.split("/"):
        if not part or part.startswith(".") or part.rstrip(" .") != part or not path.is_dir():
            raise ValueError(f"Invalid public path: {value}")
        if part not in {item.name for item in path.iterdir()}:
            raise ValueError(f"Missing or incorrectly capitalized path: {value}")
        path = path / part
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Redirected public path: {value}")
    if not (path.is_dir() or path.is_file()):
        raise ValueError(f"Expected a directory or regular file: {value}")
    return path


def validate(data: dict) -> list[dict]:
    if (not isinstance(data, dict) or set(data) != {"schema_version", "components"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or not isinstance(data["components"], list)):
        raise ValueError("Expected component catalog schema 1")
    ids, paths = set(), {}
    for i, row in enumerate(data["components"], 1):
        if not isinstance(row, dict) or set(row) - {"note"} != FIELDS:
            raise ValueError(f"Invalid fields in row {i}")
        for key in set(row) - {"layers", "notice", "test_command"}:
            value = row[key]
            if not isinstance(value, str) or not value.strip() or not value.isprintable():
                raise ValueError(f"Invalid {key} in row {i}")
        key, path, check = row["id"], row["path"], row["verification"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key) or key in ids or path in paths:
            raise ValueError(f"Invalid or duplicate component identity: {key} at {path}")
        ids.add(key)
        paths[path] = row
        public_path(path)
        if row["notice"] is not None and not public_path(row["notice"]).is_file():
            raise ValueError(f"Expected a notice file for {key}")
        layers = row["layers"]
        if (not isinstance(layers, list) or not layers or any(layer not in LAYERS for layer in layers)
                or len(set(layers)) != len(layers)):
            raise ValueError(f"Invalid layers for {key}")
        if row["status"] not in STATUSES or check not in CHECKS:
            raise ValueError(f"Invalid status or verification for {key}")
        if (check == "tested") != (path in TESTED) or (check == "dependency") != (path in DEPENDENCIES):
            raise ValueError(f"Verification does not match runner coverage for {key}")
        # Commands are descriptive metadata only. The runner owns execution.
        command = row["test_command"]
        if check == "manual":
            if not isinstance(command, str) or not command.strip() or not command.isprintable():
                raise ValueError(f"Missing manual test command for {key}")
        elif command != (None if check == "unverified" else "python tools/verify.py"):
            raise ValueError(f"Unexpected test command for {key}")

    # Retain version and license checks when a project moves under archive/.
    projects = {p.parent.relative_to(ROOT).as_posix()
                for pattern in ("*/pyproject.toml", "archive/*/pyproject.toml")
                for p in ROOT.glob(pattern) if not p.parent.name.startswith(".")}
    # Original filenames are small forwarding pages, never second implementations.
    redirects = {'Deep_Sigma_NAT_LAB_SIM_v0_4_1.html', 'Deep_Sigma_Genesis_Demonstration_EDGE_v1_0_0_RC7_1.html', 'MP_Action_Doctrine_Runtime_Canvas_v0_9_0_38.html', 'WORKBENCH.html'}
    html = {p.name for p in ROOT.glob("*.html")} - redirects
    html.update(p.relative_to(ROOT).as_posix() for p in (ROOT / "public_demo/edge").glob("*.html")
                if p.name != "index.html")
    missing = (TESTED | DEPENDENCIES | OTHER | projects | html) - paths.keys()
    if missing:
        raise ValueError("Missing components: " + ", ".join(sorted(missing)))
    active_packages = set()
    for folder in sorted(projects):
        config = public_path(f"{folder}/pyproject.toml")
        info = tomllib.loads(config.read_text(encoding="utf-8")).get("project", {})
        if paths[folder]["version"] != info.get("version"):
            raise ValueError(f"Version mismatch for {folder}")
        if paths[folder]["status"] == "active":
            package = re.sub(r"[-_.]+", "-", info["name"].lower())
            if package in active_packages:
                raise ValueError(f"Multiple active versions of {package}")
            active_packages.add(package)
        license_info = info.get("license")
        if isinstance(license_info, dict):
            license_info = license_info.get("text")
        if license_info and paths[folder]["license"] != license_info:
            raise ValueError(f"License mismatch for {folder}")
    release = json.loads(public_path("v82_RELEASE.json").read_text(encoding="utf-8"))
    candidate = paths["v82_VINCULUM.zip"]
    if (candidate["version"] != release.get("version")
            or candidate["status"] != release.get("release_status")):
        raise ValueError("VINCULUM release metadata mismatch")
    for path, row in paths.items():
        historical = row["status"] == "historical"
        if historical != (path.startswith("archive/") or path in DEPENDENCIES):
            raise ValueError(f"Historical status and location disagree for {path}")
    return data["components"]


def cell(text: str) -> str:
    return re.sub(r"([\\|\[\]*_`])", r"\\\1", escape(text, quote=False))


def link(label: str, path: str) -> str:
    return f"[{cell(label)}](../{quote(path)})"


def render(rows: list[dict]) -> str:
    groups = {name: [] for name in SECTIONS}
    for row in rows:
        group = "dependency" if row["verification"] == "dependency" else row["status"]
        groups[group].append(row)
    navigation = " · ".join(
        f"[{title} ({len(groups[key])})](#{title.lower().replace(' ', '-')})"
        for key, (title, _) in SECTIONS.items()
    )
    lines = [
        "# Component catalog", "",
        "[Home](../README.md) · [Repository map](README.md) · [Verification evidence](evidence.md)", "",
        f"**{len(rows)} components.** {navigation}", "",
        "Choose by role first. A passing check does not approve a release. "
        "The [decision replay](../README.md#run-the-example) works on its own.", "",
    ]
    for key, (title, description) in SECTIONS.items():
        lines.extend([
            f"## {title}", "", description, "",
            "| Component | Version | Purpose | Layers | Checks | Rights |",
            "|---|---|---|---|---|---|",
        ])
        for row in groups[key]:
            layers = "All three" if len(row["layers"]) == 3 else ", ".join(row["layers"])
            rights = link(row["license"], row["notice"]) if row["notice"] else cell(row["license"])
            cells = [link(row["name"], row["path"]), cell(row["version"]), cell(row["purpose"]),
                     layers, row["verification"].title(), rights]
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    counts = Counter(r["verification"] for r in rows)
    lines.extend(["## Reading the checks", ""])
    for check, description in CHECKS.items():
        lines.append(f"- **{check.title()} ({counts[check]})** — {description}")
    lines.extend([
        "", "See the [three layers](decision-replay.md) for the architecture. "
        "Each component has its own terms. An unspecified license leaves reuse rights unresolved.", "",
        "Generated from [components.json](../components.json), which lists commands, prerequisites "
        "and notes. After editing the data, run `python tools/component_catalog.py refresh`.", "",
    ])
    return "\n".join(lines)


def sync(mode: str) -> None:
    rows = validate(json.loads(CATALOG.read_text(encoding="utf-8")))
    expected = render(rows)
    if GUIDE.is_symlink() or GUIDE.resolve() != GUIDE:
        raise ValueError("Refusing a redirected catalog guide")
    if mode == "refresh":
        GUIDE.write_text(expected, encoding="utf-8", newline="\n")
    elif not GUIDE.is_file() or GUIDE.read_text(encoding="utf-8") != expected:
        raise ValueError("Missing or stale guide. Run python tools/component_catalog.py refresh")
    print(f"Catalog {mode} complete for {len(rows)} components.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "refresh"))
    try:
        sync(parser.parse_args().mode)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
