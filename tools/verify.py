"""Run offline checks after installing tools/requirements-test.txt and Node.js."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
PACKAGES = ("P2PC2", "pyAltCog", "pyCONTRAST", "pyDOGE", "pyONTOLOGY")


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


def openshell(work: Path) -> Path:
    # Keep the generated Core base and build metadata out of the checkout.
    project = work / "OPENSHELL"
    shutil.copytree(ROOT / "OPENSHELL", project, ignore=shutil.ignore_patterns(
        "build", "wheelhouse", "*.egg-info", "__pycache__", ".pytest_cache"))
    run(project, PYTHON, "prepare_core.py")
    tests(project, project / "src")
    wheelhouse = work / "wheels"
    run(project, PYTHON, "-m", "pip", "wheel", "--no-index", "--no-deps",
        "--no-build-isolation", "--no-cache-dir", "-w", wheelhouse, ".")
    wheel, = wheelhouse.glob("deepsigma-*.whl")
    run(project, PYTHON, "prepare_core.py", "--verify-wheel", wheel)

    # Run the same tests from a different directory without an adjacent src/.
    installed = work / "installed-wheel"
    site = installed / "packages"
    shutil.copytree(project / "tests", installed / "tests")
    run(installed, PYTHON, "-m", "pip", "install", "--no-index", "--no-deps",
        "--no-compile", "--target", site, wheel)
    run(installed, PYTHON, "-c", "import core, pathlib, sys; "
        "assert pathlib.Path(core.__file__).resolve().parent == pathlib.Path(sys.argv[1]).resolve()",
        site / "core", sources=(site,))
    tests(installed, site)
    return project / "src"


def main() -> None:
    node = shutil.which("node")
    if not node:
        raise SystemExit("Install Node.js 22 or newer to run the demonstration checks.")
    with tempfile.TemporaryDirectory(prefix="ds-verify-") as directory:
        source = openshell(Path(directory))
        paths = []
        for name in PACKAGES:
            project = ROOT / name
            path = project if name == "pyONTOLOGY" else project / "src"
            tests(project, path)
            paths.append(path)
        run(ROOT, node, "--test", "tests/demo_checks.cjs")
        tests(ROOT, ROOT, source, *paths)
        # The historical suites exercise real symbolic links and hard links.
        fold = ROOT / "VINCULUM_FOLDING_ADDON_v0.1.0"
        tests(fold, fold / "src", ROOT / "vinculum-pylib-v0.7.0" / "src",
              linux_fixture="tests/test_export_cli.py::test_symlink_refused")
        tests(ROOT / "WK38 LIDDELL LENS" / "DEEP_SIGMA_Liddell_Lens_v1_0_0",
              linux_fixture="tests/test_liddell_lens.py::MeasurementTests::"
                            "test_both_clis_preserve_hardlinks_and_escape_formula_ids")


if __name__ == "__main__":
    main()
