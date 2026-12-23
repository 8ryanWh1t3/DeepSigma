"""Restore missing Core files from the pinned local wheel. Uses only the standard library."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
from pathlib import Path
import tarfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "dist/deepsigma-2.1.2-py3-none-any.whl"
SHA256 = "8e7d994e4b8d6588c244b5591d2aa52d307cbc66d904613cfd1938e475d4dce3"
SRC = ROOT / "src"
DATA_FILES = (
    "core/feeds/contracts/routing_table.json",
    "core/schemas/primitives/atomic_claim.schema.json",
    "core/schemas/primitives/decision_episode.schema.json",
    "core/schemas/primitives/drift_signal_primitive.schema.json",
    "core/schemas/primitives/patch.schema.json",
    "core/fixtures/primitives/atomic_claim_example.json",
    "core/fixtures/primitives/decision_episode_example.json",
    "core/fixtures/primitives/drift_signal_example.json",
    "core/fixtures/primitives/patch_example.json",
)


def patch_resource(files: dict[str, bytes], key: str, old: str, new: str, count: int = 1) -> None:
    """Refuse to apply a transformation to unexpected source."""
    if files[key].count(old.encode()) != count:
        raise ValueError(f"Unexpected source in {key}: {old}")
    files[key] = files[key].replace(old.encode(), new.encode())


def align_routing_schemas(files: dict[str, bytes]) -> None:
    """Keep the explicit family lists in sync with the two additional domain modes."""
    table = "core/schemas/feeds/routing_table.schema.json"
    contract = "core/schemas/feeds/event_contract.schema.json"
    patch_resource(files, table, "^(INTEL|FRAN|RE)-F", "^(INTEL|FRAN|RE|AUTH|PDX)-F")
    for key, count in ((table, 1), (contract, 2)):
        patch_resource(files, key, "^(INTEL|FRAN|RE|CASCADE)-E",
                       "^(INTEL|FRAN|RE|CASCADE|AUTH|PDX)-E", count)
        patch_resource(files, key, '["intelops", "franops", "reflectionops", "cascade"]',
                       '["intelops", "franops", "reflectionops", "cascade", "authorityops", "paradoxops"]')


def require_validation_inputs(files: dict[str, bytes]) -> None:
    """Report missing validation material without inventing schemas or routes."""
    patch_resource(files, "core/schema_validator.py",
                 "return ValidationResult(valid=True, schema_name=schema_name)",
                 '''return ValidationResult(
            valid=False,
            schema_name=schema_name,
            errors=[SchemaError(path="/", schema_path="",
                                message=f"Schema '{schema_name}' unavailable. Validation did not run.")],
        )''')
    patch_resource(files, "core/feeds/contracts/loader.py",
                 'raw = json.loads(table_path.read_text(encoding="utf-8"))',
                 '''try:
        raw = json.loads(table_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FileNotFoundError("FEEDS routing table unavailable. Supply an explicit routing table path.") from exc''')
    patch_resource(files, "core/feeds/validate.py", "table = load_routing_table()",
                 '''try:
        table = load_routing_table()
    except FileNotFoundError:
        from core.schema_validator import SchemaError

        return ValidationResult(
            valid=False,
            schema_name="event_contract",
            errors=[SchemaError(path="/", schema_path="",
                                message="FEEDS routing table unavailable. Contract validation did not run.")],
        )''')


def label_diagnostics(files: dict[str, bytes]) -> None:
    """Keep CLI and summary provenance visible without copying whole upstream modules."""
    label = "Legacy Core diagnostic (4 dimensions)"
    cycle = "examples/drift_patch_cycle"
    example = "examples/e2e_seal_to_report"
    for module, old, new, count in (
        ("cli", "Produces identical output on every run.",
         "Scores repeat for fixed inputs. Report computed_at timestamps reflect each run.", 1),
        ("cli", "Run deterministic drift-patch demo", "Run the drift-patch demo with fixed inputs", 1),
        (cycle, "The NOW constant pins all\n    timestamps so output is byte-identical across runs.",
         "The NOW constant pins event times.\n    Scores repeat, but report computed_at timestamps reflect each run.", 1),
        (cycle, 'MG --> SCORE["Coherence Score\\nImproved"]', f'MG --> SCORE["{label}"]', 1),
        (cycle, 'print(f"BASELINE  ', f'print("{label}")\n    print(f"BASELINE  ', 1),
        (example, '  Overall: {report.overall_score}', '  ' + label + ': {report.overall_score}', 1),
        (example, 'print("  Summary")', f'print("  Summary of {label}")', 1),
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
        patch_resource(files, f"core/{module}.py", old, new, count)


def package_files() -> dict[str, bytes]:
    """Read the pinned bytes once. Only the Core package can enter this build."""
    data = BASE.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"Original Deep Sigma 2.1.2 wheel hash mismatch: {BASE}")
    with ZipFile(BytesIO(data)) as wheel:
        files = {name: wheel.read(name) for name in wheel.namelist()
                 if name.startswith("core/") and not name.endswith("/")}
    for name in DATA_FILES:
        path = SRC / name
        if name in files or path.resolve() != path or not path.is_file():
            raise ValueError(f"Missing, redirected or conflicting Core data file: {name}")
        files[name] = path.read_bytes()
    for name in files:
        path = SRC / name
        if path.resolve() != path or not path.is_relative_to(SRC):
            raise ValueError(f"Unexpected or redirected path: {name}")
        if name.startswith("core/openshell/") or name == "core/scoring.py":
            # These files are maintained in Git. Never substitute the older copies.
            files[name] = path.read_bytes()
    align_routing_schemas(files)
    require_validation_inputs(files)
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


def verify_sdist(path: Path) -> None:
    """Check package bytes and the inputs needed for an offline wheel rebuild."""
    expected = {"src/" + key: value for key, value in package_files().items()}
    for name in ("prepare_core.py", "setup.py", "pyproject.toml", "MANIFEST.in",
                 "README.md", "LICENSE", BASE.relative_to(ROOT).as_posix()):
        expected[name] = (ROOT / name).read_bytes()
    with tarfile.open(path, "r:gz") as archive:
        for item in archive:
            if item.isdir():
                continue
            top, _, name = item.name.partition("/")
            if top != path.name.removesuffix(".tar.gz") or not item.isfile():
                raise ValueError(f"Unexpected source archive entry: {item.name}")
            if name in expected:
                if archive.extractfile(item).read() != expected.pop(name):
                    raise ValueError(f"Source archive differs from prepared inputs: {name}")
            elif name.startswith("src/core/"):
                raise ValueError(f"Unexpected Core source file: {name}")
    if expected:
        raise ValueError(f"Missing source archive inputs: {sorted(expected)}")
    print(f"Verified Core files and offline build inputs in {path.name}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    check = parser.add_mutually_exclusive_group()
    check.add_argument("--verify-wheel", type=Path, help="Check an existing build without writing files")
    check.add_argument("--verify-sdist", type=Path, help="Check a source distribution without extracting files")
    args = parser.parse_args()
    if args.verify_wheel:
        verify_wheel(args.verify_wheel)
    elif args.verify_sdist:
        verify_sdist(args.verify_sdist)
    else:
        prepare()
