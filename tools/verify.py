"""Run offline checks after installing tools/requirements-test.txt and Node.js."""
from __future__ import annotations

from email.parser import BytesParser
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
WHEELS = {
    "OPENSHELL": "core",
    "pyAltCog": "pyaltcog",
    "pyCONTRAST": "deepsigma_contrast",
    "pyDOGE": "pydoge",
    "pyONTOLOGY": "pyontology",
    "pyCART_v0_1_0": "deepsigma_cartography",
}
PACKAGES = ("P2PC2", *(name for name in WHEELS if name != "OPENSHELL"))


def run(directory: Path, *command: str | Path, sources: tuple[Path, ...] = ()) -> None:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1",
               PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="",
               PIP_NO_INDEX="1", PIP_DISABLE_PIP_VERSION_CHECK="1",
               SOURCE_DATE_EPOCH="1767225600",
               PYTHONPATH=os.pathsep.join(str(path) for path in sources))
    subprocess.run(command, cwd=directory, env=env, check=True)


def tests(directory: Path, *sources: Path, linux_fixture: str | None = None) -> None:
    print(f"\nTesting {directory.name}", flush=True)
    args = []
    if linux_fixture and not sys.platform.startswith("linux"):
        print(f"Linux CI only: {linux_fixture}", flush=True)
        args = ["--deselect", linux_fixture]
    run(directory, PYTHON, "-m", "pytest", "-p", "no:cacheprovider",
        "--import-mode=importlib", "-o", "addopts=", "-q", "-rs", *args, "tests", sources=sources)


def verify_payload(wheel: Path, source: Path, package: str, info: dict) -> None:
    """Match the distribution identity and every package file to the source under test."""
    expected = {p.relative_to(source).as_posix(): p for p in (source / package).rglob("*")
                if p.is_file() and "__pycache__" not in p.parts}
    if f"{package}/__init__.py" not in expected:
        raise ValueError(f"Missing package source for {package}")
    with ZipFile(wheel) as archive:
        names = [n for n in archive.namelist() if not n.endswith("/")]
        metadata = [n for n in names if n.count("/") == 1 and n.endswith(".dist-info/METADATA")]
        if len(names) != len(set(names)) or len(metadata) != 1:
            raise ValueError("Expected unique members and one metadata file")
        record = BytesParser().parsebytes(archive.read(metadata[0]))
        if (record.get_all("Name") != [info["name"]] or
                record.get_all("Version") != [info["version"]]):
            raise ValueError(f"Distribution name or version mismatch in {wheel.name}")
        prefix = metadata[0].split("/")[0] + "/"
        actual = {name for name in names if not name.startswith(prefix)}
        if actual != expected.keys():
            raise ValueError(f"Package inventory differs: {sorted(actual ^ expected.keys())}")
        for name, path in expected.items():
            if archive.read(name) != path.read_bytes():
                raise ValueError(f"Wheel contents differ: {name}")
    print(f"Verified {len(expected)} package files in {wheel.name}", flush=True)


def test_package(directory: Path, location: Path, name: str, version: str, work: Path) -> None:
    """Exercise Cartography's optional adapters with the corresponding verified Core copy."""
    if name != "pyCART_v0_1_0":
        tests(directory, location)
        return
    core = work / "OPENSHELL" / ("source/src" if directory.name == "source" else "installed/packages")
    # Do not let importorskip silently omit the native, RDF or schema contracts.
    run(directory, PYTHON, "-c", """
from pathlib import Path
import sys
import jsonschema, rdflib
import core.memory_graph, core.cerpa.models
import deepsigma_cartography as cart

for module, expected in ((cart, sys.argv[1]), (core, sys.argv[2])):
    if Path(module.__file__).resolve().parent != Path(expected).resolve():
        raise SystemExit(f"Unexpected {module.__name__} import location")
if cart.__version__ != sys.argv[3]:
    raise SystemExit("Cartography version differs from the project")
print(f"Verified Cartography {cart.__version__} and Core imports")
""", location / WHEELS[name], core / "core", version, sources=(location, core))
    tests(directory, location, core)


def verify_build(work: Path, name: str) -> Path:
    """Run each suite twice. Never build in the checkout or install into the test environment."""
    base, package = work / name, WHEELS[name]
    project = base / "source"
    ignore = ["build", "wheelhouse", "*.egg-info", "__pycache__", ".pytest_cache"]
    if name != "OPENSHELL":
        ignore.append("dist")
    shutil.copytree(ROOT / name, project, ignore=shutil.ignore_patterns(*ignore))
    if name == "OPENSHELL":
        run(project, PYTHON, "prepare_core.py")
    source = project if name == "pyONTOLOGY" else project / "src"
    info = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    print(f"Checking {info['name']} {info['version']}", flush=True)
    test_package(project, source, name, info["version"], work)
    wheelhouse = base / "wheels"
    run(project, PYTHON, "-m", "pip", "wheel", "--no-index", "--no-deps",
        "--no-build-isolation", "--no-cache-dir", "-w", wheelhouse, ".")
    wheel, = wheelhouse.glob("*.whl")
    verify_payload(wheel, source, package, info)
    if name == "OPENSHELL":
        run(project, PYTHON, "prepare_core.py", "--verify-wheel", wheel)

    installed = base / "installed"
    site = installed / "packages"
    shutil.copytree(project / "tests", installed / "tests")
    if name == "pyCART_v0_1_0":
        # The schema is a test fixture outside the Python distribution.
        shutil.copytree(project / "schemas", installed / "schemas")
    if name in {"pyDOGE", "pyONTOLOGY"}:
        shutil.copytree(project / "examples", installed / "examples")
    run(installed, PYTHON, "-m", "pip", "install", "--no-index", "--no-deps",
        "--no-compile", "--target", site, wheel)
    run(installed, PYTHON, "-c", "import importlib, pathlib, sys; "
        "module = importlib.import_module(sys.argv[1]); "
        "origin = pathlib.Path(module.__file__).resolve().parent; "
        "sys.exit(0 if origin == pathlib.Path(sys.argv[2]).resolve() else 'Wrong import origin')",
        package, site / package, sources=(site,))
    test_package(installed, site, name, info["version"], work)
    return source


def main() -> None:
    node = shutil.which("node")
    if not node:
        raise SystemExit("Install Node.js 22 or newer to run the demonstration checks.")
    with tempfile.TemporaryDirectory(prefix="ds-verify-") as directory:
        # Cartography needs Core prepared and installed before its two runs.
        work = Path(directory)
        sources = [verify_build(work, "OPENSHELL")]
        sources.extend(verify_build(work, name) for name in WHEELS if name != "OPENSHELL")
        p2p = ROOT / "P2PC2"
        tests(p2p, p2p / "src")
        run(ROOT, node, "--test", "tests/demo_checks.cjs")
        tests(ROOT, ROOT, *sources, p2p / "src")
        # The historical suites exercise real symbolic links and hard links.
        fold = ROOT / "VINCULUM_FOLDING_ADDON_v0.1.0"
        tests(fold, fold / "src", ROOT / "vinculum-pylib-v0.7.0" / "src",
              linux_fixture="tests/test_export_cli.py::test_symlink_refused")
        tests(ROOT / "WK38 LIDDELL LENS" / "DEEP_SIGMA_Liddell_Lens_v1_0_0",
              linux_fixture="tests/test_liddell_lens.py::MeasurementTests::"
                            "test_both_clis_preserve_hardlinks_and_escape_formula_ids")


if __name__ == "__main__":
    main()
