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
STATUSES = {
    "active": "Start here for the current public examples and maintained source.",
    "reference": "These tools, prototypes and vocabularies support specific tasks.",
    "candidate": "Release approval remains pending. Consult the component's acceptance criteria.",
    "historical": "These versions preserve earlier behavior or supply a pinned build input.",
}
CHECKS = {
    "tested": "The repository runner exercises selected behavior.",
    "dependency": "The runner uses this input while checking another component.",
    "manual": "A separate command is documented. Follow the component setup instructions first.",
    "unverified": "The repository runner provides no behavioral check for this entry.",
}
# verify.py runs these special cases outside its package loop.
TESTED = {
    *PACKAGES, "public_demo", "OPENSHELL", "WORKBENCH.html",
    "Deep_Sigma_NAT_LAB_SIM_v0_4_1.html", "VINCULUM_FOLDING_ADDON_v0.1.0",
    "WK38 LIDDELL LENS/DEEP_SIGMA_Liddell_Lens_v1_0_0",
    "pyONTOLOGY/examples/ontologies/coherence_ops_v2.ttl",
    "pyONTOLOGY/examples/ontologies/coherence_ops_lenses_v2.1.ttl",
}
DEPENDENCIES = {"vinculum-pylib-v0.7.0", "OPENSHELL/dist/deepsigma-2.1.2-py3-none-any.whl"}
OTHER = {
    "DOO", "DOO_v0.3", "M", "WK38_DEEP_SIGMA_ZIPF_COMPENSATOR", "v82_VINCULUM.zip",
    "pyAltCog/dist/pyaltcog-0.1.0-py3-none-any.whl",
    "pyDOGE/dist/deep_sigma_pydoge-0.1.0-py3-none-any.whl",
    "pyONTOLOGY/dist/deep_sigma_pyontology-0.1.0-py3-none-any.whl",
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

    projects = {p.parent.name for p in ROOT.glob("*/pyproject.toml") if not p.parent.name.startswith(".")}
    html = {p.name for p in ROOT.glob("*.html")}
    missing = (TESTED | DEPENDENCIES | OTHER | projects | html) - paths.keys()
    if missing:
        raise ValueError("Missing components: " + ", ".join(sorted(missing)))
    for folder in sorted(projects):
        config = public_path(f"{folder}/pyproject.toml")
        info = tomllib.loads(config.read_text(encoding="utf-8")).get("project", {})
        if paths[folder]["version"] != info.get("version"):
            raise ValueError(f"Version mismatch for {folder}")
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
    return data["components"]


def cell(text: str) -> str:
    return re.sub(r"([\\|\[\]*_`])", r"\\\1", escape(text, quote=False))


def link(label: str, path: str) -> str:
    return f"[{cell(label)}](../{quote(path)})"


def render(rows: list[dict]) -> str:
    counts = Counter(r["verification"] for r in rows)
    lines = [
        "# Component catalog", "",
        "[Home](../README.md) · [Repository map](README.md) · [Verification evidence](evidence.md)", "",
        f"**{len(rows)} components.** Follow a component name to its source or artifact. "
        "The rights column links to the relevant notice when available.", "",
        "## Reading the checks", "",
    ]
    for check, description in CHECKS.items():
        lines.append(f"- **{check.title()} ({counts[check]})** — {description}")
    lines.extend([
        "", "Check labels describe coverage. See [verification evidence](evidence.md) for results "
        "and [catalog data](../components.json) for commands, prerequisites and component notes.", "",
        "The [three layers](decision-replay.md) describe recorded activity, the structure of the "
        "world model and the physics of the rules. Each component has its own terms. "
        "An unspecified license leaves reuse rights unresolved.", "",
    ])
    for status, description in STATUSES.items():
        group = [r for r in rows if r["status"] == status]
        lines.extend([
            f"## {status.title()} ({len(group)})", "", description, "",
            "| Component | Version | Purpose | Layers | Checks | Rights |",
            "|---|---|---|---|---|---|",
        ])
        for row in group:
            layers = "All three" if len(row["layers"]) == 3 else ", ".join(row["layers"])
            rights = link(row["license"], row["notice"]) if row["notice"] else cell(row["license"])
            cells = [link(row["name"], row["path"]), cell(row["version"]), cell(row["purpose"]),
                     layers, row["verification"].title(), rights]
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    lines.extend(["Generated from [components.json](../components.json). "
                  "After editing the data, run `python tools/component_catalog.py refresh`.", ""])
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
