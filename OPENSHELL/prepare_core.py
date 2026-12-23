"""Restore missing Core files from the pinned local wheel. Uses only the standard library."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "dist/deepsigma-2.1.2-py3-none-any.whl"
SHA256 = "8e7d994e4b8d6588c244b5591d2aa52d307cbc66d904613cfd1938e475d4dce3"
SRC = ROOT / "src"


def label_diagnostics(files: dict[str, bytes]) -> None:
    """Keep CLI and summary provenance visible without copying whole upstream modules."""
    label = "Legacy Core diagnostic (4 dimensions)"
    for module, old, new, count in (
        ("cli", "Compute coherence score", f"Compute {label}", 1),
        ("cli", 'f"Coherence Score: {report.', 'f"' + label + ': {report.', 1),
        ("cli", 'f"Score: {report[', 'f"' + label + ': {report[', 1),
        ("cli", 'print(f"BASELINE  ', f'print("{label}")\n    print(f"BASELINE  ', 1),
        ("cli", 'f"  {m.name}: {m.value:.1f}/100',
         'f"  {m.name} (' + label + '): {m.value:.1f}/100', 2),
        ("metrics", 'details={"grade": report.grade}', 'details={"grade": report.grade, **report.metadata}', 1),
        ("iris", 'data["grade"] = report.grade',
         'data["grade"] = report.grade\n            data["score_metadata"] = report.metadata', 1),
        ("iris", 'summary=f"Coherence: {score}', 'summary=f"' + label + ': {score}', 1),
    ):
        key = f"core/{module}.py"
        if files[key].count(old.encode()) != count:
            raise ValueError(f"Unexpected diagnostic text in {key}: {old}")
        files[key] = files[key].replace(old.encode(), new.encode())


def package_files() -> dict[str, bytes]:
    """Read the pinned bytes once. Only the Core package can enter this build."""
    data = BASE.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"Original Deep Sigma 2.1.2 wheel hash mismatch: {BASE}")
    with ZipFile(BytesIO(data)) as wheel:
        files = {name: wheel.read(name) for name in wheel.namelist()
                 if name.startswith("core/") and not name.endswith("/")}
    for name in files:
        path = SRC / name
        if path.resolve() != path or not path.is_relative_to(SRC):
            raise ValueError(f"Unexpected or redirected path: {name}")
        if name.startswith("core/openshell/") or name == "core/scoring.py":
            # These files are maintained in Git. Never substitute the older copies.
            files[name] = path.read_bytes()
    label_diagnostics(files)
    return files


def prepare() -> None:
    files = package_files()
    missing = []
    for name, content in files.items():
        path = SRC / name
        if not path.exists():
            missing.append(name)
        elif path.read_bytes() != content:
            raise ValueError(f"Conflicting generated source, refusing to overwrite: {path}")
    for name in missing:
        path = SRC / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(files[name])
    print(f"Core base SHA-256 verified. Restored {len(missing)} of {len(files)} package files.")


def verify_wheel(path: Path) -> None:
    """Reject missing, extra, stale or changed package members in a local build."""
    expected = package_files()
    with ZipFile(path) as wheel:
        names = [n for n in wheel.namelist() if ".dist-info/" not in n and not n.endswith("/")]
        if len(names) != len(set(names)) or set(names) != set(expected):
            raise ValueError(f"Unexpected package inventory: {sorted(set(names) ^ set(expected))}")
        for name, content in expected.items():
            if wheel.read(name) != content:
                raise ValueError(f"Wheel differs from pinned base and tracked source: {name}")
    print(f"Verified all {len(expected)} package files in {path.name}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-wheel", type=Path, help="Check an existing build without writing files")
    args = parser.parse_args()
    if args.verify_wheel:
        verify_wheel(args.verify_wheel)
    else:
        prepare()
